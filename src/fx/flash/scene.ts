import { ease, mix, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, plain, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import { slab, type Slab } from "../slab";
import { place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { CARDS, flip } from "./beats";

// Bảng trắng của lớp tiếng Anh: thẻ từ vựng dựng trên khay nhôm dưới chân bảng. Máy đi dọc khay, tới thẻ nào thẻ đó nhấc lên, xoay từ chữ sang hình.
// Mặt bảng là z = 0, mặt khay là y = 0, đơn vị xấp xỉ một mét.

export type FlashData = {
  /** Khối chữ; màn ngang thì viết lên mặt bảng, màn dọc thì trang tự đặt. */
  words: () => HTMLElement | null;
};

const WIDE = 0.6, HIGH = 0.8, STEP = 0.71, FIRST = 0.4, LEAN = -0.115, SPOTS = CARDS.map((_, i) => FIRST + i * STEP);
const SUN: Sun = { toward: [-0.62, 0.86, 1], middle: [0, 0.4, 0], half: 1.75, deep: 4.4, wide: 0.052, color: [1.5, 1.4, 1.22], sky: [0.30, 0.33, 0.37], bounce: [0.25, 0.235, 0.21] };
/** Màu viền từng thẻ, lấy trong bảng màu của công ty. */
const INKS: readonly Vec3[] = [[0.565, 0.095, 0.024], [0.006, 0.042, 0.032], [0.445, 0.052, 0.038], [0.004, 0.017, 0.040], [0.30, 0.36, 0.235], [0.565, 0.095, 0.024]];
const CARD = 0, TRAY = 1, BODY = 2, CAP = 3, FELT = 4;

const SHARED = `
${FILMIC}
uniform sampler2D uMist;
// Hai chùm đèn thả của phòng học, ngoài nét.
vec3 lamps(vec3 r) {
  vec2 q = r.xy / max(r.z, 0.15);
  float a = exp(-dot(q - vec2(-0.75, 0.95), q - vec2(-0.75, 0.95)) * 16.0) + exp(-dot(q - vec2(0.35, 1.05), q - vec2(0.35, 1.05)) * 18.0);
  return vec3(0.22, 0.24, 0.27) + vec3(3.2, 2.9, 2.4) * a;
}
// Quầng đèn: sáng quanh chỗ máy đang nhìn, ra rìa thì dịu xuống.
uniform vec2 uPool;
float pool(vec2 p) { vec2 d = (p - uPool) * vec2(0.62, 0.95); return 0.52 + 0.60 * exp(-dot(d, d) * 1.05); }`;

const BOARD = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform sampler2D uDoodle;
uniform vec4 uDraw;
${SIGHT}
${SHARED}
${STUDIO}
void main() {
  vec3 ray = sight(vUv);
  vec3 p = uEye + ray * (-uEye.z / min(ray.z, -1e-4)), n = vec3(0.0, 0.0, 1.0);
  float smear = texture(uMist, p.xy * vec2(0.55, 1.9)).r, fine = texture(uMist, p.xy * 1.1 + 0.3).g;
  vec3 paint = vec3(0.60, 0.625, 0.635) * (0.96 + 0.08 * smear - 0.03 * fine);
  // Nét bút lông trên bảng: màu xanh, nhạt không đều.
  vec2 uv = (p.xy - uDraw.xy) / uDraw.zw + 0.5;
  if (all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)))) paint = mix(paint, vec3(0.035, 0.10, 0.30), texture(uDoodle, uv).a * (0.72 + 0.28 * fine));
  vec3 c = lit(paint, n, sunlight(p, n)) * pool(p.xy);
  vec3 r = reflect(ray, normalize(n + vec3((smear - 0.5) * 0.03, (fine - 0.5) * 0.02, 0.0)));
  c += lamps(r) * (0.035 + 0.4 * pow(1.0 - max(-ray.z, 0.0), 5.0));
  c *= 1.0 - 0.42 * exp(-max(p.y, 0.0) * 8.0);
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const THING_V = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
out vec3 vAt, vNormal, vOwn;
out vec2 vUv;
flat out int vKind;
void main() {
  vec4 at = uModel * vec4(aAt, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * aNormal;
  vOwn = aNormal;
  vUv = aUv;
  vKind = int(aKind + 0.5);
  gl_Position = uCamera * at;
}`;
const THING_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal, vOwn;
in vec2 vUv;
flat in int vKind;
out vec4 color;
uniform sampler2D uWord, uShot;
uniform vec3 uEye, uTint;
${SHARED}
${STUDIO}
float box(vec2 q, vec2 b, float r) { vec2 d = abs(q) - b + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), r = reflect(ray, n), c;
  float sun = sunlight(vAt, n), fresnel = 0.03 + 0.5 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
  if (vKind == ${CARD}) {
    vec3 stock = vec3(0.86, 0.85, 0.82) * (0.985 + 0.03 * texture(uMist, vUv * 3.0).g);
    vec2 on = (vUv - 0.5) * vec2(${WIDE}, ${HIGH});
    if (vOwn.z > 0.6) {
      float edge = abs(box(on, vec2(${WIDE}, ${HIGH}) * 0.5 - 0.034, 0.02)) - 0.0075, line = fwidth(edge);
      stock = mix(stock * toLinear(texture(uWord, vUv).rgb), uTint, smoothstep(line, -line, edge));
    } else if (abs(vOwn.z) < 0.6) stock = uTint * 1.1;
    c = lit(stock, n, sun) * pool(vAt.xy);
    if (vOwn.z < -0.6) {
      vec2 q = (vec2(1.0 - vUv.x, vUv.y) - 0.5) * vec2(${WIDE}, ${HIGH}), half2 = vec2(${WIDE}, ${HIGH}) * 0.5 - 0.024;
      float d = box(q, half2, 0.012), px = fwidth(d);
      // Ảnh giữ đúng màu gốc, chỉ tối đi khi thẻ khuất đèn.
      float light = clamp(dot(c, vec3(0.33)) / 1.3, 0.25, 1.02);
      c = mix(c, undevelop(texture(uShot, q / half2 * 0.5 + 0.5).rgb) * light + lamps(r) * fresnel * 0.35, smoothstep(px, -px, d));
    }
  } else if (vKind == ${TRAY}) {
    float brush = texture(uMist, vAt.xy * vec2(0.35, 14.0) + vAt.z * 6.0).r;
    c = lit(vec3(0.30, 0.305, 0.31) * (0.80 + 0.40 * brush), n, sun) * pool(vAt.xy) * 0.8 + lamps(r) * 0.20 * (0.7 + 0.6 * brush);
  } else if (vKind == ${FELT}) c = lit(uTint * (0.8 + 0.4 * texture(uMist, vAt.xy * 9.0).g), n, sun) * pool(vAt.xy);
  else c = lit(vKind == ${CAP} ? uTint : vec3(0.70, 0.705, 0.70), n, sun) * pool(vAt.xy) + lamps(r) * fresnel * 1.6;
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

/** Mặt chữ của một thẻ: chữ đậm đứng trên bốn dòng kẻ tập viết. */
function wordArt(word: string): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d"), w = 540, h = 720;
  canvas.width = w;
  canvas.height = h;
  if (!pen) return canvas;
  pen.fillStyle = "#fff";
  pen.fillRect(0, 0, w, h);
  let size = 200;
  pen.font = `condensed 700 ${size}px Archivo, sans-serif`;
  size = Math.min(230, (size * (w - 100)) / pen.measureText(word).width);
  const base = h * 0.5 + size * 0.34;
  pen.lineWidth = 2.5;
  for (const [y, color] of [[base - size * 0.72, "#a9c4dc"], [base - size * 0.36, "#d5e2ed"], [base, "#dd9a8c"], [base + size * 0.24, "#d5e2ed"]] as const) {
    pen.strokeStyle = color;
    pen.beginPath();
    pen.moveTo(34, y);
    pen.lineTo(w - 34, y);
    pen.stroke();
  }
  pen.fillStyle = "#14201c";
  pen.font = `condensed 700 ${size}px Archivo, sans-serif`;
  pen.textAlign = "center";
  pen.fillText(word, w / 2, base);
  return canvas;
}

/** Hình cô Sarah vẽ lên bảng hôm đó: bát mì bốc khói, mặt vui, mặt buồn. Vẽ tay bằng vài nét. */
function doodle(): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  canvas.width = 1200;
  canvas.height = 400;
  if (!pen) return canvas;
  pen.strokeStyle = "#000";
  pen.lineCap = pen.lineJoin = "round";
  pen.lineWidth = 9;
  const line = (points: readonly (readonly [number, number])[]) => {
    pen.beginPath();
    points.forEach(([x, y], i) => {
      if (!i) pen.moveTo(x, y);
      else {
        const [a, b] = points[i - 1];
        pen.quadraticCurveTo(a, b, (a + x) / 2, (b + y) / 2);
      }
    });
    pen.lineTo(...points[points.length - 1]);
    pen.stroke();
  };
  const ring = (x: number, y: number, r: number, from: number) => line(Array.from({ length: 30 }, (_, i) => { const a = from + (i / 28) * Math.PI * 2, k = r * (1 + 0.025 * Math.sin(a * 3 + x) + i * 0.0012); return [x + Math.cos(a) * k, y + Math.sin(a) * k * 0.97] as const; }));
  line([[70, 190], [120, 176], [230, 172], [330, 180], [338, 192], [300, 206], [180, 210], [84, 204], [68, 190]]);
  line([[74, 200], [88, 262], [126, 316], [200, 330], [274, 318], [318, 264], [334, 200]]);
  for (const x of [140, 205, 268]) line([[x, 146], [x + 16, 122], [x - 8, 98], [x + 12, 66], [x + 2, 44]]);
  ring(600, 200, 132, -1.9);
  line([[552, 158], [554, 172]]);
  line([[646, 156], [646, 172]]);
  line([[530, 228], [556, 268], [602, 284], [650, 266], [674, 224]]);
  ring(1010, 204, 128, -1.4);
  line([[944, 168], [964, 150], [984, 170]]);
  line([[1036, 170], [1056, 150], [1078, 168]]);
  line([[946, 276], [974, 248], [1012, 240], [1052, 250], [1076, 278]]);
  return canvas;
}

const FlashScene: Make<FlashData> = async (canvas, data) => {
  const gl = open(canvas);
  await Promise.all([document.fonts.load("condensed 700 40px Archivo"), document.fonts.ready]).catch(() => undefined);
  const board = build(gl, FULL, BOARD), thing = build(gl, THING_V, THING_F), cast = build(gl, THING_V, CAST), full = sheet(gl), lamp = studio(gl, window.innerWidth < 700 ? 1024 : 1536);
  const mist = texture(gl, clouds(), { repeat: true }), marks = texture(gl, doodle()), words = CARDS.map((word) => texture(gl, wordArt(word))), shots = CARDS.map(() => plain(gl, [205, 200, 190]));
  let dead = false, late = true;
  void Promise.all(CARDS.map((word, i) => picture(`/fx/flash/${word.toLowerCase()}.webp`).then((image) => { if (!dead) texture(gl, image, {}, shots[i]); }).catch(() => undefined))).then(() => { late = false; });

  const shell: Slab & Lathe = { data: [], index: [] }, parts: number[] = [];
  const part = (add: () => void) => { add(); parts.push(shell.index.length); };
  part(() => slab(shell, WIDE, HIGH, 0.012, 0.03, 0.004, CARD, 5));
  part(() => { slab(shell, 9, 0.024, 0.24, 0.004, 0.003, TRAY, 2); });
  part(() => { slab(shell, 9, 0.05, 0.014, 0.004, 0.003, TRAY, 2); });
  part(() => lathe(shell, [[0, -0.075, BODY], [0.0105, -0.073, BODY], [0.0115, -0.066, BODY], [0.0115, 0.02, CAP], [0.0125, 0.021, CAP], [0.0125, 0.07, CAP], [0.0105, 0.076, CAP], [0, 0.076]], 24));
  part(() => slab(shell, 0.15, 0.045, 0.06, 0.008, 0.006, FELT, 3));
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);
  const go = track([[0, 0], [0.05, 0], ...CARDS.map((_, i) => [flip(i) + 0.02, i] as const), [1, CARDS.length - 1]]);

  let width = 1, height = 1, aspect = 1.6, tall = false;
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      aspect = width / height;
      tall = aspect < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
      if (tall) data.words()?.removeAttribute("style");
    },
    draw({ p, enter, tilt }: Frame) {
      const at = go(p) / (CARDS.length - 1), high = 0.44, all = tall ? Math.max(1.0 / aspect, 1.7) : Math.max(1.6, 2.5 / aspect), wide = all * aspect;
      const from = tall ? FIRST + 0.05 : 0, to = tall ? SPOTS[5] - 0.02 : SPOTS[5] + WIDE / 2 + 0.14 - wide / 2, x = mix(from, to, at), deep = all / 2 / Math.tan(high / 2);
      const eye: Vec3 = [x + 0.12 + tilt.x * 0.1, 1.02 + (1 - enter) * 0.24 - tilt.y * 0.05, deep], view = sight(eye, [x, 0.36, 0.05], high, aspect, [0, tall ? -0.46 : -0.05]);

      const things = (program: Program, light: boolean) => {
        const show = (model: Mat4, i: number, tint?: Vec3) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          if (light && tint) gl.uniform3f(program.at("uTint"), ...tint);
          solid.draw(i ? parts[i - 1] : 0, parts[i] - (i ? parts[i - 1] : 0));
        };
        SPOTS.forEach((spot, i) => {
          if (Math.abs(spot - x) > wide / 2 + 1) return;
          const turned = ease(p, [flip(i) - 0.075, flip(i) + 0.035]), hop = Math.sin(Math.PI * turned);
          if (light) {
            bind(gl, program, "uWord", 0, words[i]);
            bind(gl, program, "uShot", 1, shots[i]);
          }
          const lean = place([spot, 0.4 + 0.006 + hop * 0.055, 0.064 + hop * 0.36], [LEAN * (1 - hop * 0.6), 0, (i % 3 - 1) * 0.012]);
          show(times(lean, place([0, 0, 0], [0, turned * Math.PI, 0])), 0, INKS[i]);
        });
        show(place([2, -0.012, 0.12]), 1);
        show(place([2, 0.004, 0.24]), 2);
        for (const [mx, tint, turn] of [[-0.62, [0.03, 0.09, 0.32], 0.08], [-0.40, [0.45, 0.035, 0.03], -0.05], [1.465, [0.02, 0.025, 0.03], 0.1], [2.89, [0.03, 0.22, 0.10], -0.08]] as const) show(place([mx, 0.0135, 0.17], [0, turn, Math.PI / 2]), 3, tint);
        show(place([-0.88, 0.024, 0.13], [0, 0.12, 0]), 4, [0.045, 0.10, 0.24]);
      };
      lamp.cast({ ...SUN, middle: [x, 0.4, 0] }, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        things(cast, false);
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        gl.uniform2f(program.at("uPool"), x + (tall ? 0 : 0.1), 0.62);
        lamp.light(program, 5);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(board);
      bind(gl, board, "uDoodle", 0, marks);
      gl.uniform4f(board.at("uDraw"), 2.6, 1.06, tall ? 0.0001 : 0.96, 0.32);
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(thing);
      things(thing, true);

      const element = data.words();
      if (element && !tall) {
        const left = -wide / 2 + (wide * 0.046), span = SPOTS[0] - WIDE / 2 - 0.1 - left, px = Math.round((span / all) * height), unit = span / px;
        if (element.offsetWidth !== px) element.style.width = `${px}px`;
        printOn(element, view.matrix, [left, 0.40 + (element.offsetHeight * unit) / 2 + 0.03, 0.002], [unit, 0, 0], [0, -unit, 0], width, height);
      }
      return late;
    },
    dispose() {
      dead = true;
      data.words()?.removeAttribute("style");
    },
  };
};

export default FlashScene;
