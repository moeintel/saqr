import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {editions,coreMap} from '../../docs/design/aixora-vc-options-2026-11-06/content.js';
import {aixoraDocument} from '../src/ai-project/assets/aixora/document.js';

const output=new URL('../src/ai-project/assets/aixora/technical-note.js',import.meta.url);
export async function buildAixoraNote({check=false}={}){
  const edition=editions.systems;
  const note={name:edition.name,sourceSha256:aixoraDocument.sourceSha256,approvedReview:'0d5fb63f',
    contentSha256:createHash('sha256').update(JSON.stringify(edition.pages)).digest('hex'),
    pages:edition.pages,coverage:coreMap};
  const text='// Approved Technical Investment Note projection. Regenerate with web/scripts/aixora-note.mjs.\nexport const aixoraNote = '+JSON.stringify(note,null,2)+';\n';
  if(check){if(await readFile(output,'utf8')!==text)throw new Error('AIXORA Technical Investment Note differs from the selected review');}
  else await writeFile(output,text);
  return note;
}
if(process.argv[1]===fileURLToPath(import.meta.url))await buildAixoraNote({check:process.argv.includes('--check')});
