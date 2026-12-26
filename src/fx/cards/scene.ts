import { clamp01, ease, mix, smooth } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, plain, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { LEAF, leafMesh } from "../leaf";
import { printOn } from "../print";
import { reel } from "../reel";
import { sight, SIGHT, type Sight } from "../sight";
import { slab, type Slab } from "../slab";
import { blend, place, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { GO, OPEN, SHUT, UNROLL } from "./beats";

// Hai tấm thiệp thật quán đã gửi thầy Vu Lee và cô Sarah, đứng trên bàn gỗ ngoài sân quán buổi tối. Bìa mở ra: trang trái là lời cảm ơn, trang phải là phim.
// Cuối cùng máy tới một khung phim, hai vế câu đối giấy đỏ thả xuống hai bên. Đơn vị: chiều cao tấm thiệp là 1.

export type CardsData = {
  /** Phần chữ của ba phần (hai tấm thiệp, lời kết) và ba thẻ <video>, theo thứ tự. */
  words: () => readonly (HTMLElement | null)[];
  films: () => readonly (HTMLVideoElement | null)[];
  covers: readonly string[];
  posters: readonly string[];
  couplet: readonly string[];
  /** Màn dọc: khối chữ của phần thứ i (0 là mở đầu) bắt đầu ở đâu, tính theo phần bề cao khung hình. */
  top: (i: number) => number;
};

const WIDE = 0.691, BACK = 0.17, SHUTTED = 0.42, OPENED = Math.PI - 0.37;
const CARDS = [{ at: [0, 0, -0.34] as Vec3, turn: 0.02 }, { at: [0.98, 0, 0.16] as Vec3, turn: -0.05 }] as const;
const STAND: Vec3 = [3.55, 0, -0.1], TOP = 1.5, LONG = 1.22, SPREAD = 0.62, RIBBON = 0.25, SHEET = 0.0042, CORE = 0.02;
const SUN: Sun = { toward: [0.42, 0.95, 0.78], middle: [0, 0.5, 0], half: 1.55, deep: 5, wide: 0.075, color: [2.35, 2.0, 1.55], sky: [0.34, 0.29, 0.25], bounce: [0.27, 0.17, 0.09] };
const COVER = 0, INSIDE = 1, RED = 2;

const SHARED = `
${FILMIC}
uniform sampler2D uYard, uWood;
uniform vec4 uShade;
uniform vec2 uSize;
// Sân quán ngoài nét ở phía xa, coi như một tấm hình lớn dựng cách bàn bảy đơn vị.
vec3 yard(vec3 at, vec3 ray, float blur) {
  vec2 q = at.xy + ray.xy * ((-7.0 - at.z) / min(ray.z, -0.05));
  vec2 uv = vec2(q.x - 1.3, q.y - 0.55) / vec2(13.0, 8.1) + 0.5;
  uv.x = 1.0 - abs(1.0 - mod(uv.x, 2.0));
  return undevelop(textureLod(uYard, clamp(uv, 0.002, 0.998), blur).rgb) * vec3(0.44, 0.40, 0.37);
}
vec3 finish(vec3 c) {
  // Chỗ đặt chữ được dìm tối: bên trái ở màn ngang, phía dưới ở màn dọc.
  vec2 at = gl_FragCoord.xy / uSize;
  float dim = uShade.z > 0.5 ? smoothstep(uShade.x + uShade.y, uShade.x, at.y) : smoothstep(uShade.x + uShade.y, uShade.x, at.x);
  c = mix(c, vec3(0.012, 0.013, 0.011), dim * uShade.w);
  return develop(c) + grain(gl_FragCoord.xy) * 0.007;
}`;

const ROOM = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${SHARED}
${STUDIO}
void main() {
  vec3 ray = sight(vUv), c = yard(uEye, ray, 0.0);
  float far = -uEye.y / min(ray.y, -1e-4);
  vec3 p = uEye + ray * far;
  if (ray.y < 0.0 && p.z > -3.0) {
    // Mặt bàn gỗ sồi: thớ chạy ngang, càng xa điểm nét càng nhoè; hắt lại đèn ngoài sân.
    float away = max(0.0, abs(p.z + 0.1) - 0.5);
    vec3 grainy = toLinear(texture(uWood, vec2(p.z, p.x) * 0.42 + 0.13, away * 1.6).rgb), n = vec3(0.0, 1.0, 0.0), r = reflect(ray, n);
    float edge = 1.0 - 0.75 * smoothstep(0.012, 0.0, abs(fract(p.z * 0.62 + 0.36) - 0.5) / 0.62) * smoothstep(1.4, 0.2, away);
    vec3 wood = grainy * vec3(0.50, 0.40, 0.31) * edge;
    float fresnel = 0.035 + 0.75 * pow(1.0 - max(-ray.y, 0.0), 5.0);
    vec3 top = lit(wood, n, sunlight(p, n)) + yard(p, normalize(r + vec3(0.0, 0.10, 0.0)), 3.0) * fresnel;
    c = mix(top, c, smoothstep(-1.1, -2.6, p.z));
  }
  color = vec4(finish(c), 1.0);
}`;

const LEAF_V = `#version 300 es
precision highp float;
${LEAF}
uniform mat4 uCamera;
uniform vec4 uStand, uRoll;
uniform vec3 uLeaf, uBend;
uniform float uFlip;
out vec3 vAt, vNormal;
out vec2 vOn;
flat out int vFace;
void main() {
  vec3 p, n;
  if (uRoll.w > 0.5) {
    // Dải giấy treo: phần đã thả thì buông thẳng, phần còn lại cuộn tròn ở đầu dưới, mặt chữ quay vào trong.
    float s = (1.0 - aOn.y) * uLeaf.y, extra = max(0.0, s - uRoll.y), r0 = uRoll.z, e = ${SHEET.toFixed(4)};
    float r = sqrt(max(r0 * r0 - e * extra / 3.14159, 1e-5)), turn = (r0 - r) * 6.28318 / e;
    vec3 up = vec3(0.0, sin(turn), cos(turn));
    p = vec3((aOn.x - 0.5) * uLeaf.x, uRoll.x - min(s, uRoll.y) - r * sin(turn), r0 - r * cos(turn)) + up * aSide * uLeaf.z * 0.5;
    n = abs(aRim.x) + abs(aRim.y) > 0.5 ? vec3(aRim.x, -aRim.y, 0.0) : up * aSide;
  } else {
    vec3 local = leaf(aOn, aSide, aRim, uLeaf.xy, uLeaf.z, uBend, n);
    p = local.xzy;
    n = n.xzy;
  }
  float c = cos(uStand.w), s = sin(uStand.w);
  p.xz = mat2(c, s, -s, c) * p.xz;
  n.xz = mat2(c, s, -s, c) * n.xz;
  vAt = p + uStand.xyz;
  vNormal = n;
  vOn = aOn;
  vFace = int(aFace + 0.5);
  vec3 seen = uFlip > 0.5 ? vec3(vAt.x, -vAt.y, vAt.z) : vAt;
  gl_Position = uCamera * vec4(seen, 1.0);
}`;

const LEAF_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vOn;
flat in int vFace;
out vec4 color;
uniform sampler2D uArt, uFilm, uMist;
uniform vec3 uEye, uCloth, uLeaf;
uniform int uWhat;
uniform float uFlip, uCrease, uGlow;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  float mist = texture(uMist, vOn * vec2(2.3, 3.1)).r - 0.5, fibre = texture(uMist, vOn * vec2(9.0, 13.0)).g - 0.5, sun = sunlight(vAt, n);
  if (uWhat == ${RED}) {
    vec3 paper = vFace == 0 ? toLinear(texture(uArt, vOn).rgb) : vec3(0.205, 0.012, 0.010);
    float gold = vFace == 0 ? smoothstep(0.08, 0.34, paper.g) : 0.0;
    c = lit(paper * (1.0 + 0.16 * mist + 0.1 * fibre), n, sun);
    c += gold * vec3(1.0, 0.72, 0.30) * pow(0.5 + 0.5 * sin(vAt.y * 5.0 + vAt.x * 9.0 + uEye.x * 3.0), 5.0) * 0.55;
  } else if (uWhat == ${COVER} && vFace == 0) {
    // Bìa: giấy mỹ thuật nhám, nét in ép nhũ nên sáng lên từng đoạn khi bìa xoay.
    vec3 ink = toLinear(texture(uArt, vOn).rgb);
    float foil = smoothstep(0.05, 0.30, max(ink.r, ink.g) - uCloth.r * 0.6), sweep = pow(0.5 + 0.5 * sin(n.x * 9.0 + vOn.x * 2.4 - vOn.y * 3.4 + 0.7), 3.0);
    c = lit(ink * (1.0 + (0.22 * mist + 0.35 * fibre) * (1.0 - foil)), n, sun) * 1.25;
    c += ink * foil * sweep * 1.3 + yard(vAt, normalize(reflect(ray, n) * vec3(1.0, 1.0, -1.0)), 4.5) * (1.0 - foil) * 0.012;
  } else if (uWhat == ${INSIDE} && vFace == 1) {
    c = lit(uCloth * (1.0 + 0.3 * mist), n, sun);
  } else {
    // Mặt trong và mép giấy: ngà, có thớ, tối dần về phía gáy.
    vec3 paper = vec3(0.80, 0.755, 0.665) * (1.0 + 0.05 * mist + 0.06 * fibre);
    float spine = 1.0 - 0.42 * exp(-vOn.x * uLeaf.x * 22.0) * uCrease;
    c = lit(paper, n, sun) * (vFace == 2 ? 0.8 : spine);
    if (uWhat == ${INSIDE} && vFace == 0) {
      // Tấm phim dán lên trang phải, viền hơi lún xuống mặt giấy.
      vec2 half2 = vec2(0.254, 0.4515), q = (vOn - vec2(0.5, 0.505)) * uLeaf.xy, d2 = abs(q) - half2 + 0.012;
      float d = length(max(d2, 0.0)) + min(max(d2.x, d2.y), 0.0) - 0.012, px = fwidth(d);
      c *= 1.0 - 0.34 * smoothstep(0.018, 0.0, d) * smoothstep(-0.004, 0.004, q.x * 0.6 - q.y + 0.2);
      vec3 film = undevelop(texture(uFilm, q / half2 * 0.5 + 0.5).rgb) * (0.55 + 0.45 * uGlow);
      c = mix(c, film, smoothstep(px, -px, d));
    }
  }
  if (uFlip > 0.5) {
    color = vec4(develop(c), 0.26 * exp(-vAt.y * 6.5) * uFlip);
    return;
  }
  color = vec4(finish(c), 1.0);
}`;

const BODY_V = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
uniform float uFlip;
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
  gl_Position = uCamera * vec4(uFlip > 0.5 ? vec3(at.x, -at.y, at.z) : at.xyz, 1.0);
}`;

const FRAME = 0, BRASS = 1, CORD = 2, OUTER: readonly [number, number] = [0.74, 1.2], INNER: readonly [number, number] = [0.602, 1.07];
const BODY_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal, vOwn;
in vec2 vUv;
flat in int vKind;
out vec4 color;
uniform sampler2D uFilm;
uniform vec3 uEye;
uniform float uFlip, uGlow;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  float sun = sunlight(vAt, n);
  if (vKind == ${CORD}) c = lit(vec3(0.30, 0.035, 0.03), n, sun);
  else if (vKind == ${BRASS}) {
    c = lit(vec3(0.42, 0.27, 0.10), n, sun) + yard(vAt, normalize(reflect(ray, n) * vec3(1.0, 1.0, -1.0)), 3.0) * vec3(0.9, 0.62, 0.3) + pow(max(dot(reflect(ray, n), uSun), 0.0), 40.0) * vec3(1.6, 1.2, 0.6);
  } else {
    vec2 q = (vUv - 0.5) * vec2(${OUTER.join(", ")}), side = vec2(${INNER.map((v) => (v / 2).toFixed(4)).join(", ")});
    float along = abs(q.x) / side.x > abs(q.y) / side.y ? 1.0 : 0.0;
    vec3 wood = toLinear(texture(uWood, (along > 0.5 ? q : q.yx) * vec2(1.6, 0.7) + 0.3).rgb) * vec3(0.150, 0.088, 0.056);
    c = lit(wood, n, sun) + pow(max(dot(reflect(ray, n), uSun), 0.0), 18.0) * 0.05;
    if (vOwn.z > 0.6) {
      vec2 d2 = abs(q) - side;
      float d = max(d2.x, d2.y), px = fwidth(d);
      c *= 1.0 - 0.35 * smoothstep(0.004, 0.0, abs(d - 0.062));
      // Lòng khung lún vào: mép trên và mép trái đổ bóng xuống mặt phim.
      vec3 film = undevelop(texture(uFilm, q / side * 0.5 + 0.5).rgb) * (0.5 + 0.5 * uGlow);
      film *= 1.0 - 0.55 * smoothstep(0.03, 0.0, side.y - q.y) - 0.35 * smoothstep(0.022, 0.0, side.x - q.x);
      c = mix(c, film, smoothstep(px, -px, d));
    }
  }
  if (uFlip > 0.5) {
    color = vec4(develop(c), 0.26 * exp(-vAt.y * 6.5) * uFlip);
    return;
  }
  color = vec4(finish(c), 1.0);
}`;

