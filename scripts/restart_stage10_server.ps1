$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$EvidenceFolder = Join-Path $RepoRoot 'docs\evidencias\etapa10'
$ServerStamp = Get-Date -Format 'yyyyMMddTHHmmssfff'
$StoppedProcesses = @()
$Connections = @(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)
foreach ($ServerOwner in @($Connections | Select-Object -ExpandProperty OwningProcess -Unique)) {
    $OwnerInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $ServerOwner"
    $ParentInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $($OwnerInfo.ParentProcessId)"
    $OwnerIsServer = $OwnerInfo.CommandLine -match 'fcf\.cli[\s"'']+serve'
    $WorkspaceOwned = $OwnerInfo.CommandLine.Contains($RepoRoot) -or ($ParentInfo -and $ParentInfo.CommandLine.Contains($RepoRoot) -and $ParentInfo.CommandLine -match 'fcf\.cli[\s"'']+serve')
    if (-not ($OwnerIsServer -and $WorkspaceOwned)) { throw "Porta 8000 pertence a outro processo; PID $ServerOwner preservado." }
    Stop-Process -Id $ServerOwner -Force
    $StoppedProcesses += $ServerOwner
    if ($ParentInfo -and $ParentInfo.CommandLine.Contains($RepoRoot) -and $ParentInfo.CommandLine -match 'fcf\.cli[\s"'']+serve') {
        Stop-Process -Id $ParentInfo.ProcessId -Force -ErrorAction SilentlyContinue
        $StoppedProcesses += $ParentInfo.ProcessId
    }
}
$StdOutFile = Join-Path $EvidenceFolder "server_${ServerStamp}_stdout.txt"
$StdErrFile = Join-Path $EvidenceFolder "server_${ServerStamp}_stderr.txt"
$NewServer = Start-Process -FilePath (Join-Path $RepoRoot '.venv\Scripts\python.exe') -ArgumentList @('-m','fcf.cli','serve') -WorkingDirectory $RepoRoot -WindowStyle Hidden -RedirectStandardOutput $StdOutFile -RedirectStandardError $StdErrFile -PassThru
$Record = @{ timestamp = $ServerStamp; stopped_workspace_server_pids = $StoppedProcesses; started_wrapper_pid = $NewServer.Id; stdout = $StdOutFile; stderr = $StdErrFile; bind = '127.0.0.1:8000' }
$Record | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $EvidenceFolder "server_${ServerStamp}.json") -Encoding UTF8
$Record | ConvertTo-Json
