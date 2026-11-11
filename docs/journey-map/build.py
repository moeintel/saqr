"""Build/check a private-data-free professor journey from pinned repository sources."""
from pathlib import Path
import argparse
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROPOSAL_LOCK = 'docs/governance/fall-2026-final/SOURCE_LOCK.json'
MASTER_LOCK = 'docs/governance/reference-v3.1/SOURCE_LOCK.json'
ROLE_CONTRACT = 'backend/src/saqr/contracts/agent_roles.json'
STYLE_LOCK = 'docs/design/architecture-style/STYLE_LOCK.json'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def escaped(text):
    return html.escape(str(text), quote=True)

def anchor(heading):
    return re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-')

def sources(items):
    return '<ul class="source-list">' + ''.join(
        f'<li><a href="../../{escaped(p)}"><code>{escaped(p)}</code></a></li>' for p in items) + '</ul>'

def prepare():
    data = json.loads((HERE / 'content.json').read_text(encoding='utf-8'))
    proposal = json.loads((ROOT / PROPOSAL_LOCK).read_text(encoding='utf-8'))
    assert digest(ROOT / proposal['canonicalPath']) == proposal['canonicalSha256'], 'The approved final PDF bytes changed'
    lock = json.loads((ROOT / MASTER_LOCK).read_text(encoding='utf-8'))
    roles = json.loads((ROOT / ROLE_CONTRACT).read_text(encoding='utf-8'))
    style = json.loads((ROOT / STYLE_LOCK).read_text(encoding='utf-8'))
    master_path = ROOT / lock['canonicalPath']
    assert digest(master_path) == lock['canonicalSha256'], 'The approved Master bytes changed'
    for value in style['approved_reference']['assets'].values():
        assert digest(ROOT / value['path']) == value['sha256'], 'Locked visual reference changed'
    assert len(data['role_flow']) == len(set(data['role_flow'])) == len(roles['roles']) == 4
    assert set(data['role_flow']) == set(roles['roles'])
    for role in data['role_flow']:
        assert data['nodes'][role]['heading'] == roles['labels'][role]
    assert set(data['capabilities']) == {'brief', 'research', 'qualification', 'outreach', 'comparison'}
    for capability in data['capabilities']:
        node = data['nodes']['lead' if capability == 'brief' else
                             'supplier_engagement' if capability == 'outreach' else
                             'commercial_intelligence' if capability == 'comparison' else capability]
        assert node['owner'] == roles['capability_owner'][capability]
    assert data['nodes']['buyer']['owner'] is None
    assert roles['roles']['supplier_intelligence'] == ['research', 'qualification']
    headings = {line.lstrip('# ').strip() for line in master_path.read_text(encoding='utf-8').splitlines() if line.startswith('#')}
    paths = {PROPOSAL_LOCK, proposal['canonicalPath'], MASTER_LOCK, ROLE_CONTRACT, STYLE_LOCK, lock['canonicalPath'], 'docs/architecture.md',
             'docs/implementation-status.md', 'docs/runbook.md'}
    for node in list(data['nodes'].values()) + data['contracts'] + data['crosswalk']:
        paths.update(node['sources'])
    for row in data['crosswalk']:
        assert set(row['nodes']) <= set(data['nodes'])
        assert set(row['sections']) <= headings, row['sections']
    for p in paths:
        assert (ROOT / p).is_file(), f'Missing source: {p}'
    public_text = json.dumps(data)
    for private in ('/Users/', '127.0.0.1', 'OPENAI_API_KEY', 'sk-proj-'):
        assert private not in public_text, f'Private/runtime material: {private}'
    assert not re.search(r'\b(?:case|document|supplier)_[0-9a-f]{16,}\b', public_text), 'Private record identifier'
    return data, proposal, lock, roles, paths


