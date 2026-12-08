import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
import {validateRefactorJourney} from '../src/ai-project/refactor-journey-view.js';

export async function publishRefactorJourney(destination,{root=resolve(import.meta.dirname,'../..')}={}) {
  const source=await readFile(resolve(root,'docs/refactor-journey/catalogue.json'),'utf8');
  validateRefactorJourney(JSON.parse(source));
  if(source.includes('/Users/')||source.includes('owner_principal_id'))throw new Error('Private owner metadata cannot enter the shared journey.');
  await mkdir(destination,{recursive:true});
  await writeFile(resolve(destination,'catalogue.json'),source);
}
