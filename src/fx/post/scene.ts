import { clamp01, ease, mix, seg, smooth } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, plain, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { branches } from "../leaves";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import { slab, type Slab } from "../slab";
import { blend, minus, place, plus, times, unit, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { FILL, FLAP, FLY, OPEN, SLIDE } from "./beats";

// Bức tường vôi vàng chân sơn xanh, biển số nhà tráng men và hộp thư sắt. Mặt tường là z = 0, đơn vị là mét.

export type PostData = {
  /** Tựa trang, sơn thẳng lên tường. */
  words: () => HTMLElement | null;
  /** Số nhà và tên đường trên biển. */
  number: string;
  street: string;
  /** Tên công ty, trên hộp thư và đầu tờ giấy. */
  name: string;
  /** Các dòng nhỏ đầu thư: địa chỉ, điện thoại, email. */
  head: readonly string[];
  /** Tên các ô cần điền, in sẵn trên giấy. */
  fields: readonly string[];
};

const PLATE = 0, PAINT = 1, HOLE = 2, BRASS = 3, PAPER = 4;
const LETTER = 0.4, FOLD = 0.1887;
const SUN: Sun = { toward: [-0.62, 0.78, 1], middle: [0, 0, 0.1], half: 1.5, deep: 4, wide: 0.045, color: [1.98, 1.66, 1.20], sky: [0.42, 0.46, 0.53], bounce: [0.34, 0.27, 0.18] };

const SHARED = `
${FILMIC}
uniform sampler2D uMist, uLeaves;
uniform float uTime, uMove; // uMove: màn rộng hơn thì hòm thư lùi sang phải, mảng tường và bóng lá đi theo nó
uniform vec4 uCalm;
float box(vec2 q, vec2 b, float r) { vec2 d = abs(q) - b + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
// Bóng cành lá rơi chéo trên tường, đung đưa nhẹ; chỗ có chữ thì thưa đi.
float leaves(vec3 at) {
  vec2 here = at.xy + at.z * vec2(0.62, -0.78), p = here - vec2(uMove, 0.0), sway = vec2(sin(uTime * 0.6), cos(uTime * 0.43)) * 0.007;
  float where = smoothstep(0.34, 0.56, textureLod(uMist, p * 0.19 + vec2(0.31, 0.07), 2.0).b + 0.20 * p.y);
  float shade = textureLod(uLeaves, p * 0.55 + sway, 2.2).r * 0.8 + textureLod(uLeaves, p.yx * 0.37 + 0.2 - sway * 1.5, 3.2).r * 0.7;
  return 1.0 - clamp(where * shade, 0.0, 0.86) * mix(0.25, 1.0, smoothstep(-0.05, 0.2, box(here - uCalm.xy, uCalm.zw, 0.1)));
}
vec3 around(vec3 r) {
  float up = r.y * 0.5 + 0.5;
  return mix(vec3(0.20, 0.15, 0.09), vec3(0.62, 0.76, 0.95), smoothstep(0.42, 0.80, up)) * mix(0.5, 1.0, smoothstep(-0.2, 0.5, r.z));
}`;

const WALL = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform float uBand;
${SIGHT}
${SHARED}
${STUDIO}
float rough(vec2 p) { return textureLod(uMist, p * 1.3, 0.0).r * 0.9 + textureLod(uMist, p * 4.1, 0.0).g * 0.34 + textureLod(uMist, p * 11.0, 0.0).b * 0.10; }
void main() {
  vec3 ray = sight(vUv), at = uEye + ray * (-uEye.z / min(ray.z, -1e-4));
  vec2 p = at.xy - vec2(uMove, 0.0);
  float e = 0.004, h = rough(p);
  vec3 n = normalize(vec3((h - rough(p + vec2(e, 0.0))) * 0.62, (h - rough(p + vec2(0.0, e))) * 0.62, 1.0));
  float large = textureLod(uMist, p * 0.27 + 0.4, 1.0).r, patchy = textureLod(uMist, p * 0.83, 0.0).g, grit = texture(uMist, p * 9.0).b;
  // Vôi vàng quét nhiều lớp: loang đậm nhạt, vệt nước chảy dọc, chỗ tróc lộ lớp vữa trắng.
  vec3 lime = mix(vec3(0.470, 0.290, 0.105), vec3(0.625, 0.430, 0.190), smoothstep(0.2, 0.8, large)) * (0.90 + 0.18 * grit);
  float streak = textureLod(uMist, vec2(p.x * 3.4, p.y * 0.16 + 0.2), 0.0).r;
  lime *= 1.0 - 0.20 * smoothstep(0.52, 0.80, streak) * smoothstep(-0.4, 0.8, p.y);
  float line = uBand + (textureLod(uMist, vec2(p.x * 0.9, 0.3), 1.0).r - 0.5) * 0.016, below = smoothstep(0.0022, -0.0022, p.y - line);
  vec3 moss = mix(vec3(0.020, 0.075, 0.058), vec3(0.034, 0.108, 0.084), smoothstep(0.2, 0.8, large)) * (0.86 + 0.28 * grit);
  vec3 base = mix(lime, moss, below);
  float worn = textureLod(uMist, p * 0.43 + 0.77, 0.0).b + 0.22 * (patchy - 0.5) - 0.10 * smoothstep(-0.5, 0.35, p.y), quiet = 0.2 * smoothstep(0.16, -0.02, box(at.xy - uCalm.xy, uCalm.zw, 0.1)), chip = smoothstep(0.852, 0.862, worn - quiet);
  base = mix(base, vec3(0.470, 0.420, 0.340) * (0.80 + 0.4 * grit), chip * 0.92);
  base *= 1.0 - 0.45 * smoothstep(0.838, 0.852, worn - quiet) * (1.0 - chip);
  float crack = abs(textureLod(uMist, p * 0.52 + vec2(0.15, 0.6), 0.0).r - 0.505) / 0.004, where = smoothstep(0.55, 0.75, textureLod(uMist, p * 0.31, 2.0).g);
  base *= 1.0 - 0.5 * smoothstep(1.0, 0.2, crack) * where * step(quiet, 0.02);
  base *= mix(1.0, 0.80, smoothstep(0.55, -0.9, p.y) * 0.8);
  vec3 c = lit(base, n, sunlight(at, vec3(0.0, 0.0, 1.0)) * leaves(at));
  // Mép lớp sơn xanh dày lên một chút nên có đường sáng mảnh.
  c += base * 0.35 * smoothstep(0.004, 0.0, abs(p.y - line + 0.002));
  vec2 v = vUv - 0.5;
  color = vec4(develop(c * (1.0 - dot(v, v) * 0.55)) + grain(gl_FragCoord.xy) * 0.006, 1.0);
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
uniform sampler2D uInk;
uniform vec3 uEye;
uniform vec2 uPart;
uniform float uWhite;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  float front = step(0.6, vOwn.z), sun = sunlight(vAt, n) * leaves(vAt), fresnel, grit = texture(uMist, vUv * 3.0).g;
  if (vKind == ${PAPER}) {
    c = lit(vec3(0.80, 0.785, 0.745) * (0.97 + 0.06 * grit), n, sun);
    if (front > 0.5) c = mix(c, vec3(0.012, 0.016, 0.015), texture(uInk, vec2(vUv.x, (vUv.y + uPart.x) / 3.0)).a * 0.92);
    else c *= 0.93;
    c += vec3(0.80, 0.74, 0.62) * uSunColor * max(-dot(n, uSun), 0.0) * 0.30;
    vec3 done = develop(c) + grain(gl_FragCoord.xy) * 0.006 * (1.0 - uWhite);
    color = vec4(mix(done, vec3(0.9569, 0.9569, 0.9373), uWhite), 1.0);
    return;
  }
  if (vKind == ${HOLE}) { color = vec4(develop(vec3(0.004)) , 1.0); return; }
  if (vKind == ${PLATE}) {
    // Men xanh dày, mép hơi vồng; chữ trắng tráng sau nên nổi lên một chút.
    vec2 rim = (vUv - 0.5) * 2.0;
    vec4 ink = texture(uInk, vUv);
    n = normalize(n + vec3(rim * pow(max(abs(rim.x), abs(rim.y)), 8.0) * 0.22, 0.0) * front);
    vec3 base = mix(vec3(0.011, 0.040, 0.165), vec3(0.72, 0.73, 0.72), ink.a * front);
    float chip = smoothstep(0.93, 1.0, max(abs(rim.x), abs(rim.y)) + 0.35 * (texture(uMist, vUv * 1.7 + 0.21).r - 0.62));
    base = mix(base, vec3(0.055, 0.032, 0.022), chip * front);
    fresnel = 0.045 + 0.5 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
    c = lit(base, n, sun) + around(reflect(ray, n)) * fresnel * (1.0 - chip) + uSunColor * pow(max(dot(reflect(ray, n), uSun), 0.0), 220.0) * 1.6 * sun;
  } else if (vKind == ${BRASS}) {
    fresnel = 0.7 + 0.3 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
    c = lit(vec3(0.16, 0.095, 0.03), n, sun) + around(reflect(ray, n)) * vec3(0.86, 0.60, 0.27) * fresnel * 0.8 + uSunColor * vec3(0.9, 0.62, 0.3) * pow(max(dot(reflect(ray, n), uSun), 0.0), 60.0) * sun;
  } else {
    // Sắt sơn xanh rêu, trầy ở mép.
    vec3 base = vec3(0.022, 0.078, 0.060) * (0.92 + 0.16 * grit);
    float edge = 1.0 - max(max(abs(vOwn.x), abs(vOwn.y)), abs(vOwn.z)), scratch = smoothstep(0.05, 0.25, edge) * smoothstep(0.42, 0.68, texture(uMist, vAt.xy * 6.0).r);
    base = mix(base, vec3(0.10, 0.105, 0.10), scratch * 0.8);
    if (uPart.y > 0.5 && front > 0.5) {
      // Gờ dập nổi chạy quanh mặt hộp, và vệt nước mưa từ nắp chảy xuống.
      vec2 q = (vUv - 0.5) * vec2(0.54, 0.4);
      float rim = box(q, vec2(0.248, 0.178), 0.014);
      n = normalize(n + vec3(normalize(q) * sign(rim) * smoothstep(0.0045, 0.0, abs(rim)) * 0.75, 0.0));
      base *= 1.0 - 0.20 * smoothstep(0.50, 0.78, texture(uMist, vec2(vUv.x * 2.6 + 0.3, vUv.y * 0.12)).g) * vUv.y;
    }
    if (uPart.y > 0.5) base = mix(base, vec3(0.74, 0.69, 0.56), texture(uInk, vUv).a * front * (0.80 + 0.2 * smoothstep(0.3, 0.5, texture(uMist, vUv * 5.0).r)));
    fresnel = 0.05 + 0.45 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
    c = lit(base, n, sun) + around(reflect(ray, n)) * fresnel * 0.7 + uSunColor * pow(max(dot(reflect(ray, n), uSun), 0.0), 38.0) * 0.16 * sun;
  }
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

type Pen = CanvasRenderingContext2D;
const canvasOf = (wide: number, high: number, paint: (pen: Pen, w: number, h: number) => void) => {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  canvas.width = Math.round(wide);
  canvas.height = Math.round(high);
  if (pen) paint(pen, canvas.width, canvas.height);
  return canvas;
};
/** Chữ vừa khít bề ngang cho trước, không vượt cỡ `most`. */
const fit = (pen: Pen, text: string, font: (size: number) => string, room: number, most: number) => {
  pen.font = font(100);
  const size = Math.min(most, (100 * room) / pen.measureText(text).width);
  pen.font = font(size);
  return size;
};
const bold = (size: number) => `condensed 700 ${size}px Archivo, sans-serif`;

const PostScene: Make<PostData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700;
  await Promise.all([document.fonts.load("condensed 700 40px Archivo"), document.fonts.load("500 40px Archivo"), document.fonts.ready]).catch(() => undefined);
  const wall = build(gl, FULL, WALL), thing = build(gl, THING_V, THING_F), cast = build(gl, THING_V, CAST), full = sheet(gl), lamp = studio(gl, small ? 1024 : 2048);
  const mist = texture(gl, clouds(), { repeat: true }), shade = texture(gl, branches(), { repeat: true }), blank = plain(gl, [0, 0, 0, 0]);
  const PLATE_W = 0.5, PLATE_H = 0.345, BOX_W = 0.54, BOX_H = 0.4;
  const plateInk = texture(gl, canvasOf(1100, (1100 * PLATE_H) / PLATE_W, (pen, w, h) => {
    pen.strokeStyle = pen.fillStyle = "#fff";
    pen.lineWidth = 13;
    pen.beginPath();
    pen.roundRect(34, 34, w - 68, h - 68, 26);
    pen.stroke();
    pen.textAlign = "center";
    const size = fit(pen, data.number, bold, w * 0.6, h * 0.66);
    pen.fillText(data.number, w / 2, h * 0.36 + size * 0.36);
    fit(pen, data.street, bold, w * 0.8, h * 0.17);
    pen.fillText(data.street, w / 2, h * 0.845);
  }));
  const boxInk = texture(gl, canvasOf(1000, (1000 * BOX_H) / BOX_W, (pen, w, h) => {
    pen.fillStyle = "#fff";
    pen.textAlign = "center";
    fit(pen, data.name, bold, w * 0.62, h * 0.15);
    pen.fillText(data.name, w / 2, h * 0.66);
  }));
  const letterInk = texture(gl, canvasOf(1000, (1000 * FOLD * 3) / LETTER, (pen, w, h) => {
    const m = w * 0.085;
    pen.fillStyle = "#fff";
    fit(pen, data.name, bold, w * 0.5, 62);
    pen.fillText(data.name, m, m + 40);
    pen.font = "500 23px Archivo, sans-serif";
    data.head.forEach((line, i) => pen.fillText(line, m, m + 84 + i * 31));
    pen.fillRect(m, h * 0.205, w - m * 2, 3);
    pen.font = "560 27px Archivo, sans-serif";
    data.fields.forEach((field, i) => {
      const y = h * 0.30 + i * h * 0.083;
      pen.fillText(field, m, y);
      const from = m + pen.measureText(field).width + 18;
      pen.fillRect(from, y + 6, w - m - from, 1.6);
    });
    for (let y = h * 0.30 + data.fields.length * h * 0.083; y < h - m; y += h * 0.055) pen.fillRect(m, y, w - m * 2, 1.6);
  }));

  const shell: Slab & Lathe = { data: [], index: [] }, parts: number[] = [];
  const part = (add: () => void) => { add(); parts.push(shell.index.length); };
  part(() => slab(shell, PLATE_W, PLATE_H, 0.009, 0.024, 0.004, PLATE, 6));
  part(() => slab(shell, BOX_W, BOX_H, 0.15, 0.02, 0.009, PAINT, 6));
  part(() => slab(shell, BOX_W + 0.045, 0.026, 0.205, 0.008, 0.006, PAINT, 3));
  part(() => slab(shell, 0.44, 0.05, 0.003, 0.004, 0.0008, HOLE, 2));
  part(() => slab(shell, 0.462, 0.076, 0.006, 0.006, 0.0022, PAINT, 3));
  part(() => lathe(shell, [[0.0175, 0, BRASS], [0.0175, 0.005, BRASS], [0.014, 0.0085, BRASS], [0.006, 0.0095, BRASS], [0, 0.0095]], 28, true));
  part(() => lathe(shell, [[0.0095, 0, BRASS], [0.009, 0.003, BRASS], [0.0055, 0.0055, BRASS], [0, 0.0062]], 18, true));
  part(() => slab(shell, 0.0034, 0.014, 0.002, 0.0015, 0.0004, HOLE, 2));
  part(() => slab(shell, LETTER, FOLD, 0.0011, 0.0012, 0.0004, PAPER, 1));
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);
  const [PLATE_N, BODY_N, LID_N, HOLE_N, FLAP_N, LOCK_N, SCREW_N, KEY_N, PAPER_N] = [0, 1, 2, 3, 4, 5, 6, 7, 8];

  let width = 1, height = 1, tall = false;
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      tall = width / height < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt, time }: Frame) {
      const aspect = width / height, high = 0.42, half = Math.tan(high / 2), start = tall ? Math.max(1.72, 0.76 / aspect) : Math.max(1.42, 2.2 / aspect), wide = start * aspect;
      const near = ease(p, [0.07, 0.42]), all = mix(start, tall ? 1.28 : 0.98, near), deep = all / 2 / half;
      const px = tall ? 0 : wide * 0.235, plateAt: Vec3 = [px, tall ? 0.52 : 0.325, 0.0045], boxAt: Vec3 = [px, tall ? 0.10 : -0.135, 0.075], band = tall ? -0.2 : -0.5;
      const look: Vec3 = [mix(0, tall ? 0 : px * 0.74, near), mix(0, tall ? 0.16 : -0.02, near), 0], eye: Vec3 = [look[0] - (tall ? 0.05 : 0.16) * (1 - near) + tilt.x * 0.10, look[1] + 0.05 - (1 - enter) * 0.18 - tilt.y * 0.05, deep], view = sight(eye, look, high, aspect);
      const ahead = unit(minus(look, eye)), slot: Vec3 = [boxAt[0], boxAt[1] + 0.098, 0.15];

      // Lá thư: nằm ngang trượt khỏi khe, ngửa dần về phía người xem, bung nếp trên rồi nếp dưới, cuối cùng áp sát ống kính.
      const out = ease(p, SLIDE), fly = ease(p, FLY), fill = seg(p, FILL) ** 2 * (3 - 2 * seg(p, FILL));
      const show = Math.min(deep - 0.3, Math.max((FOLD * 3) / (2 * half * 0.8), LETTER / (2 * half * aspect * 0.86))), cover = Math.min((LETTER * 0.9) / (2 * half * aspect), (FOLD * 3 * 0.9) / (2 * half));
      const exit: Vec3 = [slot[0], slot[1], slot[2] + mix(-FOLD * 0.62, FOLD * 0.62, out)], goal = plus(eye, ahead, mix(show, cover, fill)), arc = Math.sin(Math.PI * fly);
      const at = plus(blend(exit, goal, fly), [0, 1, 0], arc * 0.10), letter = place(at, [mix(-Math.PI / 2 + 0.06, 0, smooth(clamp01(fly * 1.15))) + arc * 0.12, arc * 0.42 * (tall ? 0.5 : 1), Math.sin(fly * 5) * 0.05 * (1 - fly) + arc * 0.07]);
      const flatten = 0.16 * (1 - fill), upper = mix(Math.PI * 0.995, flatten, ease(p, [OPEN[0], mix(OPEN[0], OPEN[1], 0.7)])), lower = mix(Math.PI * 0.99, flatten, ease(p, [mix(OPEN[0], OPEN[1], 0.3), OPEN[1]]));
      const panels: readonly (readonly [Mat4, number])[] = [
        [letter, 1],
        [times(times(letter, place([0, FOLD / 2, 0.0024 * smooth(upper / Math.PI)], [upper, 0, 0])), place([0, FOLD / 2, 0])), 2],
        [times(times(letter, place([0, -FOLD / 2, 0.0012 * smooth(lower / Math.PI)], [-lower, 0, 0])), place([0, -FOLD / 2, 0])), 0],
      ];
      const lift = ease(p, FLAP) * (1 - ease(p, [FLY[0] + 0.03, FLY[0] + 0.09])), swing = 0.05 + lift * 1.32 + Math.sin(Math.max(0, p - FLY[0] - 0.09) * 90) * 0.12 * Math.exp(-Math.max(0, p - FLY[0] - 0.09) * 34);
      const mounts: readonly (readonly [number, Mat4])[] = [
        [PLATE_N, place(plateAt, [0, 0, -0.012])],
        ...([[-1, 1], [1, 1], [-1, -1], [1, -1]] as const).map(([sx, sy]) => [SCREW_N, times(place(plateAt, [0, 0, -0.012]), place([sx * (PLATE_W / 2 - 0.04), sy * (PLATE_H / 2 - 0.04), 0.0045], [Math.PI / 2, 0, 0]))] as const),
        [BODY_N, place(boxAt)],
        [LID_N, place([boxAt[0], boxAt[1] + BOX_H / 2 + 0.014, boxAt[2] + 0.022], [0.11, 0, 0])],
        [HOLE_N, place(slot)],
        [FLAP_N, times(place([slot[0], slot[1] + 0.036, slot[2] + 0.0055], [-swing, 0, 0]), place([0, -0.037, 0]))],
        [LOCK_N, place([boxAt[0], boxAt[1] - 0.128, 0.1495], [Math.PI / 2, 0, 0])],
        [KEY_N, place([boxAt[0], boxAt[1] - 0.128, 0.159])],
      ];
      const things = (program: Program, light: boolean) => {
        const show3 = (model: Mat4, i: number) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          solid.draw(i ? parts[i - 1] : 0, parts[i] - (i ? parts[i - 1] : 0));
        };
        for (const [i, model] of mounts) {
          if (light) {
            bind(gl, program, "uInk", 0, i === PLATE_N ? plateInk : i === BODY_N ? boxInk : blank);
            gl.uniform2f(program.at("uPart"), 0, i === BODY_N ? 1 : 0);
          }
          show3(model, i);
        }
        if (light) {
          bind(gl, program, "uInk", 0, letterInk);
          gl.uniform1f(program.at("uWhite"), smooth(seg(p, [mix(FILL[0], FILL[1], 0.35), mix(FILL[0], FILL[1], 0.9)])));
        }
        if (out > 0) for (const [model, row] of panels) {
          if (light) gl.uniform2f(program.at("uPart"), row, 0);
          show3(model, PAPER_N);
        }
      };
      gl.disable(gl.CULL_FACE);
      lamp.cast({ ...SUN, middle: [look[0], look[1], 0.1] }, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        things(cast, false);
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        bind(gl, program, "uLeaves", 3, shade);
        gl.uniform1f(program.at("uTime"), time);
        gl.uniform1f(program.at("uMove"), tall ? 0 : px - 0.534); // 0.534 là chỗ của hòm thư ở màn 16:10
        gl.uniform4f(program.at("uCalm"), ...(tall ? [0, -0.5, 0.4, 0.26] : [-wide * 0.24, 0.02, wide * 0.22, 0.34]) as [number, number, number, number]);
        lamp.light(program, 5);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(wall);
      gl.uniform1f(wall.at("uBand"), band);
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(thing);
      things(thing, true);

      const element = data.words();
      if (element) {
        const left = tall ? -wide / 2 + wide * 0.055 : -wide / 2 + wide * 0.045, span = tall ? wide * 0.89 : wide * 0.47, across = Math.round((span / start) * height), size = span / across;
        if (element.offsetWidth !== across) element.style.width = `${across}px`;
        const rise = tall ? band - 0.045 : (element.offsetHeight * size) / 2 + 0.03;
        if (fill > 0.4) element.style.visibility = "hidden";
        else printOn(element, view.matrix, [left, rise, 0.001], [size, 0, 0], [0, -size, 0], width, height);
        // Lá thư bay ngang thì che chữ, vì chữ nằm trên lớp HTML phía trên khung vẽ.
        element.style.opacity = (1 - seg(p, tall ? [0.12, 0.23] : [0.08, 0.19])).toFixed(3);
      }
      return true;
    },
    dispose() {
      data.words()?.removeAttribute("style");
    },
  };
};

export default PostScene;