/** Một vế câu đối: chữ nhũ vàng xếp dọc trên giấy đỏ rắc vàng, mỗi dòng một chữ. */
function ribbonArt(text: string): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d"), w = 320, h = Math.round((w * LONG) / RIBBON);
  canvas.width = w;
  canvas.height = h;
  if (!pen) return canvas;
  pen.fillStyle = "#7d1714";
  pen.fillRect(0, 0, w, h);
  let seed = 11 + text.length;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 230; i += 1) {
    const x = random() * w, y = random() * h, r = 1.5 + random() ** 3 * 9;
    pen.fillStyle = `rgba(226, 168, 78, ${(0.12 + random() * 0.4).toFixed(2)})`;
    pen.beginPath();
    for (let k = 0; k < 5; k += 1) pen.lineTo(x + Math.cos(k * 1.25 + random()) * r, y + Math.sin(k * 1.25 + random()) * r);
    pen.fill();
  }
  pen.strokeStyle = "rgba(232, 184, 98, 0.85)";
  pen.lineWidth = 3;
  pen.strokeRect(18, 18, w - 36, h - 36);
  const glyphs = text.includes(" ") ? text.split(" ") : [...text], step = (h - 190) / glyphs.length, letters = glyphs.join("").length > glyphs.length;
  pen.fillStyle = "#f2cd86";
  pen.textAlign = "center";
  pen.textBaseline = "alphabetic";
  const font = (size: number) => `condensed 700 ${size}px Archivo, "Noto Sans SC", "Apple SD Gothic Neo", sans-serif`;
  let size = letters ? 132 : 190;
  pen.font = font(size);
  size = Math.min(size, step * 0.92, (size * (w - 84)) / Math.max(...glyphs.map((glyph) => pen.measureText(glyph).width)));
  pen.font = font(size);
  glyphs.forEach((glyph, i) => pen.fillText(glyph, w / 2, 95 + step * (i + 0.5) + size * 0.35));
  return canvas;
}

