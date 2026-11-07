const motifs = [
  ['Profile<br>workloads', '<path d="M3 18h18M4 13l4-4 4 3 7-7"/><circle cx="19" cy="5" r="1.5"/>'],
  ['Evaluate<br>resources', '<rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01m4-10h6m-6 10h6"/>'],
  ['Recommend<br>a plan', '<path d="M5 3v18m7-18v18m7-18v18"/><rect x="3" y="7" width="4" height="4" rx="1"/><rect x="10" y="13" width="4" height="4" rx="1"/><rect x="17" y="5" width="4" height="4" rx="1"/>'],
  ['Validate<br>outcomes', '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>']
];
const icon = drawing => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">'+drawing+'</svg>';
const strataInitial = `<svg class="aixora-strata-symbol" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
  <path fill="#173B57" d="M26 7h12l19 52H46L32 18l-5.3 15.1-11.2 3.1Z"/>
  <path fill="#742D3E" d="M5 41 21 36l16 5-16 5Z"/>
  <path fill="#607784" d="M5 48l7-2.2 9 2.8 9-2.8 7 2.2-16 5Z"/>
  <path fill="#96523C" d="m5 54.5 7-2.2 9 2.8 9-2.8 7 2.2-16 5Z"/>
</svg>`;
const strataLetters = `<svg class="cover-strata-letters" viewBox="0 0 226 64" fill="#173B57" fill-rule="evenodd" aria-hidden="true" focusable="false">
  <path d="M0 7h19v9h-5v34h5v9H0v-9h5V16H0Z"/>
  <path transform="translate(-2)" d="M28 7h12l9.5 16.5L59 7h12L55.5 32.5 72 59H59.5l-10-17-10 17H27l16-26.5Z"/>
  <path transform="translate(-4)" d="M90 7h25l10 10v32l-10 10H90L80 49V17Zm4 10-4 4v24l4 4h17l4-4V21l-4-4Z"/>
  <path transform="translate(-6)" d="M135 7h29l10 10v16l-7 7 13 19h-12l-12-18h-11v18h-10Zm10 10v14h15l4-4v-6l-4-4Z"/>
  <path transform="translate(-8)" d="M203 7h12l19 52h-11l-4-12h-20l-4 12h-11Zm-.5 31h13l-6.5-20Z"/>
</svg>`;

export function renderAixoraCover(documentSource) {
  const artwork = new URL('./cover-engineering-study.png', import.meta.url).href;
  const subtitle = documentSource.blocks[1].html.replace(/^<h2[^>]*>/, '<p class="cover-subtitle">').replace(/<\/h2>$/, '</p>');
  const introduction = documentSource.headerHtml.replace(' Through ', '</p><p>Through ');
  return `<article class="aixora-cover" aria-labelledby="aixora-cover-title">
    <div class="cover-masthead">
      <p>Capstone research proposal</p>
    </div>
    <p class="cover-date"><time datetime="2026-11">November 2026</time></p>
    <figure class="cover-art">
      <img src="${artwork}" width="804" height="1956" alt="Illustrative compute lab with a closed GPU server installed in a ventilated rack">
      <figcaption class="cover-study">
        <p class="cover-study-label">Illustrative engineering study</p>
        <p class="cover-study-title">One workload. One host.</p>
        <p class="cover-study-note">Same inference model · Same 8-GPU server</p>
        <table aria-label="Candidate execution and placement plans">
          <thead><tr><th scope="col">Plan</th><th scope="col">Tensor split</th><th scope="col">GPU placement</th></tr></thead>
          <tbody>
            ${[2,4].map((count,index)=>`<tr>
              <th scope="row">${index===0?'A':'B'}</th>
              <td>${count}-way</td>
              <td><div class="cover-gpu-slots" role="img" aria-label="GPUs 0 through ${count-1} selected out of 8">
                ${Array.from({length:8},(_,slot)=>`<span${slot<count?' class="selected"':''} aria-hidden="true">${slot}</span>`).join('')}
              </div></td>
            </tr>`).join('')}
          </tbody>
        </table>
        <p class="cover-study-note">Benchmark latency and GPU-hours</p>
      </figcaption>
    </figure>
    <div class="cover-copy">
      <h2 id="aixora-cover-title" aria-label="AIXORA">${strataInitial}${strataLetters}</h2>
      ${subtitle}
      <div class="cover-introduction"><p>${introduction}</p></div>
    </div>
    <ul class="cover-motifs">${motifs.map(([label,drawing])=>'<li>'+icon(drawing)+'<span>'+label+'</span></li>').join('')}</ul>
    <footer class="cover-footer">
      <dl>
        <div><dt>Proposed by</dt><dd>Mohammad Abu Jafar</dd></div>
        <div><dt>Program</dt><dd>MAAI Class of 2027<br>MBZUAI</dd></div>
        <div><dt>Supervisor</dt><dd>Prof. Manzoor Khan</dd></div>
      </dl>
      <div class="cover-imprint"><span>MBZUAI</span><span aria-hidden="true"></span><span>Capstone research proposal</span></div>
    </footer>
  </article>`;
}
