// Approved one-shot icon gestures. Artwork and palette remain independent of motion.
const still = 'translate(0,0) rotate(0deg) scale(1)';
const gesture = (label, transforms, duration = 620, target = 'whole') => ({
  label, duration, target, frames: transforms.map(transform => ({transform}))
});
export const iconMotions = Object.freeze({
  command: gesture('Focus settles', [still,'scale(.96)','scale(1.045)',still],540),
  cases: gesture('Dossier opens', [still,'rotate(-5deg) translateY(-1px)','rotate(2deg)',still],660),
  suppliers: gesture('An offer is presented', [still,'translateY(1px) scale(.98)','translateY(-4px) scale(1.035)',still],720),
  quotations: {...gesture('Offer tag swings', ['rotate(0deg)','rotate(9deg)','rotate(-5deg)','rotate(2deg)','rotate(0deg)'],760),origin:'50% 15%'},
  evidence: gesture('Sources come together', [still,'translateX(-3px)','translateX(1px) scale(1.025)',still],620),
  settings: gesture('Sliders adjust', ['translateX(0)','translateX(15px)','translateX(-9px)','translateX(0)'],720,'accent'),
  brief: gesture('The pen makes its mark', [still,'rotate(-4deg) translate(1px,1px)','rotate(2deg) translate(-1px,0)',still],650),
  research: gesture('A lens follows the leads', [still,'translate(2px,-2px)','translate(3px,1px)','translate(-1px,2px)',still],780),
  qualification: gesture('A fit is confirmed', [still,'scale(.95)','scale(1.065)',still],560),
  outreach: gesture('A message moves out', ['translate(0,0)','translate(6px,-10px)','translate(0,0)'],720,'accent'),
  commercial: gesture('Two offers balance', [still,'rotate(-5deg)','rotate(4deg)','rotate(-1deg)',still],800),
  method: gesture('A path advances', [still,'translateX(2px)','translateX(5px)','translateX(1px)',still],720),
  connections: gesture('The plug seats', [still,'translateY(-3px)','translateY(1px) scale(.98)',still],580),
  sources: gesture('A page opens', [still,'perspective(180px) rotateY(-16deg)','perspective(180px) rotateY(5deg)',still],740),
  saved: gesture('Work is put away', [still,'translateY(-2px) scale(1.02)','translateY(2px) scale(.97)',still],620),
  upload: gesture('An arrow rises', ['translateY(0)','translateY(4px)','translateY(-17px)','translateY(0)'],700,'accent'),
  download: gesture('An arrow arrives', ['translateY(0)','translateY(-10px)','translateY(14px)','translateY(0)'],700,'accent'),
  search: gesture('A closer look', [still,'scale(1.12)','scale(.985)',still],660),
  working: gesture('One quiet progress turn', ['rotate(0deg)','rotate(360deg)'],880),
  'needs-you': gesture('A bell calls softly', [still,'rotate(-9deg)','rotate(8deg)','rotate(-4deg)','rotate(2deg)',still],760),
  paused: gesture('A pause holds', [still,'scaleX(.86)','scaleX(.86)',still],660),
  complete: gesture('A check lands', [still,'scale(.88) rotate(-4deg)','scale(1.09) rotate(1deg)',still],560),
  warning: {...gesture('A restrained attention pulse', [],600,'accent'),frames:[{opacity:1},{opacity:.35},{opacity:1},{opacity:.6},{opacity:1}]},
  locked: gesture('The lock closes', [still,'translateY(-2px) scaleY(1.04)','translateY(1px) scaleY(.96)',still],560),
  location: gesture('A pin finds its place', [still,'translateY(-6px)','translateY(2px)','translateY(-1px)',still],740),
  calendar: gesture('A calendar leaf turns', [still,'perspective(180px) rotateX(18deg) translateY(-1px)','perspective(180px) rotateX(-4deg)',still],760),
  budget: gesture('A wallet opens gently', [still,'perspective(180px) rotateY(13deg) scaleX(.97)','perspective(180px) rotateY(-3deg)',still],700),
  messages: gesture('A reply follows', [still,'translateX(-2px) rotate(-2deg)','translateX(2px) rotate(2deg)',still],680),
  history: gesture('A moment is revisited', ['rotate(0deg)','rotate(-28deg)','rotate(3deg)','rotate(0deg)'],740),
  profile: gesture('A quiet greeting', [still,'translateY(-1px) scale(1.035)','translateY(1px)',still],580)
});
const running = new WeakMap();

export function iconMotionIsQuiet(root, systemReducedMotion = false) {
  return root.dataset.projectMotion === 'quiet'
    || root.classList.contains('reduced-motion') || systemReducedMotion;
}

export function playIconMotion(svg, name, {quiet = false} = {}) {
  if (!Object.hasOwn(iconMotions, name)) throw new RangeError(`Unknown icon motion: ${name}`);
  const motion = iconMotions[name];
  running.get(svg)?.cancel();
  running.delete(svg);
  if (quiet) {
    svg.dataset.motionState = 'quiet';
    delete svg.dataset.motionDuration;
    delete svg.dataset.motionTarget;
    return null;
  }
  const target = motion.target === 'accent' ? svg.querySelector('image[data-tone="accent"]') : svg;
  target.style.transformOrigin = motion.origin || '50% 50%';
  const animation = target.animate(motion.frames, {
    duration: motion.duration, easing: 'cubic-bezier(.22,.7,.25,1)', iterations: 1, fill: 'none'
  });
  running.set(svg, animation);
  svg.dataset.motionState = animation.playState;
  svg.dataset.motionDuration = String(animation.effect.getTiming().duration);
  svg.dataset.motionTarget = motion.target;
  const settle = () => {
    if (running.get(svg) === animation) {
      running.delete(svg);
      svg.dataset.motionState = 'idle';
    }
  };
  animation.finished.then(settle, settle);
  return animation;
}