def make_svg(labels):
    out = []
    def add(s): out.append(s)
    def text(x, y, value, size=21, color='#2b2d2f', weight=400, align='start', extra=''):
        add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}" {extra}>{escaped(value)}</text>')
    def rect(x, y, w, h, color='#d6d8d5', fill='#fbf9f4', extra=''):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" stroke="{color}" fill="{fill}" {extra}/>')
    def arrow(d, extra=''):
        add(f'<path d="{d}" fill="none" stroke="#6d6b67" stroke-width="2" marker-end="url(#arrow)" {extra}/>')
    def button(key, name):
        add(f'<g class="map-choice" data-select="{key}" tabindex="0" role="button" aria-label="Explain {escaped(name)}"><title>{escaped(name)}</title>')
    def role(key, n, y, height, subtitle):
        add(f'<g class="role-container" data-role-container="{key}" role="group" aria-label="Role {escaped(labels[key])}">')
        rect(100, y, 1040, height, '#173b57')
        button(key, labels[key]);text(132,y+41,f'{n}. {labels[key]}',31,'#173b57',700)
        text(132,y+71,subtitle,18,'#6d6b67');add('</g>')
    add('''<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="2340" viewBox="0 0 1240 2340" role="img" aria-labelledby="journey-title journey-description"><title id="journey-title">Saqr technical journey: four roles and five independent capabilities</title><desc id="journey-description">The four role containers are Sourcing Lead, Supplier Intelligence, Supplier Engagement and Negotiation, and Commercial Intelligence. Research and Qualification are nested inside Supplier Intelligence and can each be used directly. The collection branch is a separate approved finite job that opens no model, private case or mailbox. The buyer decision is a human boundary. Feedback returns changed evidence to the relevant checks.</desc><defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="#6d6b67" stroke-width="1.4"/></marker></defs><rect width="1240" height="2340" fill="#f3f0e8"/><style>text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif}.map-choice{cursor:pointer}.map-choice:focus{outline:none}.map-choice:focus>rect{stroke:#742d3e;stroke-width:3}.map-choice.active>rect{stroke:#742d3e;stroke-width:2.5}.map-choice:focus text:first-of-type{fill:#742d3e;text-decoration:underline}.role-container.active>rect:first-of-type{stroke:#742d3e;stroke-width:2.5}.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}</style>''')
    text(100,34,'SAQR / FALL 2026 / FOUR ROLES · FIVE CAPABILITIES',16,'#173b57',600,extra='class="mono"')
    rect(100,62,1040,112)
    text(620,99,'One durable sourcing case',30,'#173b57',700,'middle')
    text(620,131,'Direct entry: Brief · Research · Qualification · Outreach · Comparison',21,'#2b2d2f',400,'middle')
    text(620,157,'Typical journey below; independent tasks need no Lead delegation.',18,'#6d6b67',400,'middle')
    arrow('M620 178V219')
    role('lead',1,230,210,'Brief preparation plus explicitly bounded strategy / coordination')
    rect(140,320,960,76,fill='#eef2f5');text(164,350,'Goal + source documents → proposed facts / unknowns → buyer confirmation',23,'#173b57',600)
    text(164,379,'Confirmed requirement and authority versions bind dependent work.',21)
    text(132,422,'Optional delegation: scope · eligible actions · decision/work-item limits · original deadline',18,'#6d6b67')
    add('</g>');arrow('M620 444V479')
    role('supplier_intelligence',2,490,792,'ONE ROLE · Research and Qualification remain separate, independent tools')
    button('research','Research inside Supplier Intelligence');rect(140,588,960,454,fill='#eef2f5')
    text(164,621,'2A. Research',27,'#173b57',700)
    rect(168,641,904,73);text(190,672,'Index-first checkpoint + bound receipt',23,'#173b57',650)
    text(190,699,'Saved-case evidence · private directory · permitted public supplier index',20)
    arrow('M443 718V737')
    rect(168,744,550,86);text(188,773,'Retrieve and rank permitted records',23,'#173b57',650)
    text(188,801,'BM25 · optional vectors / RRF60 · optional TinyBERT',18)
    arrow('M443 834V850')
    rect(168,857,550,87);text(188,887,'RAG + complete material-claim review',22,'#173b57',650)
    text(188,916,'Exact passages / citations · all-condition coverage',19)
    rect(764,743,304,200,fill='#f4edef');text(784,775,'Separate collection job',22,'#173b57',650)
    text(784,804,'Reviewed public gap + approval',17,'#742d3e',600)
    text(784,833,'Trusted hubs / Common Crawl',18)
    text(784,859,'Admitted current sites; log attempts',17)
    text(784,886,'Update index → explicit re-search',17)
    text(784,915,'No model, private case or mailbox',16,'#742d3e',600)
    arrow('M722 900H760');text(741,883,'gap',13,'#6d6b67',500,'middle')
    arrow('M1072 842H1086V679H1076')
    arrow('M443 948V964H620V976')
    rect(168,982,904,42);text(620,1010,'Reviewed candidates + exact evidence + unresolved gaps',22,'#173b57',650,'middle')
    add('</g>')
    arrow('M620 1046V1072');text(643,1067,'Optional reviewed handoff; Qualification also permits direct entry',15,'#6d6b67')
    button('qualification','Qualification inside Supplier Intelligence');rect(140,1084,960,143,fill='#f4edef')
    text(164,1119,'2B. Qualification',27,'#173b57',700)
    text(164,1150,'Deterministic mandatory checks → pass / fail / unknown; then preferences.',21)
    text(164,1179,'Current supplier evidence · requirement keys · quantity / unit / scope · validity',19)
    text(164,1207,'Research relevance and model assertions cannot supply a missing mandatory fact.',18,'#6d6b67')
    add('</g>');text(132,1259,'Incomplete review or missing evidence stays Partial / Unknown and blocks dependent readiness.',18,'#89651f')
    add('</g>');arrow('M620 1286V1320')
    role('supplier_engagement',3,1332,210,'Supplier-specific RFQs, clarifications, negotiation drafts and versioned replies')
    text(132,1436,'Controlled draft → permitted sandbox / reviewed manual response → offer revision',22)
    text(132,1470,'Check recipient, concessions, rounds, deadline and current mandate before any effect.',20)
    text(132,1514,'PHASE 2: live Outlook loop and approved notices require separate implementation / release.',17,'#89651f')
    add('</g>');arrow('M620 1546V1580')
    arrow('M1144 1440H1184V1155H1104');text(1206,1300,'New supplier evidence → Qualification (2B)',14,'#6d6b67',400,'middle','transform="rotate(-90 1206 1300)"')
    role('commercial_intelligence',4,1592,228,'Source-bound offer extraction, deterministic arithmetic and current comparison')
    text(132,1697,'Offer terms → source validation → eligibility gates → exact cost arithmetic → comparison',21)
    text(132,1732,'Quantity × rate + applicable charges / stated tax; preserve scope, currency and validity.',20)
    text(132,1765,'Qualified-supplier minimum and comparable-offer minimum remain independent.',20)
    text(132,1799,'Missing terms → Incomplete / HOLD. Quoted, accepted and paid amounts stay distinct.',18,'#6d6b67')
    add('</g>');arrow('M96 1710H57V1440H96');text(35,1580,'Unresolved supplier terms → Engagement',14,'#6d6b67',400,'middle','transform="rotate(-90 35 1580)"')
    arrow('M620 1824V1860')
    button('buyer','Buyer decision and return paths');rect(140,1872,960,145,'#89651f')
    text(620,1916,'Buyer decision · human authority',30,'#173b57',700,'middle')
    text(620,1950,'Supported options + calculation basis + trade-offs + unresolved costs',21,'#2b2d2f',400,'middle')
    text(620,1986,'Proceed, clarify or stop. No autonomous award, signing, purchasing or payment.',19,'#742d3e',600,'middle')
    add('</g>')
    rect(100,2053,1040,58);text(620,2079,'Requirement change → buyer confirmation (1) → new version → affected checks again',20,'#173b57',600,'middle')
    text(620,2101,'Missing evidence / lost rights / failed review / exhausted limits → explained hold',17,'#89651f',400,'middle')
    rect(100,2141,1040,122)
    text(620,2173,'SHARED HARNESS + MODEL SERVICE + DURABLE STATE',18,'#173b57',650,'middle','class="mono"')
    text(620,2206,'Browser / FastAPI ↔ shared workflow ↔ Model Service (language / local ranking)',20,'#2b2d2f',400,'middle')
    text(620,2237,'Native validation → SQLite + protected files; versioned state, usage receipts and recovery',18,'#6d6b67',400,'middle')
    text(620,2306,'Arrows show information flow, not concurrency or mandatory delegation. Technical contracts follow below.',17,'#6d6b67',400,'middle')
    add('</svg>')
    svg=''.join(out)
    tree=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
    containers=tree.findall('.//s:g[@data-role-container]',ns)
    assert len(containers)==4
    owner=next(x for x in containers if x.attrib['data-role-container']=='supplier_intelligence')
    assert {x.attrib['data-select'] for x in owner.findall('.//s:g[@data-select]',ns)} >= {'research','qualification'}
    assert not tree.findall('./s:g[@data-select="qualification"]',ns)
    return svg


