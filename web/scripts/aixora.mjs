import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';

const escape=value=>value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export function inline(value){
  return value.split(/(\[[^\]]+\]\(https?:\/\/[^)]+\)|\*\*[^*]+\*\*|\*[^*]+\*)/g).map(part=>{
    const link=part.match(/^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/);
    if(link)return '<a href="'+escape(link[2])+'" target="_blank" rel="noopener">'+escape(link[1])+'</a>';
    if(part.startsWith('**')&&part.endsWith('**'))return '<strong>'+escape(part.slice(2,-2))+'</strong>';
    if(part.startsWith('*')&&part.endsWith('*'))return '<em>'+escape(part.slice(1,-1))+'</em>';
    return escape(part);
  }).join('');
}

// Compile only the Markdown constructs in the supplied proposal; no raw HTML.
export function compileAixora(source,header){
  const lines=source.split('\n'),blocks=[],sections=[];
  let i=0;
  function add(tag,body,start,attributes=''){
    const key='aixora-block-'+(blocks.length+1);
    blocks.push({key,tag,raw:lines.slice(start,i).join('\n'),html:'<'+tag+' data-source-block="'+key+'"'+attributes+'>'+body+'</'+tag+'>'});
  }
  while(i<lines.length){
    if(!lines[i].trim()){i++;continue;}
    const start=i,line=lines[i],heading=line.match(/^(#{1,3}) (.+)$/);
    if(heading){
      i++;const level=heading[1].length,title=heading[2];let id='';
      if(level===1)id='aixora-cover';
      else if(level===2&&(/^[0-9]+\./.test(title)||title==='Selected References'))id='aixora-section-'+(sections.length);
      if(id)sections.push({id,title});
      add('h'+level,inline(title),start,id?' id="'+id+'" data-capstone-heading="" tabindex="-1"':'');continue;
    }
    if(line==='---'){i++;add('hr','',start);continue;}
    if(line.startsWith('|')){
      const rows=[];while(i<lines.length&&lines[i].startsWith('|'))rows.push(lines[i++]);
      if(rows.length<2||!/^\|[\s:|\-]+\|$/.test(rows[1]))throw new Error('Unsupported AIXORA table');
      const cells=row=>row.slice(1,-1).split('|').map(c=>c.trim());
      const header=cells(rows[0]),body=rows.slice(2).map(cells);
      if(body.some(row=>row.length!==header.length))throw new Error('Incomplete AIXORA table');
      add('table','<thead><tr>'+header.map(c=>'<th scope="col">'+inline(c)+'</th>').join('')+'</tr></thead><tbody>'+body.map(row=>'<tr>'+row.map(c=>'<td>'+inline(c)+'</td>').join('')+'</tr>').join('')+'</tbody>',start);continue;
    }
    const list=line.match(/^(?:(\d+)\. |(-) )(.+)$/);
    if(list){
      const ordered=!!list[1],items=[];
      while(i<lines.length){const item=lines[i].match(/^(?:(\d+)\. |(-) )(.+)$/);if(!item||!!item[1]!==ordered)break;items.push(inline(item[3]));i++;}
      add(ordered?'ol':'ul',items.map(item=>'<li>'+item+'</li>').join(''),start,ordered?' start="'+list[1]+'"':'');continue;
    }
    const paragraph=[];while(i<lines.length&&lines[i].trim()&&!/^(#{1,3} |---$|\||- |\d+\. )/.test(lines[i]))paragraph.push(inline(lines[i++].trimEnd()));
    if(!paragraph.length)throw new Error('Unparsed AIXORA source line '+(i+1));
    add('p',paragraph.join('<br>'),start);
  }
  return {title:'AIXORA',edition:'Capstone Research Proposal · November 2026',sourceSha256:createHash('sha256').update(source).digest('hex'),headerSha256:createHash('sha256').update(header).digest('hex'),header,headerHtml:inline(header),sections,blocks};
}

export async function buildAixora({check=false}={}){
  const base=new URL('../src/ai-project/assets/aixora/',import.meta.url);
  const document=compileAixora(await readFile(new URL('proposal.md',base),'utf8'),await readFile(new URL('header.md',base),'utf8'));
  const output='// Generated from the exact approved AIXORA Markdown. Run node web/scripts/aixora.mjs.\nexport const aixoraDocument = '+JSON.stringify(document,null,2)+';\n';
  const target=new URL('document.js',base);
  if(check){if(await readFile(target,'utf8')!==output)throw new Error('AIXORA projection differs from its source');}
  else await writeFile(target,output);
  return document;
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
  const result=await buildAixora({check:process.argv.includes('--check')});
  console.log('AIXORA: '+result.blocks.length+' source blocks, '+result.sections.length+' Explore destinations · '+result.sourceSha256);
}
