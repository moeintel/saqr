// Original editable preview drawings. The outer icon stays fixed; its parts tell the story.
export function renderOrbitRole(index,prefix){
 const lens=`orbit-lens-${prefix}`;
 const drawings=[
  `<path class="icon-frame" d="M21 4H6a2 2 0 0 0-2 2v22a1 1 0 0 0 1 1h17a1 1 0 0 0 1-1V10"/>
   <path class="write-line first" pathLength="1" d="M8 13h10"/><path class="write-line second" pathLength="1" d="M8 18h10"/><path class="write-line third" pathLength="1" d="M8 23h7"/>
   <g class="writing-pen icon-accent"><path fill="var(--icon-paper)" d="m16 15 1-5 9-9 4 4-9 9-5 1Z"/><path d="m25 2 4 4M17 10l4 4M16 15l2-1"/></g>`,
  `<defs><clipPath id="${lens}"><circle cx="12" cy="13" r="7.5"/></clipPath></defs>
   <path class="source-link first" pathLength="1" d="m19 9 6-4"/><path class="source-link second" pathLength="1" d="m20 15 6 2"/>
   <circle class="source-dot first icon-accent-fill" cx="27" cy="4" r="2"/><circle class="source-dot second icon-accent-fill" cx="28" cy="18" r="2"/>
   <circle class="icon-frame" cx="12" cy="13" r="8"/><path class="icon-frame" d="m18 19 8 9m-7-10 1-1"/>
   <g clip-path="url(#${lens})"><path class="lens-data" d="M7 10h7M7 13h9M7 16h5"/><path class="scan-beam icon-accent" d="M4 7h16"/><circle class="found-source icon-accent-fill" cx="15" cy="16" r="1.6"/></g>`,
  `<path class="icon-frame" d="M19 3H5a1 1 0 0 0-1 1v24h12M19 3l5 5v6M19 3v5h5"/>
   <path d="M7 10h4v4H7zM7 18h4v4H7zM14 11h5M14 19h2"/>
   <path class="verify-tick first icon-accent" pathLength="1" d="m7.5 11.5 1.3 1.3 3-3.5"/><path class="verify-tick second icon-accent" pathLength="1" d="m7.5 19.5 1.3 1.3 3-3.5"/>
   <circle class="verification-seal" cx="23" cy="23" r="8" fill="var(--icon-paper)"/><path class="verify-tick third icon-accent" pathLength="1" d="m18.5 23 3 3 5.5-6"/>`,
  `<path class="opening-flap" d="M3 11 16 20 29 11Z" fill="var(--icon-paper)"/>
   <g class="letter-sheet"><rect x="7" y="5" width="18" height="20" rx="1.5" fill="var(--icon-paper)"/><path class="letter-line first icon-accent" pathLength="1" d="M11 9h10"/><path class="letter-line second icon-accent" pathLength="1" d="M11 13h7"/></g>
   <path class="icon-frame" d="M3 11h26v16a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" fill="var(--icon-paper)"/>
   <path d="m3 28 10-9m16 9-10-9"/><path class="closed-flap" d="m3 11 13 9 13-9"/>`,
  `<path class="icon-frame" d="M16 5v22m-6 2h12m-9-2h6"/><circle cx="16" cy="6" r="1.5" fill="var(--icon-paper)"/>
   <g class="balance-beam"><path d="M3 10h26M6 10v9m20-9v9"/><path class="balance-pan" d="M1 19h10q-5 8-10 0Zm20 0h10q-5 8-10 0Z" fill="var(--icon-paper)"/>
    <rect class="offer-weight first icon-accent-fill" x="4" y="15" width="4" height="4" rx=".7"/><rect class="offer-weight second icon-accent-fill" x="24" y="15" width="4" height="4" rx=".7"/></g>
   <path class="decision-check icon-accent" pathLength="1" d="m22 27 2 2 6-6"/>`
 ];
 return `<svg xmlns="http://www.w3.org/2000/svg" class="role-drawing" data-drawing="${['write','scan','verify','letter','balance'][index]}" viewBox="0 0 32 32" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${drawings[index]}</svg>`;
}
