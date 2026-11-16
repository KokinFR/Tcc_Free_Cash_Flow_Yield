from __future__ import annotations

import io
import re
import os
import shutil
import time
import zipfile
from pathlib import Path

import httpx
import pandas as pd

from .storage import ROOT, digest, now, read_json, settings, write_json


def snapshot(path: Path) -> str:
    target = path.parent / "snapshots" / (digest(path) + path.suffix)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        try:
            os.link(path, target)
        except OSError:
            shutil.copyfile(path, target)
    return str(target.relative_to(ROOT)).replace("\\", "/")


def get_with_retry(client, url, **kwargs):
    last = None
    for attempt in range(3):
        try:
            response = client.get(url, **kwargs)
            if response.status_code != 304:
                response.raise_for_status()
            return response
        except (httpx.HTTPError, OSError) as exc:
            last = exc
            if attempt < 2:
                time.sleep(attempt + 1)
    raise RuntimeError(f"Falha em {url}: {last}")


def collect(progress=lambda message: None) -> dict:
    cfg = settings()
    raw = ROOT / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    old = read_json(raw / "manifest.json", {"files": {}})
    manifest = {"started_at": now(), "source": cfg["dfp_url"], "files": {}, "errors": []}
    with httpx.Client(timeout=180, follow_redirects=True, headers={"User-Agent": "FCF-TCC/1.0 (academic research)"}) as client:
        index = get_with_retry(client, cfg["dfp_url"])
        (raw / "directory.html").write_text(index.text, encoding="utf-8")
        years = sorted({int(y) for y in re.findall(r'dfp_cia_aberta_(\d{4})\.zip', index.text) if int(y) >= cfg["first_year"]})
        if not years:
            raise ValueError("Diretório CVM não contém arquivos DFP reconhecidos")
        manifest["available_years"] = years
        files = [(f"dfp_cia_aberta_{year}.zip", cfg["dfp_url"] + f"dfp_cia_aberta_{year}.zip") for year in years]
        files.append(("cad_cia_aberta.csv", cfg["registry_url"]))
        for i, (name, url) in enumerate(files, 1):
            progress(f"Coletando {i}/{len(files)} · {name}")
            path = raw / name
            previous = old.get("files", {}).get(name, {})
            headers = {}
            if path.exists() and previous.get("last_modified"):
                headers["If-Modified-Since"] = previous["last_modified"]
            try:
                response = get_with_retry(client, url, headers=headers)
                if response.status_code == 304:
                    item = dict(previous, checked_at=now(), cache=True)
                else:
                    if name.endswith(".zip"):
                        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
                            if archive.testzip():
                                raise ValueError("ZIP corrompido")
                    temp = path.with_suffix(path.suffix + ".download")
                    temp.write_bytes(response.content)
                    if path.exists():
                        snapshot(path)
                    temp.replace(path)
                    item = {"url": url, "sha256": digest(path), "bytes": path.stat().st_size,
                            "retrieved_at": now(), "checked_at": now(), "last_modified": response.headers.get("last-modified"), "cache": False}
                item["snapshot"] = snapshot(path)
                manifest["files"][name] = item
            except Exception as exc:
                manifest["errors"].append({"file": name, "error": str(exc)})
                if path.exists():
                    manifest["files"][name] = dict(previous, url=url, stale=True, sha256=digest(path))
        manifest["finished_at"] = now()
        write_json(raw / "manifest.json", manifest)
    return manifest


def read_csv_member(archive: zipfile.ZipFile, name: str) -> pd.DataFrame:
    if name not in archive.namelist():
        return pd.DataFrame()
    return pd.read_csv(archive.open(name), sep=";", encoding="latin-1", dtype=str, keep_default_na=False)


def read_indices(raw: Path) -> pd.DataFrame:
    frames = []
    for path in sorted(raw.glob("dfp_cia_aberta_*.zip")):
        year = path.stem[-4:]
        with zipfile.ZipFile(path) as archive:
            frame = read_csv_member(archive, f"dfp_cia_aberta_{year}.csv")
            if not frame.empty:
                frame["archive"] = path.name
                frames.append(frame)
    if not frames:
        raise ValueError("Nenhuma DFP local. Execute a coleta primeiro.")
    return pd.concat(frames, ignore_index=True).drop_duplicates()
