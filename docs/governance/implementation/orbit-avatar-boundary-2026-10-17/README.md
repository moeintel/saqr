# Avatar-boundary badges with tighter tools and vertical metrics

The user clarified that nothing may sit below the portrait bottom, then requested less space between edit/plug/dots and vertically stacked metrics. This supersedes the earlier footer-below-portrait interpretation.

The avatar stays at x4,y40 with its original52×64px size and bottom104. Captions remain larger and tinted above the figures. Each metric now occupies its own13px row, with its number and label inline. Status sits beside the portrait at y81–94; autonomy text and dots occupy94–104. Edit/plug/dot centers75/88/101.5 create a tight, evenly spaced right column. All text and icons end at or above104. The badge is156×108px, with4px of clear bottom padding.

Status type/icons retain their original sizes. The full128px falcon is shifted up7px so its alpha bounds end at104, with no resizing or cropping. Orbit geometry, node size and launch area follow the shorter badge; layout styles, main-icon motion, shape-only tool feedback and control behavior remain intact. Required synchronization includes CSS, Orbit geometry and module/cache references only. The protected source hashes match. Intermediate layout sources are preserved separately.

Verification: both Orbits at1200/1384/1440px,30 badge audits,36 status/mode combinations,30 numeric/unknown metric cases,10 normal edit/connection/metric/status/autonomy click paths, and light/dark screenshot review. No visible content below the avatar, overlap, clipping, horizontal overflow or browser errors. All25 focused and400 frontend tests passed; check and build passed. No backend changes, PDF generation or commits. QA browsers closed; live servers retained.
