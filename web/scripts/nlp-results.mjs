// Project only the public report inputs and saved outputs. Never run the study here.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const root = resolve(import.meta.dirname, '../..');
const target = resolve(root, 'web/src/agents/nlp-saved-tests.js');
function read(path, expected) {
  const bytes = readFileSync(resolve(root, path));
  if (expected && createHash('sha256').update(bytes).digest('hex') !== expected) throw Error('Changed NLP evidence: '+path);
  return JSON.parse(bytes);
}

// These are reported follow-up counts, kept outside the submitted pilot.
function followUpTables() {
  const project=resolve(root,'web/src/ai-project');
  const reader=readFileSync(resolve(project,'anlp-presentation-view.js'),'utf8');
  const expected=reader.match(/const expected = '([0-9a-f]{64})'/)?.[1];
  const deck=readFileSync(resolve(project,'assets/anlp-presentation/Saqr_ANLP_Presentation.html'));
  if(createHash('sha256').update(deck).digest('hex')!==expected)throw Error('Unverified ANLP presentation');
  const html=deck.toString().split('<div class="period">15 Dec / After submission</div>');
  if(html.length!==2)throw Error('Check the follow-up period on slide 12');
  function rows(caption,count,width) {
    const body=html[1].split('<caption>'+caption+'</caption>')[1]?.split('</table>')[0]||'';
    const table=[...body.matchAll(/<tr[^>]*>(.*?)<\/tr>/gs)].map(row=>
      [...row[1].matchAll(/<td>(.*?)<\/td>/gs)].map(cell=>cell[1].replaceAll('<br>',' · '))).filter(row=>row.length);
    if(table.length!==count || table.some(row=>row.length!==width || row.some(cell=>!cell || /[<>]/.test(cell))))
      throw Error('Changed ANLP follow-up table '+caption);
    return table;
  }
  return {sourceHash:expected,search:rows('Search on public data',2,3),quotes:rows('AI quotation test on 16 excerpts',3,2)};
}

export function savedTests() {
  const paper = 'docs/assessments/applied_nlp/submission-2026-12-10/';
  const publication = read(paper+'NATIVE_PUBLICATION.json');
  const report = read(paper+'report.json', publication.report_sha256);
  const pilot = 'evaluations/nlp/results/diagnostic-pilot-2026-12-10/';
  const result = read(pilot+'result.json', publication.result_sha256);
  const protocol = read('evaluations/nlp/diagnostic_pilot_protocol.json', result.identity.protocol_sha256);
  const pinned = ({path,sha256})=>read(path,sha256);
  const {queries,documents} = pinned(protocol.data.retrieval);
  const {extraction} = pinned(protocol.data.quotation);
  if (result.status !== 'completed' || report.assessed_code_commit !== publication.assessed_code_commit ||
      result.rankings.length !== 40 || result.quotation_outputs.length !== 10) throw Error('Incomplete saved diagnostic');
  const models = protocol.retrieval.manifests.map(file=>{
    const config=pinned(file);
    const {model,revision} = config.manifest || config.reranking.manifest;
    return {model,revision};
  });
  return {
    assessedCommit:report.assessed_code_commit, resultHash:publication.result_sha256,
    execution:{...result.dispatch_counts, seconds:result.elapsed_seconds, calls:result.external_model_api_calls,
      downloads:result.model_downloads, blocked:result.network_attempts_blocked,
      relevance:result.ai_review.relevance.length, quotation:result.ai_review.quotation.length,
      rankings:result.rankings.length, differences:result.paired_query_differences.length},
    models, search:result.retrieval_summary, quotes:result.quotation_summary, followUp:followUpTables(),
    documents:Object.fromEntries(documents.map(d=>[d.id,d.text])),
    queries:queries.map(q=>({...q, rankings:Object.fromEntries(result.rankings.filter(row=>row.query_id===q.id)
      .map(row=>[row.method,row.ranked]))})),
    examples:extraction.map(({id,text,expected})=>({id,text,expected,
      review:result.quotation_outputs.filter(row=>row.case_id===id).flatMap(row=>
        row.fields.filter(f=>f.audit.prediction_supported===false).map(f=>({
          arm:row.arm,field:f.field,reason:f.audit.reason,quote:f.audit.source_quote
        }))),
      ...Object.fromEntries(result.quotation_outputs.filter(row=>row.case_id===id)
        .map(row=>[row.arm,Object.fromEntries(row.fields.map(f=>[f.field,f.predicted]))]))})),
  };
}

function source() {
  return '// Generated from the submitted diagnostic and separate ANLP presentation follow-up by web/scripts/nlp-results.mjs.\nexport default '+
    JSON.stringify(savedTests(),null,2)+';\n';
}
export function checkSavedTests() {
  if (readFileSync(target,'utf8')!==source()) throw Error('Rebuild the saved NLP tables with node scripts/nlp-results.mjs');
}
if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  if (process.argv.includes('--check')) checkSavedTests();
  else writeFileSync(target,source());
}
