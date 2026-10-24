const layouts = {
  current: {title:'Before · existing top row', reason:'Your original Command screenshot for direct comparison.', tradeoff:'One row is compact, but you want a more deliberate top composition.', caption:'Existing screen'},
  'three-two': {title:'A · Three above, two centered underneath', reason:'01–03 sit across the top. 04–05 form a centered second row. The composition is balanced and easy to scan in sourcing order.', tradeoff:'Uses two full badge heights. The map and case overview move farther down.', caption:'A / Centered 3 + 2'},
  'two-three': {title:'B · Two above, three underneath', reason:'Brief and Research lead the first row. Qualification, Outreach and Commercial Intelligence sit across the second. This is the clearest grouped arrangement.', tradeoff:'The strong lower row feels grounded, but the map still moves as far down as A.', caption:'B / Clearest grouped layout'},
  network: {title:'C · Five specialists around one shared case', reason:'Keep the 3 + 2 arrangement and connect each badge to a quiet central shared-case label. The existing durable sourcing case becomes the visual meeting point.', tradeoff:'Most expressive network concept. Adds a label and visual lines, and occupies the most vertical space.', caption:'C / Shared-case network'},
  wave: {title:'D · A shallow connected wave', reason:'Keep the existing left-to-right 01–05 order. Lower badges 02 and 04 slightly, then tie the group together with one quiet line below the badges.', tradeoff:'More compact than two full rows. The uneven baseline is less formal than the 2 + 3 arrangement.', caption:'D / Creative pick · map starts 200 px sooner than A and B'},
};
const screen=document.querySelector('.screen');
const wrap=document.querySelector('.screen-wrap');
function fitScreen(){const scale=Math.min(wrap.clientWidth/1262.5,1.12);screen.style.transform=`scale(${scale})`;wrap.style.height=`${screen.offsetHeight*scale}px`;}
function showLayout(key){const l=layouts[key];screen.dataset.layout=key;document.querySelector('#option-title').textContent=l.title;document.querySelector('#option-reason').textContent=l.reason;document.querySelector('#option-tradeoff').textContent=l.tradeoff;document.querySelector('#screen-caption').textContent=l.caption;for(const b of document.querySelectorAll('button[data-layout]'))b.setAttribute('aria-pressed',String(b.dataset.layout===key));fitScreen();}
for(const b of document.querySelectorAll('button[data-layout]'))b.addEventListener('click',()=>showLayout(b.dataset.layout));
new ResizeObserver(fitScreen).observe(wrap);
showLayout('wave');
