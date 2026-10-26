import {readFile, mkdir, writeFile, copyFile} from 'node:fs/promises';
import {resolve} from 'node:path';

const root=resolve(import.meta.dirname,'../..');
const edition='docs/reviews/2026-10-22-combined-course-plan';

// Publish only the read-only course table and its presentation assets.
// The original document, topic choices and dated evidence remain unchanged.
export async function publishCourseMap(destination) {
  const [html,css,record]=await Promise.all([
    readFile(resolve(root,'course-map.html'),'utf8'),
    readFile(resolve(root,edition,'review.css'),'utf8'),
    readFile(resolve(root,'docs/course-map/2026-10-24/map.json'),'utf8'),
  ]);
  await mkdir(destination,{recursive:true});
  await writeFile(resolve(destination,'content.json'),JSON.stringify({
    html,css,topicIds:JSON.parse(record).rows.map(row=>row.id),
  })+'\n');
  await copyFile(resolve(root,edition,'assets/course-topic-icons-v1.png'),resolve(destination,'topic-icons.png'));
}
