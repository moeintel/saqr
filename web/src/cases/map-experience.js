const FLIGHT_MS = 4020; // The approved 220ms delay and complete 3.8s wing cycle.
const MIN_HEIGHT = 340;
const WORK_MIN_WIDTH = 280;
const MAP_WIDTH = 1000;
const MAP_HEIGHT = 788;
const MAX_ZOOM = 3;
const FIT_ZOOM = 1.5;
const clamp = (value, minimum, maximum) => Math.max(minimum, Math.min(maximum, value));

// One camera survives filters and is shared by the compact and expanded map.
export function createMapViewport() {
  let zoom = 1, cx = MAP_WIDTH / 2, cy = MAP_HEIGHT / 2;
  let dispose = () => {};
  return {
    connect(root) {
      dispose();
      const maps = [...root.querySelectorAll(".regional-map")];
      const controls = [...root.querySelectorAll(".map-viewport-controls")];
      const listeners = [];
      let dragging = null, dragged = false;
      const on = (target, name, listener, options) => {
        target.addEventListener(name, listener, options);
        listeners.push(() => target.removeEventListener(name, listener, options));
      };
      const apply = () => {
        // Grow the reading space first; only higher magnification crops the camera.
        const space = Math.min(zoom, FIT_ZOOM);
        const cameraZoom = zoom / space;
        root.style.setProperty("--map-space-scale", String(space));
        const width = MAP_WIDTH / cameraZoom, height = MAP_HEIGHT / cameraZoom;
        cx = clamp(cx, width / 2, MAP_WIDTH - width / 2);
        cy = clamp(cy, height / 2, MAP_HEIGHT - height / 2);
        for (const map of maps) {
          map.setAttribute("viewBox", `${cx - width / 2} ${cy - height / 2} ${width} ${height}`);
          map.dataset.zoomed = String(zoom > FIT_ZOOM);
        }
        for (const control of controls) {
          control.querySelector("output").textContent = `${Math.round(zoom * 100)}%`;
          control.querySelector('[data-map-zoom="out"]').disabled = zoom === 1;
          control.querySelector('[data-map-zoom="in"]').disabled = zoom === MAX_ZOOM;
        }
      };
      const fit = () => { zoom = 1; cx = MAP_WIDTH / 2; cy = MAP_HEIGHT / 2; apply(); };
      const change = (next, anchor) => {
        const previous = Math.max(1, zoom / FIT_ZOOM);
        zoom = clamp(Math.round(next * 100) / 100, 1, MAX_ZOOM);
        if (anchor) {
          const cameraZoom = Math.max(1, zoom / FIT_ZOOM);
          cx = anchor.x - (anchor.x - cx) * previous / cameraZoom;
          cy = anchor.y - (anchor.y - cy) * previous / cameraZoom;
        }
        apply();
      };
      for (const control of controls) on(control, "click", event => {
        const button = event.target.closest("[data-map-zoom]");
        if (!button) return;
        if (button.dataset.mapZoom === "fit") fit();
        else change(zoom + (button.dataset.mapZoom === "in" ? .25 : -.25));
      });
      for (const map of maps) {
        on(map, "keydown", event => {
          // Emirate and specialist controls keep their own keyboard actions.
          if (event.target !== map || !["+", "=", "-", "_", "Home", "ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) return;
          event.preventDefault();
          const step = 70 / zoom;
          if (["+", "="].includes(event.key)) change(zoom + .25);
          else if (["-", "_"].includes(event.key)) change(zoom - .25);
          else if (event.key === "Home") fit();
          else {
            if (event.key === "ArrowLeft") cx -= step;
            if (event.key === "ArrowRight") cx += step;
            if (event.key === "ArrowUp") cy -= step;
            if (event.key === "ArrowDown") cy += step;
            apply();
          }
        });
        on(map, "wheel", event => {
          if ((!event.ctrlKey && !event.metaKey) || event.deltaY === 0) return;
          const matrix = map.getScreenCTM();
          if (!matrix) return;
          event.preventDefault();
          const point = map.createSVGPoint();
          point.x = event.clientX; point.y = event.clientY;
          change(zoom + (event.deltaY < 0 ? .1 : -.1), point.matrixTransform(matrix.inverse()));
        }, { passive: false });
        on(map, "pointerdown", event => {
          dragged = false;
          if (zoom <= FIT_ZOOM || event.button !== 0 || event.isPrimary === false || event.target.closest("button")) return;
          dragging = { id: event.pointerId, x: event.clientX, y: event.clientY, cx, cy, scale: map.getScreenCTM()?.a || 1, map };
        });
        on(map, "pointermove", event => {
          if (dragging?.map !== map || dragging.id !== event.pointerId) return;
          const dx = event.clientX - dragging.x, dy = event.clientY - dragging.y;
          if (Math.hypot(dx, dy) < 4 && !dragged) return;
          dragged = true;
          if (!map.hasPointerCapture(event.pointerId)) map.setPointerCapture(event.pointerId);
          map.classList.add("is-panning");
          event.preventDefault();
          cx = dragging.cx - dx / dragging.scale;
          cy = dragging.cy - dy / dragging.scale;
          apply();
        });
        const end = event => {
          if (dragging?.map !== map || dragging.id !== event.pointerId) return;
          dragging = null;
          map.classList.remove("is-panning");
          if (event.type === "pointercancel") dragged = false;
          if (map.hasPointerCapture(event.pointerId)) map.releasePointerCapture(event.pointerId);
        };
        for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) on(map, type, end);
        on(map, "click", event => {
          if (!dragged) return;
          event.preventDefault(); event.stopImmediatePropagation(); dragged = false;
        }, true);
        on(map, "focusin", event => {
          if (dragging || zoom <= FIT_ZOOM || event.target === map) return;
          const target = event.target.closest("[data-desk-region],foreignObject");
          if (!target) return;
          const bounds = target.getBBox();
          cx = bounds.x + bounds.width / 2; cy = bounds.y + bounds.height / 2;
          apply();
        });
      }
      apply();
      dispose = () => {
        for (const remove of listeners) remove();
        if (dragging) {
          dragging.map.classList.remove("is-panning");
          if (dragging.map.hasPointerCapture(dragging.id)) dragging.map.releasePointerCapture(dragging.id);
        }
        dragging = null;
      };
    },
    stop() { dispose(); },
  };
}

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
  const minimumHeight = .8 * Math.max(MIN_HEIGHT, Math.min(520, (minimumWidth - 26) * 788 / 1000 + 4));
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
  const viewport = createMapViewport();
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
      viewport.connect(root);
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
    stop() { flight.stop(); viewport.stop(); cleanup(); observer?.disconnect(); },
  };
}
