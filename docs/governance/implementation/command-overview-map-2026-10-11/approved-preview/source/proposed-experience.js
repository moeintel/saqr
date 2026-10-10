const FLIGHT_MS = 4020; // The approved 220ms delay and complete 3.8s wing cycle.
const MIN_HEIGHT = 340;
const WORK_MIN_WIDTH = 280;

export function readMapSize(raw) {
  try {
    const value = JSON.parse(raw);
    return { width: positive(value?.width), height: positive(value?.height) };
  } catch { return { width: 0, height: 0 }; }
}

function positive(value) {
  return typeof value === "number" && Number.isFinite(value) ? Math.max(0, value) : 0;
}

export function mapGeometry(gridWidth, size = {}) {
  const available = Math.max(0, gridWidth - 16);
  const minimumWidth = available * 9 / 14;
  const maximumWidth = Math.max(minimumWidth, available - WORK_MIN_WIDTH);
  const width = Math.min(maximumWidth, minimumWidth + positive(size.width));
  // Extra height stops when the SVG fills its width; do not add empty navy space.
  const minimumHeight = Math.max(MIN_HEIGHT, Math.min(520, (minimumWidth - 26) * 788 / 1000 + 4));
  const maximumHeight = Math.max(MIN_HEIGHT, Math.min(760, (width - 26) * 788 / 1000 + 4));
  const height = Math.min(maximumHeight, minimumHeight + positive(size.height));
  return { width, height, minimumWidth, maximumWidth, maximumHeight, minimumHeight };
}

export function createMapFlight({ now = () => performance.now(), schedule = setTimeout, cancel = clearTimeout } = {}) {
  let run = null;
  function finish(current = run) {
    if (!current || current !== run) return;
    cancel(current.timer);
    current.layer?.remove();
    run = null;
  }
  return {
    prepare(play, reduced) {
      if (reduced) { finish(); return false; }
      if (play) { finish(); run = { startedAt: null, layer: null }; }
      if (run && run.startedAt !== null && now() - run.startedAt >= FLIGHT_MS) finish();
      return Boolean(run);
    },
    async connect(layer) {
      const current = run;
      if (!current || !layer) return;
      current.layer = layer;
      try {
        // A cold browser must have every pose ready before the clock starts.
        await Promise.all([...layer.querySelectorAll("img")].map(image => image.decode()));
      } catch {
        if (current === run && current.layer === layer) {
          layer.closest(".regional-map-panel,dialog")?.querySelector('[data-action="replay-map-falcon"]')
            ?.setAttribute("title", "Animation could not load. Replay to retry.");
          finish(current);
        }
        return;
      }
      if (current !== run || current.layer !== layer || !layer.isConnected) return;
      if (current.startedAt === null) current.startedAt = now();
      const elapsed = now() - current.startedAt;
      if (elapsed >= FLIGHT_MS) { finish(current); return; }
      layer.classList.add("is-entering");
      for (const animation of layer.getAnimations({ subtree: true })) animation.currentTime = elapsed;
      layer.addEventListener("animationend", event => {
        if (event.target === layer && event.animationName === "falcon-layer-presence") finish(current);
      });
      cancel(current.timer);
      current.timer = schedule(() => finish(current), FLIGHT_MS - elapsed + 50);
    },
    stop: finish,
  };
}

