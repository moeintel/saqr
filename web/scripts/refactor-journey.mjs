import {createHash} from 'node:crypto';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
import {validateRefactorJourney,validateJourneyPresentation} from '../src/ai-project/refactor-journey-view.js';

export async function publishRefactorJourney(destination,{root=resolve(import.meta.dirname,'../..')}={}) {
  const source=await readFile(resolve(root,'docs/refactor-journey/catalogue.json'),'utf8');
  const catalogue=validateRefactorJourney(JSON.parse(source));
  const presentation=await readFile(resolve(root,'docs/refactor-journey/presentation.json'),'utf8');
  const summary=validateJourneyPresentation(JSON.parse(presentation),catalogue);
  if(summary.historical_catalogue_sha256!==createHash('sha256').update(source).digest('hex'))throw new Error('Presentation catalogue identity mismatch.');
  if(presentation.includes('/Users/'))throw new Error('Private owner metadata cannot enter the presentation.');
  if(source.includes('/Users/')||source.includes('owner_principal_id'))throw new Error('Private owner metadata cannot enter the shared journey.');
  await mkdir(destination,{recursive:true});
  await writeFile(resolve(destination,'catalogue.json'),source);
  await writeFile(resolve(destination,'presentation.json'),presentation);
}
