const labels = {
  font: {
    'inter-semibold': 'Inter Semibold · 600',
    'inter-regular': 'Inter Regular · 400',
    'source-serif': 'Source Serif 4 Semibold · 600'
  },
  placement: { right: 'Text to the right', below: 'Text below the falcon', left: 'Text to the left' }
};

function updateTypography() {
  const font = document.querySelector('[name="font"]:checked').value;
  const size = document.querySelector('[name="size"]:checked').value;
  const placement = document.querySelector('[name="placement"]:checked').value;
  document.documentElement.style.setProperty('--app-font', `${size}px`);
  for (const sample of document.querySelectorAll('.live-lockup')) {
    sample.dataset.font = font;
    sample.dataset.placement = placement;
  }
  document.getElementById('font-output').textContent = labels.font[font];
  document.getElementById('size-output').textContent = `${size}px · title case`;
  document.getElementById('placement-output').textContent = labels.placement[placement];
}

for (const input of document.querySelectorAll('.controls input')) {
  input.addEventListener('change', updateTypography);
}
document.getElementById('reset').addEventListener('click', () => {
  document.querySelector('[name="font"][value="inter-semibold"]').checked = true;
  document.querySelector('[name="size"][value="36"]').checked = true;
  document.querySelector('[name="placement"][value="right"]').checked = true;
  updateTypography();
});
updateTypography();