export function createMapExperience({ readSize, saveSize, now = () => performance.now() }) {
  const flight = createMapFlight({ now });
  let size = readMapSize(readSize());
  let observer;
  let cleanup = () => {};
  let entryStartedAt = null;
  const motionStartedAt = now();
  return {
    prepareFlight(play, reduced) {
      if (play) entryStartedAt = now();
      if (reduced) entryStartedAt = null;
      return flight.prepare(play, reduced);
    },
    connect(root) {
      cleanup();
      observer?.disconnect();
      const grid = root.querySelector(".command-dashboard");
      const handle = root.querySelector("[data-map-resize]");
      if (!grid || !handle) return;
      const panel = handle.closest(".regional-map-panel");
      let drag = null;
      const applySize = () => {
        const geometry = mapGeometry(grid.getBoundingClientRect().width, size);
        grid.style.setProperty("--command-map-width", `${geometry.width}px`);
        panel.style.setProperty("--command-map-height", `${geometry.height}px`);
        handle.setAttribute("aria-description", `${Math.round(geometry.width)} by ${Math.round(geometry.height)} pixels. Drag or use arrow keys to enlarge; the starting size is the minimum. Home restores it.`);
        return geometry;
      };
      const persist = () => {
        const saved = saveSize(JSON.stringify(size));
        handle.title = saved === false ? "Size could not be saved; kept for this session." : "Drag right or down to enlarge. Arrow keys also work. Home restores the starting size.";
      };
      applySize();
      // A desk refresh must not fade the geography in again mid-flight.
      for (const canvas of root.querySelectorAll(".command-map-canvas.is-entering,.command-map-expanded-canvas.is-entering")) {
        const elapsed = entryStartedAt === null ? Infinity : now() - entryStartedAt;
        if (elapsed >= 840) canvas.classList.remove("is-entering");
        else for (const animation of canvas.querySelector(".regional-map").getAnimations()) animation.currentTime = elapsed;
      }
      // Keep ongoing map effects in phase across a filter or background update.
      for (const animation of root.getAnimations({ subtree: true })) {
        if (animation.effect?.getTiming().iterations === Infinity) animation.currentTime = now() - motionStartedAt;
      }
      flight.connect(root.querySelector(".regional-falcon-presence"));
      const down = event => {
        if (event.button !== 0 || event.isPrimary === false) return;
        event.preventDefault();
        handle.focus({ preventScroll: true });
        const geometry = applySize();
        drag = { id: event.pointerId, x: event.clientX, y: event.clientY, geometry };
        handle.setPointerCapture(event.pointerId);
        panel.classList.add("is-resizing");
      };
      const move = event => {
        if (!drag || event.pointerId !== drag.id) return;
        size = {
          width: Math.max(0, drag.geometry.width - drag.geometry.minimumWidth + event.clientX - drag.x),
          height: Math.max(0, drag.geometry.height - drag.geometry.minimumHeight + event.clientY - drag.y),
        };
        const geometry = applySize();
        size = { width: geometry.width - geometry.minimumWidth, height: geometry.height - geometry.minimumHeight };
      };
      const end = event => {
        if (!drag || event.pointerId !== drag.id) return;
        drag = null;
        panel.classList.remove("is-resizing");
        if (handle.hasPointerCapture(event.pointerId)) handle.releasePointerCapture(event.pointerId);
        persist();
      };
      const key = event => {
        if (!["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp", "Home", "End"].includes(event.key)) return;
        event.preventDefault();
        const geometry = applySize();
        size = { width: geometry.width - geometry.minimumWidth, height: geometry.height - geometry.minimumHeight };
        const step = event.shiftKey ? 48 : 24;
        if (event.key === "Home") size = { width: 0, height: 0 };
        else if (event.key === "End") size = { width: geometry.maximumWidth - geometry.minimumWidth, height: 760 };
        else if (event.key === "ArrowRight") size.width += step;
        else if (event.key === "ArrowLeft") size.width = Math.max(0, size.width - step);
        else if (event.key === "ArrowDown") size.height += step;
        else size.height = Math.max(0, size.height - step);
        const next = applySize();
        size = { width: next.width - next.minimumWidth, height: next.height - next.minimumHeight };
        persist();
      };
      const events = { pointerdown: down, pointermove: move, pointerup: end, pointercancel: end, lostpointercapture: end, keydown: key };
      for (const [name, listener] of Object.entries(events)) handle.addEventListener(name, listener);
      observer = new ResizeObserver(applySize);
      observer.observe(grid);
      cleanup = () => {
        if (drag) { persist(); panel.classList.remove("is-resizing"); }
        for (const [name, listener] of Object.entries(events)) handle.removeEventListener(name, listener);
      };
    },
    stop() { flight.stop(); cleanup(); observer?.disconnect(); },
  };
}
