import { clamp01, smooth } from "./ease";
import { pacer, ready, sharpness } from "./gl";

// Bộ máy chung của mọi khu cuộn: đo khu đang ở đâu, vuốt mượt, dựng và nhả cảnh WebGL, bật tắt chữ theo mốc.
// Không dính gì tới React, trang HTML trơn cũng dùng được.
//
//   <section class="stage" style="--travel: 260">      cao = 260% màn hình + một màn hình
//     <div class="stage-pin">                          khung dính
//       <div class="stage-view" data-stage-view></div>   canvas được đặt vào đây
//       <p class="cue" data-cue="0.1 0.3">…</p>          chữ hiện trong quãng 0.1 tới 0.3 của khu; nhiều quãng thì cách nhau bằng dấu phẩy

export type Tilt = { x: number; y: number };
export type Frame = {
  /** Tiến độ trong lúc khung dính, 0 tới 1. */
  p: number;
  /** Khu đang trồi lên từ dưới: 0 là vừa ló, 1 là đã dính. */
  enter: number;
  /** Khu đang trôi khỏi phía trên: 0 là còn dính, 1 là đã đi hết. */
  leave: number;
  /** Giây, chạy đều từ lúc dựng cảnh. */
  time: number;
  dt: number;
  /** Con trỏ lệch khỏi giữa màn hình, -1 tới 1, đã vuốt mượt. Màn cảm ứng luôn là 0. */
  tilt: Tilt;
};
export type Scene = {
  /** Khung đổi cỡ, tính bằng px của trang; canvas đã được đặt đúng số điểm ảnh. */
  resize(width: number, height: number, canvas: HTMLCanvasElement): void;
  /** Vẽ một khung hình. Trả về `true` nếu cảnh tự chuyển động và cần vẽ tiếp dù người xem đứng yên. */
  draw(frame: Frame): boolean | void;
  dispose(): void;
};
export type Make<T> = (canvas: HTMLCanvasElement, data: T) => Promise<Scene>;

type Options<T> = {
  /** Nạp cảnh WebGL; bỏ trống nếu khu chỉ có chữ HTML chạy theo cuộn. */
  make?: () => Promise<Make<T>>;
  data: () => T;
  /** Số điểm ảnh tối đa mỗi khung hình. */
  pixels?: number;
  /** Mỗi khung hình gọi một lần, để trang tự đổi phần HTML theo cảnh. */
  onFrame?: (frame: Frame) => void;
};

/** Máy chịu chuyển động và đủ cao. Phải khớp với @media trong stage.css. */
export const LIVE = "(prefers-reduced-motion: no-preference) and (min-height: 541px)";

let moved = 0;
if (typeof window !== "undefined") window.addEventListener("scroll", () => { moved = performance.now(); }, { passive: true });

/** Việc nặng mà không gấp, như trả bộ nhớ của cảnh đã đi qua: để tới lúc người xem ngừng cuộn, lâu nhất là năm giây. */
function later(work: () => void) {
  const until = performance.now() + 5000;
  const look = () => {
    const now = performance.now();
    if (now - moved > 400 || now > until) work();
    else setTimeout(look, 120);
  };
  setTimeout(look, 300);
}

type Cue = { element: HTMLElement; spans: readonly { from: number; to: number; fade: number }[] };

function readCues(section: HTMLElement): Cue[] {
  return [...section.querySelectorAll<HTMLElement>("[data-cue]")].map((element) => ({
    element,
    spans: (element.dataset.cue ?? "").split(",").map((span) => {
      const [from, to, fade] = span.trim().split(" ").map(Number);
      return { from, to, fade: fade || 0.03 };
    }),
  }));
}