def outputs():
    data,proposal,lock,roles,paths=prepare();svg=make_svg(roles['labels'])
    pdf = escaped('../../' + proposal['canonicalPath'])
    role_nav=''.join(f'<a href="#{k}" data-select="{k}">{escaped(roles["labels"][k])}</a>' for k in data['role_flow'])
    contracts=''.join(f'<article class="contract"><h3>{escaped(x["title"])}</h3><p>{escaped(x["body"])}</p>{sources(x["sources"])}</article>' for x in data['contracts'])
    cross=''.join('<tr><th scope="row">'+escaped(x['topic'])+'</th><td>'+ '<br>'.join(f'<a href="../reference/{Path(lock["canonicalPath"]).name}#{anchor(s)}">{escaped(s)}</a>' for s in x['sections'])+'</td><td>'+sources(x['sources'])+'</td></tr>' for x in data['crosswalk'])
    evidence=''.join(f'<article><h3>{escaped(t)}</h3><p>{escaped(b)}</p></article>' for t,b in data['evidence'])
    embedded=json.dumps({'nodes':data['nodes'],'labels':roles['labels']},ensure_ascii=False).replace('</','<\\/')
    page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escaped(data['title'])}</title><link rel="stylesheet" href="styles.css"></head><body><a class="skip" href="#journey">Skip to journey</a><header><div class="meta">SAQR / FACULTY EXPLAINER / {data['date']}</div><h1>One case. Four roles. Five capabilities.</h1><p>Research and Qualification are two tools <strong>inside Supplier Intelligence</strong>. One shared Model Service; the buyer retains commercial authority.</p><div class="badges"><span>FALL 2026 FINAL PROPOSAL</span><span>IMPLEMENTATION ≠ INDEPENDENT QUALITY</span><span>LIVE ENGAGEMENT: PHASE 2</span></div></header><nav class="section-nav" aria-label="Document sections"><a href="#journey">Journey map</a><a href="#contracts">Technical contracts</a><a href="#alignment">Proposal crosswalk</a><a href="#evidence">Evidence & limits</a></nav><main><section id="journey" aria-labelledby="journey-heading"><div class="section-head"><div><div class="meta">TYPICAL JOURNEY · DIRECT SPECIALIST ENTRY REMAINS AVAILABLE</div><h2 id="journey-heading">The four-role workflow</h2></div><a href="map.svg">Open editable SVG ↗</a></div><div class="role-nav" aria-label="Select a role">{role_nav}</div><div class="map-layout"><div class="diagram">{svg}</div><aside id="explanation" aria-live="polite"><div class="meta" id="owner"></div><h2 id="node-heading"></h2><p id="purpose"></p><div id="features"></div><div class="boundary"><strong>Boundary</strong><p id="boundary"></p></div><h3>Implementation references</h3><div id="node-sources"></div></aside></div></section><section id="contracts"><div class="meta">NATIVE CHECKS / SOURCE AND EXECUTION CONTRACTS</div><h2>Technical contracts across the journey</h2><p>Language models interpret and propose. Native code retains permissions, version checks, arithmetic, mandatory conditions, execution and accounting. Ordinary advisory chat has schema/citation/currentness checks; complete material-claim support review is a separate Research/Lead contract.</p><div class="contracts">{contracts}</div></section><section id="alignment"><div class="meta">AUTHORITY / TRACEABILITY</div><h2>Proposal and technical crosswalk</h2><p>Use the <a href="{pdf}">locked 19-page Final Proposal</a> for scope and the <a href="{pdf}#page=13">architecture annex</a> for the Production target. The {len(data['crosswalk'])} rows cite preserved Master v3.1 technical detail and implementation sources. <a href="SOURCE.json">Pinned source manifest</a> · <a href="README.md">Rebuild and review instructions</a>.</p><div class="hash"><span>FINAL PROPOSAL SHA-256</span><code>{proposal['canonicalSha256']}</code></div><div class="table-scroll"><table><thead><tr><th>Journey / control topic</th><th>Historical Master v3.1 sections</th><th>Implementation / evidence owner</th></tr></thead><tbody>{cross}</tbody></table></div></section><section id="evidence"><div class="meta">ENGINEERING EVIDENCE / RESEARCH AND RELEASE GATES</div><h2>What the diagram does and does not establish</h2><div class="evidence">{evidence}</div><p>Use <a href="../implementation-status.md">Implementation status</a> for exact dated results, <a href="../architecture.md">Architecture</a> for the full current implementation, and <a href="../runbook.md">Runbook</a> for operation. Original proposals, source locks, protocols, exports and course choices remain preserved.</p></section></main><footer>Four role labels and capability ownership come from <code>{ROLE_CONTRACT}</code>. The final PDF, historical crosswalk and locked architecture style are verified during build. This page includes no private case snapshot, credentials, live endpoint or activation control. Opening it grants no processing, acquisition, sending, study, purchase or deployment authority.</footer><script type="application/json" id="journey-data">{embedded}</script><script src="journey.js"></script></body></html>'''
    manifest={'version':1,'date':data['date'],'purpose':'Public professor-facing derived implementation journey; no private case snapshot',
              'proposal':{'path':proposal['canonicalPath'],'sha256':proposal['canonicalSha256'],'pages':proposal['pages']},
              'historical_master_crosswalk':{'path':lock['canonicalPath'],'sha256':lock['canonicalSha256'],'sections':str(len(data['crosswalk']))+' checked crosswalk topics'},
              'role_contract':{'path':ROLE_CONTRACT,'version':roles['version'],'roles':roles['roles']},
              'qualification_parent':'supplier_intelligence','crosswalk_topics':len(data['crosswalk']),
              'files':{p:digest(ROOT/p) for p in sorted(paths)},
              'authoring':{name:digest(HERE/name) for name in ['content.json','build.py','styles.css','journey.js','README.md']}}
    return {'index.html':page,'map.svg':svg,'SOURCE.json':json.dumps(manifest,indent=2,ensure_ascii=False)+'\n'}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=outputs()
    if args.check:
        for name,body in result.items():
            assert (HERE/name).is_file() and (HERE/name).read_text(encoding='utf-8')==body, f'Rebuild/review {name}'
    else:
        for name,body in result.items():(HERE/name).write_text(body,encoding='utf-8')
    metadata=json.loads(result['SOURCE.json'])
    print(json.dumps({'status':'checked' if args.check else 'built','roles':4,'specialist_capabilities':5,'qualification_parent':'supplier_intelligence','crosswalk_topics':metadata['crosswalk_topics'],'outputs':list(result)}))

if __name__=='__main__':main()
