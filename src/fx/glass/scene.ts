import { clamp01, ease, mix, seg } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, plain, sheet, texture } from "../gl";
import type { Frame, Make } from "../stage";
import { FIRST, viewSpan } from "./beats";

// Kính quán mờ hơi nước. Phía sau tấm kính là ảnh thật; tay lau tới đâu ảnh hiện tới đó, rồi hơi nước phủ lại và phía sau đã là góc khác.
// Người xem rê chuột lên kính cũng lau được. Giọt nước chạy xuống và soi ngược khung cảnh phía sau.
// Vệt lau được vẽ lại từ đầu ở mỗi khung hình trên một canvas nhỏ theo mốc cuộn, nên cuộn ngược hay nhảy cóc đều đúng.

export type GlassData = {
  /** Các góc phía sau kính, kèm điểm phải giữ trong khung khi cắt (0..1, gốc trên trái). */
  views: readonly { photo: string; hold: readonly [number, number] }[];
  /** Chữ viết sẵn trên kính lúc mở, mỗi phần tử một dòng trên điện thoại; màn rộng thì viết liền một dòng. */
  words: readonly string[];
  font: string;
};


const GLASS = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uPhoto, uMask;
uniform vec2 uSize, uCover, uHold, uLean;
uniform float uFog, uTime, uZoom, uTall, uRead;
out vec4 color;
${FILMIC}
float hash(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
vec2 hash2(vec2 p) { float n = hash(p); return vec2(n, hash(p + n * 17.31 + 3.1)); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
vec3 scene(vec2 at, float lod) {
  vec2 uv = uHold * (1.0 - uCover) + at * uCover;
  uv = (uv - 0.5) / uZoom + 0.5 + uLean;
  return undevelop(textureLod(uPhoto, uv, lod).rgb);
}
vec3 soft(vec2 at, float r, float lod) {
  vec3 sum = vec3(0.0);
  float turn = hash(gl_FragCoord.xy) * 6.2831853;
  for (int i = 0; i < 9; i++) {
    float a = float(i) * 2.399963 + turn, d = sqrt((float(i) + 0.5) / 9.0) * r;
    sum += scene(at + vec2(cos(a) * uSize.y / uSize.x, sin(a)) * d, lod);
  }
  return sum / 9.0;
}

// Hạt nước nhỏ đọng yên trên kính. Trả về: độ nghiêng mặt nước (xy), độ phủ (z).
vec3 beads(vec2 p, float cells, float seed, float share) {
  vec2 q = p * cells, id = floor(q), f = fract(q);
  vec2 r = hash2(id + seed);
  float life = fract(r.y * 7.3 + uTime * 0.012 * (0.5 + r.x)), size = (0.07 + 0.2 * r.x * r.x) * smoothstep(0.0, 0.3, life) * smoothstep(1.0, 0.92, life);
  vec2 d = f - (0.28 + 0.44 * r);
  d.y *= 0.88;
  float on = step(hash(id * 1.7 + seed), share) * smoothstep(size, size * 0.72, length(d));
  return vec3(d / max(size, 0.001) * on, on);
}
// Giọt chạy: mỗi cột một giọt, chạy rồi khựng, để lại vệt trong và vài hạt nhỏ phía trên. w: vệt đã lau sạch.
vec4 runs(vec2 p, float columns, float seed) {
  float x = p.x * columns, id = floor(x), h = hash(vec2(id, seed)), h2 = hash(vec2(seed, id * 3.7));
  if (h > 0.62) return vec4(0.0);
  float t = fract(uTime * (0.028 + 0.03 * h2) + h * 9.0), slip = t + 0.055 * sin(t * 31.0 + h * 20.0) + 0.03 * sin(t * 57.0), head = 1.12 - 1.3 * slip;
  float path = 0.5 + (h2 - 0.5) * 0.5 + 0.10 * sin(p.y * 13.0 + h * 40.0) * sin(p.y * 5.0 + h2 * 9.0);
  float size = 0.10 + 0.07 * h2, dx = (fract(x) - path) / size, dy = (p.y - head) * columns / size;
  vec2 d = vec2(dx, dy > 0.0 ? dy * 0.5 : dy);
  float drop = smoothstep(1.0, 0.8, length(d));
  float above = p.y - head, trail = smoothstep(0.0, 0.02, above) * smoothstep(0.42 + 0.3 * h, 0.05, above) * smoothstep(0.62, 0.36, abs(dx));
  float every = 26.0 + 14.0 * h, k = fract(p.y * every) - 0.5, small = (0.32 + 0.3 * hash(vec2(floor(p.y * every), id))) * step(0.02, above) * smoothstep(0.7, 0.1, above);
  vec2 b = vec2(dx, k * columns / size / every);
  float bead = smoothstep(small, small * 0.7, length(b)) * step(0.01, small);
  return vec4(d * drop + b / max(small, 0.01) * bead * (1.0 - drop), max(drop, bead), trail);
}

void main() {
  float aspect = uSize.x / uSize.y;
  vec2 p = vec2(vUv.x * aspect, vUv.y);
  float ragged = (noise(p * 26.0) - 0.5) * 0.16 + (noise(p * 90.0) - 0.5) * 0.10, raw = texture(uMask, vUv).r;
  float wiped = smoothstep(0.40, 0.58, raw + ragged * smoothstep(0.02, 0.4, raw) * smoothstep(0.98, 0.6, raw));
  float thick = uFog * (1.0 - wiped);
  // Càng nhiều hơi nước càng nhiều hạt; chỗ vừa lau chỉ còn vài hạt sót.
  vec4 run = runs(p, 7.0, 1.0);
  vec4 run2 = runs(p + 0.37, 12.0, 5.0);
  run = run.z > run2.z ? vec4(run.xyz, max(run.w, run2.w)) : vec4(run2.xyz, max(run.w, run2.w));
  thick *= 1.0 - run.w * 0.86;
  vec3 b1 = beads(p, 26.0, 2.0, 0.42 * uFog + 0.04), b2 = beads(p + 0.13, 58.0, 8.0, 0.5 * uFog + 0.03);
  vec3 water = b1.z > b2.z ? b1 : b2;
  water *= mix(0.25, 1.0, thick);
  if (run.z > water.z) water = run.xyz;

  vec3 clear = scene(vUv, 0.0);
  vec3 blur = thick > 0.003 ? soft(vUv, 0.075, 4.2) : clear;
  // Sương trên kính: ảnh nhoè, sáng hơn chút, có hạt li ti.
  float dust = noise(gl_FragCoord.xy * 0.45) * 0.5 + hash(floor(gl_FragCoord.xy * 0.6)) * 0.5;
  vec3 mist = blur * (0.52 + 0.14 * dust) + vec3(0.150, 0.172, 0.164) * (0.86 + 0.34 * dust);
  vec3 c = mix(clear, mist, clamp(thick, 0.0, 1.0));
  // Mép chỗ lau: nước dồn thành gờ, bắt sáng.
  vec2 slope = vec2(dFdx(raw), dFdy(raw)) * uSize.y * 0.02;
  float lip = smoothstep(0.30, 0.45, raw) * smoothstep(0.66, 0.5, raw) * uFog;
  c = mix(c, scene(vUv + slope * 0.05, 1.5) * 1.25, lip * 0.35);
  // Giọt nước là thấu kính nhỏ: soi ngược cảnh phía sau, mép tối, có một đốm sáng.
  if (water.z > 0.0) {
    vec2 n = water.xy;
    vec3 lens = scene(clamp(vUv - n * vec2(0.30 / aspect, 0.30), 0.0, 1.0), 2.4) * 1.25;
    float rim = dot(n, n);
    lens *= 1.0 - 0.62 * smoothstep(0.35, 1.0, rim);
    lens += vec3(0.85) * smoothstep(0.24, 0.05, length(n - vec2(-0.32, 0.42))) * 0.55;
    c = mix(c, lens, water.z * 0.94);
  }
  // Hai đầu khung dịu xuống cho chữ dễ đọc.
  float low = uTall > 0.5 ? mix(0.46, 0.60, uRead) : 0.5;
  c *= 1.0 - mix(0.72, 0.86, uRead) * smoothstep(low, uRead * (uTall > 0.5 ? 0.26 : 0.10), vUv.y) - 0.28 * smoothstep(0.8, 1.0, vUv.y);
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.01, 1.0);
}`;

type Point = readonly [number, number];
/** Đường tay lau của từng góc, toạ độ theo khung (0..1, gốc trên trái). Mỗi góc một động tác khác nhau. */
const WIPES: readonly ((s: number) => Point)[] = [
  (s) => [0.5 + (0.62 - 0.1 * s) * Math.cos(Math.PI * (1 + s * 3.2)), 0.02 + s * 0.98 + 0.07 * Math.sin(s * 21)],
  (s) => [0.02 + s * 0.96, 0.46 + 0.52 * Math.sin(s * Math.PI * 5.2 + 0.6)],
  (s) => [0.52 + (0.06 + s * 0.56) * Math.cos(-1.2 + s * 14.5), 0.44 + (0.05 + s * 0.52) * Math.sin(-1.2 + s * 14.5)],
  (s) => [0.98 - 0.96 * (0.5 - 0.5 * Math.cos(s * Math.PI * 4.6)), 0.98 - s * 0.98 + 0.04 * Math.sin(s * 17)],
];

const GlassScene: Make<GlassData> = async (canvas, data) => {
  const gl = open(canvas, { antialias: false }), glass = build(gl, FULL, GLASS), full = sheet(gl);
  const board = document.createElement("canvas"), pen = board.getContext("2d");
  if (!pen) throw new Error("canvas 2d");
  await Promise.all([picture(data.views[0].photo), document.fonts.load(`condensed 700 100px ${data.font}`)]);
  const photos = data.views.map(() => plain(gl, [70, 78, 70])), shapes = data.views.map(() => 4 / 3);
  let width = 1, height = 1, dead = false, mask: WebGLTexture | undefined;
  const fetch = async (i: number) => {
    const image = await picture(data.views[i].photo);
    if (dead || gl.isContextLost()) return;
    photos[i] = texture(gl, image);
    shapes[i] = image.naturalWidth / image.naturalHeight;
  };
  await fetch(0);
  void (async () => {
    for (let i = 1; i < data.views.length; i += 1) await fetch(i).catch(() => undefined);
  })();

  // Vệt chuột: những chỗ người xem vừa rê qua, vài giây sau hơi nước phủ lại.
  const trail: { x: number; y: number; born: number; speed: number }[] = [];
  let now = 0;
  const rub = (event: PointerEvent) => {
    const box = canvas.getBoundingClientRect(), x = (event.clientX - box.left) / box.width, y = (event.clientY - box.top) / box.height;
    if (event.pointerType !== "mouse" || y < -0.1 || y > 1.1 || !box.height) return;
    const last = trail.at(-1), speed = last ? Math.hypot((x - last.x) * width, (y - last.y) * height) : 0;
    if (last && speed < 5) return;
    trail.push({ x, y, born: now, speed });
    if (trail.length > 260) trail.shift();
  };
  window.addEventListener("pointermove", rub, { passive: true });

  /** Bàn tay lau: một vệt rộng đầu tròn, trong vệt còn sót vài sọc nước mảnh đứt quãng chỗ tay không áp sát. */
  const wipe = (path: (s: number) => Point, done: number, w: number, h: number) => {
    if (done <= 0) return;
    const size = Math.max(w * 0.13, h * 0.2), steps = Math.ceil(done * 170), points: { x: number; y: number; nx: number; ny: number }[] = [];
    const at = (i: number) => path((Math.min(steps, Math.max(0, i)) / steps) * done);
    for (let i = 0; i <= steps; i += 1) {
      const [x, y] = at(i), a = at(i - 1), b = at(i + 1), dx = (b[0] - a[0]) * w, dy = (b[1] - a[1]) * h, long = Math.hypot(dx, dy) || 1;
      points.push({ x: x * w, y: y * h, nx: -dy / long, ny: dx / long });
    }
    const line = (side: number) => {
      pen.beginPath();
      points.forEach(({ x, y, nx, ny }, i) => (i === 0 ? pen.moveTo(x + nx * side, y + ny * side) : pen.lineTo(x + nx * side, y + ny * side)));
      pen.stroke();
    };
    pen.lineCap = pen.lineJoin = "round";
    pen.strokeStyle = "#fff";
    pen.lineWidth = size;
    line(0);
    for (let k = 0; k < 6; k += 1) {
      const seed = Math.abs(Math.sin(k * 37.7 + 1.3));
      pen.strokeStyle = `rgba(0,0,0,${0.34 + 0.2 * seed})`;
      pen.lineWidth = size * (0.012 + 0.03 * seed * seed);
      pen.setLineDash([size * (0.5 + seed), size * (0.3 + 1.4 * (1 - seed)), size * 0.25, size * (0.5 + seed * 1.2)]);
      pen.lineDashOffset = size * seed * 5;
      line(size * (k / 5 - 0.5) * 0.86 + size * 0.05 * Math.sin(k * 9.1));
    }
    pen.setLineDash([]);
  };

  const letters = (strength: number, w: number, h: number, time: number) => {
    if (strength <= 0) return;
    const rows = w / h < 0.8 ? data.words : [data.words.join(" ")], tall = w / h < 0.8;
    pen.fillStyle = `rgba(255,255,255,${strength})`;
    pen.strokeStyle = pen.fillStyle;
    pen.textAlign = "left";
    pen.textBaseline = "alphabetic";
    pen.lineJoin = pen.lineCap = "round";
    pen.font = `condensed 700 100px ${data.font}`;
    const widest = Math.max(...rows.map((row) => pen.measureText(row).width)), size = Math.min((w * (tall ? 0.88 : 0.9) * 100) / widest, (h * (tall ? 0.5 : 0.62)) / rows.length);
    pen.font = `condensed 700 ${size}px ${data.font}`;
    rows.forEach((row, i) => {
      const x = w * (tall ? 0.055 : 0.046), y = h * (tall ? 0.2 : 0.52) + size * (tall ? 0.52 + i * 0.92 : 0.12), long = pen.measureText(row).width;
      pen.lineWidth = size * 0.022;
      pen.fillText(row, x, y);
      pen.strokeText(row, x, y);
      // Nước gom ở chân chữ rồi chảy xuống từng vệt mảnh.
      for (let k = 0; k < 7; k += 1) {
        const at = (Math.sin(k * 91.7 + i * 7) * 0.5 + 0.5) * long, run = clamp01(time * (0.05 + 0.03 * Math.sin(k * 5.3)) - 0.05 * (k % 3)) * size * (0.28 + 0.3 * Math.abs(Math.sin(k * 12.9)));
        pen.lineWidth = size * (0.012 + 0.008 * Math.abs(Math.sin(k * 3.1)));
        pen.beginPath();
        pen.moveTo(x + at, y - size * 0.03);
        pen.lineTo(x + at + Math.sin(k * 4.4) * run * 0.02, y - size * 0.03 + run);
        pen.stroke();
      }
    });
  };

  const cover = (aspect: number, own: number) => (aspect > own ? [1, own / aspect] : [aspect / own, 1]) as [number, number];

  return {
    resize(w, h) {
      width = w;
      height = h;
      const share = 720 / Math.max(w, h);
      board.width = Math.round(w * share);
      board.height = Math.round(h * share);
      if (mask) gl.deleteTexture(mask);
      mask = undefined;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt }: Frame) {
      now = time;
      const count = data.views.length, size = (1 - FIRST) / count, i = Math.min(count - 1, Math.max(0, Math.floor((p - FIRST) / size))), from = FIRST + i * size;
      const t = p < FIRST ? 0 : (p - from) / size, last = i === count - 1, wiped = ease(t, [0.02, 0.52]), back = last ? 0 : ease(t, [0.82, 1]);
      const w = board.width, h = board.height;
      pen.globalCompositeOperation = "source-over";
      pen.fillStyle = "#000";
      pen.fillRect(0, 0, w, h);
      if (i === 0) letters(1 - back, w, h, time);
      wipe(WIPES[i % WIPES.length], wiped * 1.0, w, h);
      // Lau gần xong thì phần sót cũng tan nốt; hơi nước phủ lại thì vệt lau mờ dần.
      const rest = ease(t, [0.42, 0.66]);
      if (rest > 0) {
        pen.fillStyle = `rgba(255,255,255,${rest})`;
        pen.fillRect(0, 0, w, h);
      }
      if (back > 0) {
        pen.fillStyle = `rgba(0,0,0,${back})`;
        pen.fillRect(0, 0, w, h);
      }
      pen.lineCap = "round";
      for (let k = 1; k < trail.length; k += 1) {
        const a = trail[k - 1], b = trail[k], left = 1 - clamp01((time - b.born) / 5);
        if (left <= 0 || b.speed > 260) continue;
        pen.strokeStyle = `rgba(255,255,255,${Math.min(1, left * 1.6)})`;
        pen.lineWidth = Math.min(w, h) * 0.085 * (0.6 + 0.4 * left);
        pen.beginPath();
        pen.moveTo(a.x * w, a.y * h);
        pen.lineTo(b.x * w, b.y * h);
        pen.stroke();
      }
      while (trail.length && time - trail[0].born > 5) trail.shift();
      mask = texture(gl, board, { mips: false }, mask);

      const aspect = width / height, view = data.views[i];
      glass.use();
      bind(gl, glass, "uPhoto", 0, photos[i]);
      bind(gl, glass, "uMask", 1, mask);
      gl.uniform2f(glass.at("uSize"), canvas.width, canvas.height);
      gl.uniform2f(glass.at("uCover"), ...cover(aspect, shapes[i]));
      gl.uniform2f(glass.at("uHold"), view.hold[0], 1 - view.hold[1]);
      gl.uniform2f(glass.at("uLean"), tilt.x * 0.006, -tilt.y * 0.005);
      gl.uniform1f(glass.at("uFog"), 1);
      gl.uniform1f(glass.at("uTime"), time);
      gl.uniform1f(glass.at("uZoom"), mix(1.03, 1.12, seg(p, viewSpan(i, count))));
      gl.uniform1f(glass.at("uTall"), Number(aspect < 0.8));
      gl.uniform1f(glass.at("uRead"), 1 - ease(p, [0.09, 0.15]));
      full.draw();
      return true;
    },
    dispose() {
      dead = true;
      window.removeEventListener("pointermove", rub);
    },
  };
};

export default GlassScene;