type Pose = { eye: Vec3; look: Vec3; shift: readonly [number, number] };
const LENS = 0.46, SEE = 2 * Math.tan(LENS / 2);

const CardsScene: Make<CardsData> = async (canvas, data) => {
  const gl = open(canvas);
  await Promise.all([document.fonts.load("condensed 700 40px Archivo", data.couplet.join("")), document.fonts.ready]).catch(() => undefined);
  const [yard, wood, ...covers] = await Promise.all(["/fx/cards/quan.webp", "/fx/cards/go.webp", ...data.covers].map(picture));
  const { clouds } = await import("../noise");
  const room = build(gl, FULL, ROOM), leaf = build(gl, LEAF_V, LEAF_F), body = build(gl, BODY_V, BODY_F), leafCast = build(gl, LEAF_V, CAST), bodyCast = build(gl, BODY_V, CAST);
  const far = texture(gl, yard), oak = texture(gl, wood, { repeat: true }), mist = texture(gl, clouds(), { repeat: true }), arts = covers.map((cover) => texture(gl, cover)), ribbons = data.couplet.map((text) => texture(gl, ribbonArt(text))), none = plain(gl, [20, 20, 20]);
  const films = data.films().map((video, i) => reel(gl, video, data.posters[i]));
  const lamp = studio(gl, window.innerWidth < 700 ? 1024 : 1536), full = sheet(gl), page = leafMesh(gl, 28, 1), ribbon = leafMesh(gl, 1, 170);
  const solids: Slab & Lathe = { data: [], index: [] };
  slab(solids, OUTER[0], OUTER[1], 0.055, 0.008, 0.006, FRAME, 3);
  const cord = solids.index.length;
  lathe(solids, [[0.0032, 0, CORD], [0.0032, 2.4]], 6);
  const rodFrom = solids.index.length;
  lathe(solids, [[0, -0.165, BRASS], [0.02, -0.165, BRASS], [0.024, -0.15, BRASS], [0.016, -0.142, BRASS], [0.016, 0.142, BRASS], [0.024, 0.15, BRASS], [0.02, 0.165, BRASS], [0, 0.165]], 28);
  const solid = mesh(gl, new Float32Array(solids.data), new Uint32Array(solids.index), [3, 3, 2, 1]);
  const cloth: readonly Vec3[] = [[0.008, 0.0135, 0.017], [0.042, 0.0085, 0.022]];

  let width = 1, height = 1, aspect = 1.6, tall = false, printed: boolean | undefined;
  let poses: readonly Pose[] = [];

  /** Máy nhìn thẳng vào `at` sao cho khung hình cao `high` đơn vị; `shift` tính theo nửa khung. */
  const pose = (at: Vec3, high: number, rise: number, shift: readonly [number, number]): Pose => ({ eye: [at[0], at[1] + rise, at[2] + high / SEE], look: at, shift });

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      aspect = width / height;
      tall = aspect < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
      const [a, b] = CARDS, words = data.words();
      if (tall) {
        // Màn dọc: vật nằm giữa thanh menu và khối chữ. Khung cao bao nhiêu, dời lên bao nhiêu là do khối chữ quyết định.
        const fit = (i: number, at: Vec3, high: number, wide: number, rise: number): Pose => {
          const from = 74 / height, to = Math.max(from + 0.2, data.top(i) - 20 / height), all = Math.max(high / (to - from), wide / aspect);
          return pose(at, all, rise, [0, 1 - (from + to)]);
        };
        poses = [
          fit(0, [0.56, 0.5, 0], 1.06, 1.3, 0.24),
          fit(1, [a.at[0] + 0.26, 0.5, a.at[2]], 1.02, 0.92, 0.1),
          fit(2, [b.at[0] + 0.26, 0.5, b.at[2]], 1.02, 0.92, 0.1),
          fit(3, [STAND[0], 0.78, STAND[2]], 1.52, 1.62, 0.06),
        ];
      } else {
        const near = Math.max(1.2, 1.56 / aspect);
        poses = [
          pose([0.82, 0.52, 0], Math.max(1.92, 3.2 / aspect), 0.24, [0.36, -0.16]),
          pose([a.at[0], 0.5, a.at[2]], near, 0.1, [0, -0.05]),
          pose([b.at[0], 0.5, b.at[2]], near, 0.1, [0, -0.05]),
          pose([STAND[0], 0.77, STAND[2]], Math.max(1.66, 2.9 / aspect), 0.06, [0.37, -0.03]),
        ];
        // Trang chữ in đúng cỡ trang giấy lúc máy đã tới nơi, để một px của khối chữ gần bằng một px màn hình.
        const px = height / near;
        for (const element of words.slice(0, 2)) if (element) {
          element.style.width = `${Math.round(px * WIDE)}px`;
          element.style.height = `${Math.round(px)}px`;
        }
      }
      if (printed && tall) for (const element of words.slice(0, 2)) element?.removeAttribute("style");
      printed = !tall;
    },
    draw({ p, enter, tilt, time }: Frame) {
      const leg = GO.findIndex((span) => p < span[1]), at = leg < 0 ? 2 : leg, go = leg < 0 ? 1 : ease(p, GO[at]), from = poses[at], to = poses[at + 1];
      const arc = Math.sin(Math.PI * go) * (at === 0 ? 0 : 0.45), eye = blend(from.eye, to.eye, go), look = blend(from.look, to.look, go), sway = Math.sin(time * 0.32) * 0.012;
      const view: Sight = sight([eye[0] + tilt.x * 0.16 + sway, eye[1] + (1 - enter) * 0.25 - tilt.y * 0.05, eye[2] + arc], look, LENS, aspect, [mix(from.shift[0], to.shift[0], go), mix(from.shift[1], to.shift[1], go)]);
      // Ba phim: mở khi máy sắp tới, nhả khi đã đi xa.
      const turn = p + 0.0001, live = [turn > 0.1 && turn < 0.47, turn > 0.4 && turn < 0.79, turn > 0.7], soon = [p < 0.55, p > 0.2 && p < 0.88, p > 0.48];
      let playing = false;
      films.forEach((film, i) => { playing = film.run(soon[i], live[i]) || playing; });
      const glow = [ease(p, OPEN[0]), ease(p, OPEN[1]), ease(p, [0.7, 0.8])];

      const swing = [ease(p, OPEN[0]) * (1 - ease(p, SHUT)), ease(p, OPEN[1]) * (1 - 0.55 * ease(p, [0.7, 0.8]))];
      const fold = (i: number) => mix(SHUTTED, OPENED, swing[i]);
      const drop = CARDS.map((_, i) => ease(p, [UNROLL[0] + i * 0.03, UNROLL[1] + i * 0.03 - 0.03]));

      const leaves = (program: Program, light: boolean) => {
        const show = (what: number, stand: Vec3, yaw: number, size: Vec3, bend: Vec3, roll: readonly [number, number, number, number], art: WebGLTexture, film: WebGLTexture, i: number) => {
          gl.uniform4f(program.at("uStand"), ...stand, yaw);
          gl.uniform3f(program.at("uLeaf"), ...size);
          gl.uniform3f(program.at("uBend"), ...bend);
          gl.uniform4f(program.at("uRoll"), ...roll);
          if (light) {
            gl.uniform1i(program.at("uWhat"), what);
            bind(gl, program, "uArt", 0, art);
            bind(gl, program, "uFilm", 1, film);
            gl.uniform3f(program.at("uCloth"), ...cloth[i % 2]);
            gl.uniform1f(program.at("uCrease"), what === COVER || what === INSIDE ? smooth(clamp01(swing[i % 2] * 1.6)) : 0);
            gl.uniform1f(program.at("uGlow"), glow[i]);
          }
          (what === RED ? ribbon : page).draw();
        };
        const flat = [0, 0, 0, 0] as const;
        CARDS.forEach(({ at: stand, turn: yaw }, i) => {
          if (view.eye[0] > stand[0] + 3.2) return;
          show(INSIDE, stand, yaw, [WIDE, 1, 0.007], [BACK, 0, 0], flat, none, films[i].texture, i);
          show(COVER, stand, yaw, [WIDE, 1, 0.007], [fold(i), 0.42 * Math.sin(Math.PI * swing[i]), 0.05], flat, arts[i], none, i);
        });
        if (view.eye[0] > 1.7) data.couplet.forEach((_, i) => {
          const down = 0.05 + (LONG - 0.05) * drop[i], rest = LONG - down;
          show(RED, [STAND[0] + (i ? SPREAD : -SPREAD), 0, STAND[2] - 0.02], 0, [RIBBON, LONG, 0.003], [0, 0, 0], [TOP, down, Math.sqrt(CORE * CORE + (rest * SHEET) / Math.PI), 1], ribbons[i], none, i);
        });
      };
      const bodies = (program: Program, light: boolean) => {
        if (view.eye[0] < 1.7) return;
        const show = (model: Mat4, start: number, count?: number) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          solid.draw(start, count);
        };
        if (light) {
          bind(gl, program, "uFilm", 1, films[2].texture);
          gl.uniform1f(program.at("uGlow"), glow[2]);
        }
        show(place([STAND[0], OUTER[1] / 2 + 0.002, STAND[2]], [-0.07, 0, 0]), 0, cord);
        // Dịp không treo câu đối thì cũng không có thanh treo.
        data.couplet.forEach((_, i) => {
          const t = drop[i], x = STAND[0] + (i ? SPREAD : -SPREAD), down = 0.05 + (LONG - 0.05) * t, r = Math.sqrt(CORE * CORE + ((LONG - down) * SHEET) / Math.PI);
          show(place([x, TOP + 0.012, STAND[2] - 0.02], [0, 0, Math.PI / 2]), rodFrom);
          show(place([x, TOP - down, STAND[2] - 0.02 + r], [0, 0, Math.PI / 2]), rodFrom);
          for (const side of [-1, 1]) show(place([x + side * 0.146, TOP + 0.02, STAND[2] - 0.02], [0, 0, side * 0.16]), cord, rodFrom - cord);
        });
      };

      const focus = blend([0.55, 0.5, -0.1], [STAND[0], 0.6, STAND[2]], ease(p, GO[2]));
      lamp.cast({ ...SUN, middle: focus }, (matrix) => {
        for (const [program, paint] of [[leafCast, leaves], [bodyCast, bodies]] as const) {
          program.use();
          gl.uniformMatrix4fv(program.at("uCamera"), false, matrix);
          gl.uniform1f(program.at("uFlip"), 0);
          paint(program, false);
        }
      });

      // Dìm chỗ đặt chữ: mở đầu và lời kết. Lúc đọc thiệp ở màn ngang thì chữ nằm trên trang giấy nên không cần.
      const reading = Math.min(ease(p, [GO[0][0] + 0.02, GO[0][1]]), 1 - ease(p, [GO[2][0], GO[2][1] - 0.02])), shade = tall ? 0.985 : 0.82 * (1 - reading);
      const text = 1 - (mix(data.top(at), data.top(Math.min(3, at + 1)), go) || 0.6);
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uYard", 2, far);
        bind(gl, program, "uWood", 3, oak);
        bind(gl, program, "uMist", 4, mist);
        gl.uniform2f(program.at("uSize"), canvas.width, canvas.height);
        if (tall) gl.uniform4f(program.at("uShade"), text - 0.02, 0.1, 1, shade);
        else gl.uniform4f(program.at("uShade"), 0.24, 0.34, 0, shade);
        lamp.light(program, 5);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(room);
      full.draw();

      // Bóng soi mờ trên mặt bàn: vẽ lộn ngược mọi thứ, chỉ thấy phần sát mặt bàn.
      gl.enable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      for (const flip of [1, 0]) {
        gl.clear(gl.DEPTH_BUFFER_BIT);
        if (!flip) gl.disable(gl.BLEND);
        for (const [program, paint] of [[leaf, leaves], [body, bodies]] as const) {
          share(program);
          gl.uniform1f(program.at("uFlip"), flip);
          paint(program, true);
        }
      }

      // Chữ in thẳng lên trang trái của thiệp, xoay theo bìa.
      if (!tall) data.words().slice(0, 2).forEach((element, i) => {
        if (!element) return;
        const { at: stand, turn: yaw } = CARDS[i], angle = fold(i) + yaw, along: Vec3 = [Math.cos(angle), 0, Math.sin(angle)], facing: Vec3 = [Math.sin(angle), 0, -Math.cos(angle)];
        const w = element.offsetWidth, h = element.offsetHeight, corner: Vec3 = [stand[0] + along[0] * WIDE + facing[0] * 0.006, 1, stand[2] + along[2] * WIDE + facing[2] * 0.006];
        const toward = (view.eye[0] - corner[0]) * facing[0] + (view.eye[2] - corner[2]) * facing[2];
        if (toward > 0.1 && swing[i] > 0.5) printOn(element, view.matrix, corner, [(-along[0] * WIDE) / w, 0, (-along[2] * WIDE) / w], [0, -1 / h, 0], width, height);
        else element.style.visibility = "hidden";
      });
      return playing;
    },
    dispose() {
      films.forEach((film) => film.dispose());
      data.words().slice(0, 2).forEach((element) => element?.removeAttribute("style"));
    },
  };
};

export default CardsScene;
