import {renderFamilyIcon} from './icons.js';
import {iconMotionIsQuiet, playIconMotion} from './motion.js';

export function mountFamilyIconSlots(root) {
  root.querySelectorAll('[data-saqr-icon]').forEach(slot => {
    slot.innerHTML = renderFamilyIcon(slot.dataset.saqrIcon, {size:20});
  });
}

// Capture before route handlers redraw their content. Never delay or cancel an action.
export function bindFamilyIconClicks(root) {
  const onClick = event => {
    const control = event.target.closest?.('button,a,summary');
    if (!control || control.matches(':disabled,[aria-disabled="true"]')) return;
    const icons = [...control.querySelectorAll('svg.saqr-family-icon')].filter(svg => !svg.closest('.agent-orbit .connection-plug'));
    if (!icons.length && control.matches('[data-desk-agent]')) {
      const role = control.closest('.staff-badge')?.querySelector('.activity-icon svg.saqr-family-icon');
      if (role) icons.push(role);
    }
    const quiet = iconMotionIsQuiet(root.documentElement, window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    icons.forEach(svg => playIconMotion(svg, svg.dataset.familyIcon, {quiet}));
  };
  root.addEventListener('click', onClick, {capture:true});
  return () => root.removeEventListener('click', onClick, {capture:true});
}
