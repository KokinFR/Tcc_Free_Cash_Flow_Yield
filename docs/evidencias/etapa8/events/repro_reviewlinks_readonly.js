// Evaluate only the rendering helper with real evidence; no browser or network.
const fs = require('fs');
const vm = require('vm');
const crypto = require('crypto');
const source = fs.readFileSync('web/app.js', 'utf8');
const begin = source.indexOf('function reviewLinks(review){');
const end = source.indexOf('\nasync function api', begin);
if (begin < 0 || end < begin) throw new Error('reviewLinks helper not found');
const esc = source.match(/^const esc = .*$/m)[0];
const link = source.match(/^function link\(.*$/m)[0];
const helper = vm.runInNewContext(esc + '\n' + link + '\n' + source.slice(begin, end) + '\nreviewLinks', {URL});
const events = JSON.parse(fs.readFileSync('data/market/bundle.json', 'utf8')).events;
const checks = events.filter(event => Array.isArray(event.supporting_sources)).map(event => {
  const row = {cnpj: event.cnpj, ticker: event.ticker, class_id: event.class_id};
  try { helper(event); row.passed = true; }
  catch (error) { row.passed = false; row.error = String(error); }
  return row;
});
const result = {production_read_only: true, browser_not_started: true,
  app_sha256: crypto.createHash('sha256').update(source).digest('hex'),
  checks, failures: checks.filter(row => !row.passed)};
result.fixture_checks = [
  ['page_list', {supporting_sources:[{url:'https://example.test/annual',pages:[2,3]}]}, ['p. 2, 3']],
  ['page_scalar', {supporting_sources:[{url:'https://example.test/annual',pages:7}]}, ['p. 7']],
  ['page_absent', {supporting_sources:[{url:'https://example.test/annual'}]}, ['Documento oficial']],
  ['auxiliary_without_url', {supporting_sources:[{kind:'raw_fact',issued:'123456789'}]}, ['Registro auxiliar','raw_fact','123456789']],
  ['encoded_sources', {supporting_sources:JSON.stringify([{url:'https://example.test/annual',pages:['8']}])}, ['p. 8']],
  ['malformed_sources', {source:'https://example.test/annual',supporting_sources:'invalid JSON'}, ['Fonte']],
].map(([name, review, expected]) => {
  const html = helper(review);
  return {name, passed:expected.every(text => html.includes(text)) && html.includes('Fontes e justificativa da revisão')};
});
result.fixture_failures = result.fixture_checks.filter(row => !row.passed);
const dateBegin = source.indexOf('function quoteDateRows(c){');
const dateEnd = source.indexOf('\nfunction updateExecutionContext', dateBegin);
const state = {scenario:'current',summary:{as_of:'2026-11-15'}};
const dates = vm.runInNewContext(source.slice(dateBegin,dateEnd)+'\nquoteDateRows', {S:state});
const annualFixture = {document:{DT_REFER:'2026-02-28'},market:{classes:[{class_id:'ON',ticker:'CAML3',price:7.2,price_date:'2026-02-27',price_evidence:{requested_date:'2026-02-28',collected_at:'2026-11-13T17:00:00+00:00'}}]}};
const annualDates = dates(annualFixture)[0];
state.scenario = 'latest'; state.summary.market_date_audit = {requested_date:'2026-11-15'};
const latestFixture = {document:{DT_REFER:'2025-12-31'},market:{classes:[{class_id:'ON',ticker:'CSUD3',price:13.87,price_date:'2026-11-12'}],date_audit:[{class_id:'ON',ticker:'CSUD3',requested_date:'2026-11-15',quote_requested_date:'2026-11-13',effective_quote_date:'2026-11-12',collected_at:'2026-11-13T17:00:00+00:00',reason:'Snapshot anterior preservado'}]}};
const latestDates = dates(latestFixture)[0];
result.date_checks = [
  {name:'individual_noncalendar_annual_reference',passed:annualDates.requested_date==='2026-02-28'&&annualDates.effective_quote_date==='2026-02-27'&&annualDates.collected_at==='2026-11-13T17:00:00+00:00'},
  {name:'requested_snapshot_trading_and_collection_remain_distinct',passed:latestDates.requested_date==='2026-11-15'&&latestDates.quote_requested_date==='2026-11-13'&&latestDates.effective_quote_date==='2026-11-12'&&latestDates.collected_at==='2026-11-13T17:00:00+00:00'&&latestDates.reason==='Snapshot anterior preservado'},
];
fs.writeFileSync('docs/evidencias/etapa8/events/reviewlinks_readonly_reproduction.json', JSON.stringify(result, null, 2));
process.stdout.write(JSON.stringify({checks: checks.length, failures: result.failures,fixtures:result.fixture_checks,date_checks:result.date_checks,fixture_failures:result.fixture_failures}));
if (result.failures.length || result.fixture_failures.length || result.date_checks.some(row=>!row.passed)) process.exitCode = 1;