export function runStage<T>(section: HTMLElement, { make, data, pixels = 3.4e6, onFrame }: Options<T>): () => void {
  const live = window.matchMedia(LIVE), view = section.querySelector<HTMLElement>("[data-stage-view]"), pin = section.querySelector<HTMLElement>(".stage-pin") ?? section;
  let stop: (() => void) | undefined;

  const start = () => {
    const cues = readCues(section), touch = window.matchMedia("(hover: none)").matches;
    let scene: Scene | undefined, canvas: HTMLCanvasElement | undefined, building = false, dead = false, failed = false;
    let width = 0, height = 0, share = 1, seen = true, request = 0, last = 0, fresh = true;
    let p = -1, time = 0;
    const tilt: Tilt = { x: 0, y: 0 }, aim: Tilt = { x: 0, y: 0 };

    /** Đặt số điểm ảnh cho canvas. Mỗi lần đổi là card phải cấp lại cả khung vẽ, nên chỉ đổi khi thật sự khác. */
    const fit = (to: HTMLCanvasElement) => {
      const ratio = sharpness(width, height, pixels) * share, w = Math.max(1, Math.round(width * ratio)), h = Math.max(1, Math.round(height * ratio));
      if (to.width !== w) to.width = w;
      if (to.height !== h) to.height = h;
    };
    const spread = () => {
      if (!canvas || !scene) return;
      fit(canvas);
      scene.resize(width, height, canvas);
      fresh = true;
    };
    const pace = pacer((next) => {
      share = next;
      spread();
    });
    const measure = () => {
      if (!view) return;
      const w = view.clientWidth, h = view.clientHeight;
      if (w === width && h === height) return;
      width = w;
      height = h;
      spread();
      wake();
    };

    const drop = () => {
      const old = canvas;
      scene?.dispose();
      scene = canvas = undefined;
      delete section.dataset.ready;
      if (!old) return;
      old.remove();
      later(() => old.getContext("webgl2")?.getExtension("WEBGL_lose_context")?.loseContext());
    };
    const raise = async () => {
      if (!view || !make || scene || building || failed || dead) return;
      building = true;
      const made = document.createElement("canvas");
      made.setAttribute("aria-hidden", "true");
      made.addEventListener("webglcontextlost", (event) => {
        event.preventDefault();
        if (canvas !== made) return;
        failed = true;
        drop();
      });
      try {
        const create = await make();
        if (dead) return;
        // Đúng cỡ ngay từ đầu, khỏi cấp khung vẽ hai lần.
        width = view.clientWidth;
        height = view.clientHeight;
        fit(made);
        const next = await create(made, data()), gl = made.getContext("webgl2");
        if (gl) await ready(gl);
        if (dead) {
          next.dispose();
          return;
        }
        canvas = made;
        scene = next;
        view.append(made);
        width = view.clientWidth;
        height = view.clientHeight;
        spread();
        section.dataset.ready = "";
        wake();
      } catch (reason) {
        console.warn("Cảnh không dựng được, trang dùng bản tĩnh.", reason);
        failed = true;
        section.dataset.flat = "";
      } finally {
        building = false;
      }
    };

    const tick = (now: number) => {
      request = 0;
      if (dead || !seen) {
        last = 0;
        return;
      }
      const dt = last ? Math.min(0.1, (now - last) / 1000) : 1 / 60;
      last = now;
      time += dt;
      const box = section.getBoundingClientRect(), tall = pin.offsetHeight || window.innerHeight, room = box.height - tall;
      const goal = room > 0 ? clamp01(-box.top / room) : 0;
      if (p < 0 || Math.abs(goal - p) > 0.6) p = goal;
      p += (goal - p) * (1 - Math.exp(-dt / 0.1));
      if (Math.abs(goal - p) < 0.00015) p = goal;
      tilt.x += (aim.x - tilt.x) * (1 - Math.exp(-dt / 0.28));
      tilt.y += (aim.y - tilt.y) * (1 - Math.exp(-dt / 0.28));
      const frame: Frame = { p, enter: clamp01(1 - box.top / tall), leave: clamp01((tall - box.bottom) / tall), time, dt, tilt };
      for (const { element, spans } of cues) {
        let shown = 0, way = "1";
        for (const { from, to, fade } of spans) {
          // Quãng chạm đầu hay cuối khu thì phía đó không mờ đi.
          const on = Math.min(from <= 0 ? 1 : smooth(clamp01((p - from) / fade)), to >= 1 ? 1 : smooth(clamp01((to - p) / fade)));
          if (on <= shown) continue;
          shown = on;
          way = p < (from + to) / 2 ? "1" : "-1";
        }
        element.style.setProperty("--on", shown.toFixed(4));
        element.style.setProperty("--way", way);
        element.toggleAttribute("data-off", shown < 0.01);
      }
      onFrame?.(frame);
      const moving = scene?.draw(frame);
      if (scene) pace(dt);
      const settled = p === goal && Math.abs(aim.x - tilt.x) + Math.abs(aim.y - tilt.y) < 0.002;
      if (moving || !settled || fresh) wake();
      else last = 0;
      fresh = false;
    };
    const wake = () => {
      if (!request && !dead) request = requestAnimationFrame(tick);
    };

    const point = (event: PointerEvent) => {
      aim.x = (event.clientX / window.innerWidth) * 2 - 1;
      aim.y = (event.clientY / window.innerHeight) * 2 - 1;
      wake();
    };
    // Bấm Tab tới một nút đang ẩn thì cuộn tới đúng quãng có nút đó.
    const focus = (event: FocusEvent) => {
      const cue = cues.find(({ element }) => element.contains(event.target as Node));
      if (!cue || !(event.target as Element).matches(":focus-visible") || cue.spans.some(({ from, to }) => p >= from && p <= to)) return;
      const box = section.getBoundingClientRect(), room = box.height - pin.offsetHeight;
      window.scrollTo({ top: window.scrollY + box.top + room * clamp01((Math.max(0, cue.spans[0].from) + Math.min(1, cue.spans[0].to)) / 2), behavior: "smooth" });
    };

    const near = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) void raise(); }, { rootMargin: "130% 0px" });
    const far = new IntersectionObserver(([entry]) => { if (!entry.isIntersecting && scene) drop(); }, { rootMargin: "320% 0px" });
    const inside = new IntersectionObserver(([entry]) => {
      seen = entry.isIntersecting;
      if (seen) wake();
    }, { rootMargin: "4% 0px" });
    const size = new ResizeObserver(measure);
    if (view) {
      near.observe(section);
      far.observe(section);
      size.observe(view);
    }
    inside.observe(section);
    window.addEventListener("scroll", wake, { passive: true });
    if (!touch) window.addEventListener("pointermove", point, { passive: true });
    section.addEventListener("focusin", focus);
    section.dataset.live = "";
    wake();

    return () => {
      dead = true;
      cancelAnimationFrame(request);
      for (const watcher of [near, far, inside, size]) watcher.disconnect();
      window.removeEventListener("scroll", wake);
      window.removeEventListener("pointermove", point);
      section.removeEventListener("focusin", focus);
      drop();
      delete section.dataset.live;
      for (const { element } of cues) {
        element.style.removeProperty("--on");
        element.removeAttribute("data-off");
      }
    };
  };

  const change = () => {
    stop?.();
    stop = live.matches ? start() : undefined;
  };
  change();
  live.addEventListener("change", change);
  return () => {
    live.removeEventListener("change", change);
    stop?.();
  };
}
