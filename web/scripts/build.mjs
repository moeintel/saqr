import { cp, mkdir, rm } from "node:fs/promises";
import { resolve } from "node:path";
import { publishCourseMap } from './course-map.mjs';
import { publishHandoff } from './handoff.mjs';
import { publishRefactorJourney } from './refactor-journey.mjs';
import { roleContract } from './role-contract.mjs';

import {buildAixora} from './aixora.mjs';
import {buildAixoraNote} from './aixora-note.mjs';
import {buildAixoraInvestment} from './aixora-investment.mjs';

const root = resolve(import.meta.dirname, "..");
const source = resolve(root, "src");
const output = resolve(root, "dist");

await roleContract({check:true});
await buildAixora({check:true});
await buildAixoraNote({check:true});
await buildAixoraInvestment({check:true});
await publishCourseMap(resolve(source,'ai-project/assets/course-map'));
await publishHandoff(resolve(source,'ai-project/assets/handoff'));
await publishRefactorJourney(resolve(source,'ai-project/assets/refactor-journey'));
await rm(output, { recursive: true, force: true });
await mkdir(output, { recursive: true });
await cp(source, output, { recursive: true, verbatimSymlinks: true });
console.log(`Built Saqr web assets at ${output}`);
