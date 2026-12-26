import { clamp01, ease, mix, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, plain, sheet, texture, type Program } from "../gl";
import { LEAF, leafMesh } from "../leaf";
import { branches } from "../leaves";
import { clouds } from "../noise";
import { printOn } from "../print";
import { reel } from "../reel";
import { sight, SIGHT } from "../sight";
import { slab, type Slab } from "../slab";
import { place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { ACROSS, DOWN, GO, type Hung, type Plan } from "./beats";

// Bức tường gạch cuối chiều: một sợi dây căng ngang, vải chiếu phim, ảnh in và giấy ghi chuyện kẹp trên đó, đung đưa khi máy đi qua.

export type LineData = {
  /** Chữ sơn trên tường: tựa, lời kèm phim, tựa bộ ảnh. */
  walls: () => readonly (HTMLElement | null)[];
  /** Chữ in trên hai tờ giấy: chuyện kể và lịch trình. */
  sheets: () => readonly (HTMLElement | null)[];
  film: () => HTMLVideoElement | null;
  poster: string;
  photos: readonly string[];
  captions: readonly string[];
};

const OFF = 0.075, SAG = 0.03, SPAN = 2.3;
const SUN: Sun = { toward: [0.78, 0.52, 1], middle: [0, 0, 0], half: 1.6, deep: 4, wide: 0.05, color: [2.05, 1.62, 1.12], sky: [0.50, 0.515, 0.54], bounce: [0.38, 0.31, 0.26] };
const WOOD = 0, ROPE = 1, METAL = 2;
/** Độ võng của dây ở chỗ x; dây dưới lệch nhịp so với dây trên để đinh không trùng nhau. SPANS: số nhịp để dây đi quá món cuối cùng. */
const LATE = 1.3, SPANS = Math.ceil((Math.max(ACROSS.last, DOWN.last) + 0.6) / SPAN), rope = (x: number, row = 0) => { const t = (((x - row * LATE) / SPAN) % 1 + 1) % 1; return -SAG * 4 * t * (1 - t); };

const SHARED = `
${FILMIC}
uniform sampler2D uMist, uLeaves;
uniform float uTime;
uniform vec4 uCalm;
float box(vec2 q, vec2 b, float r) { vec2 d = abs(q) - b + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
// Nắng xiên lọt qua tán cây: mảng sáng lớn, trong đó có bóng lá đung đưa. Chỗ có chữ trên tường thì khuất nắng.
float dapple(vec3 at) {
  vec2 p = at.xy - at.z * vec2(0.78, 0.52), sway = vec2(sin(uTime * 0.55), cos(uTime * 0.41)) * 0.006;
  float big = smoothstep(0.36, 0.60, textureLod(uMist, p * 0.21 + vec2(0.13, 0.52), 2.0).r + 0.10 * p.y);
  float leaves = textureLod(uLeaves, p * 0.62 + sway, 2.6).r * 0.75 + textureLod(uLeaves, p.yx * 0.41 + 0.3 - sway * 1.6, 3.4).r * 0.8;
  float calm = smoothstep(-0.02, 0.16, box(p - uCalm.xy, uCalm.zw, 0.1));
  return big * (1.0 - clamp(leaves, 0.0, 0.92)) * mix(1.0, calm, step(0.001, uCalm.z));
}`;

const WALL = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform vec2 uDim;
${SIGHT}
${SHARED}
${STUDIO}
float brick(vec2 p, out float id) {
  vec2 s = vec2(0.222, 0.0705);
  float row = floor(p.y / s.y);
  p.x += mod(row, 2.0) * s.x * 0.5;
  vec2 cell = vec2(floor(p.x / s.x), row), q = (fract(p / s) - 0.5) * s, warp = (textureLod(uMist, p * 1.9, 1.0).rg - 0.5) * 0.010;
  id = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
  float rough = textureLod(uMist, p * 5.3 + id, 0.0).r;
  return smoothstep(0.0035, -0.0045, box(q + warp, s * 0.5 - 0.0062, 0.008)) * (0.80 + 0.20 * rough);
}
void main() {
  vec3 ray = sight(vUv);
  vec3 at = uEye + ray * (-uEye.z / min(ray.z, -1e-4));
  float id, skip, e = 0.0022, h = brick(at.xy, id), hx = brick(at.xy + vec2(e, 0.0), skip), hy = brick(at.xy + vec2(0.0, e), skip);
  vec3 n = normalize(vec3((h - hx) * 0.95, (h - hy) * 0.95, 1.0));
  float stain = texture(uMist, at.xy * 0.33).g, grit = texture(uMist, at.xy * 7.0).b;
  vec3 clay = mix(vec3(0.128, 0.053, 0.037), vec3(0.198, 0.092, 0.062), id) * (0.70 + 0.55 * grit) * mix(0.74, 1.12, stain);
  clay = mix(clay, vec3(0.085, 0.052, 0.046), smoothstep(0.86, 0.94, id) * 0.8);
  vec3 mortar = vec3(0.108, 0.092, 0.079) * (0.8 + 0.4 * grit);
  vec3 base = mix(mortar, clay, smoothstep(0.15, 0.55, h));
  float sun = sunlight(at, vec3(0.0, 0.0, 1.0)) * dapple(at);
  vec3 c = lit(base, n, sun) * mix(0.62, 1.0, smoothstep(0.0, 0.5, h));
  vec2 v = vUv - 0.5;
  c *= 1.0 - dot(v, v) * 0.75;
  c *= 1.0 - uDim.y * smoothstep(uDim.x + 0.30, uDim.x, vUv.x);
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.007, 1.0);
}`;

const LEAF_V = `#version 300 es
precision highp float;
uniform mat4 uCamera, uModel;
uniform vec2 uSize;
uniform vec3 uBend;
out vec3 vAt, vNormal;
out vec2 vOn;
flat out int vFace;
${LEAF}
void main() {
  vec3 n, p = leaf(aOn, aSide, aRim, uSize, 0.0028, uBend, n);
  vec4 at = uModel * vec4(p, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * n;
  vOn = vec2(1.0 - aOn.y, 1.0 - aOn.x);
  vFace = int(aFace + 0.5);
  gl_Position = uCamera * at;
}`;
const LEAF_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vOn;
flat in int vFace;
out vec4 color;
uniform sampler2D uShot, uNote;
uniform vec2 uSize;
uniform vec4 uFrame;
uniform int uKind;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal);
  float sun = sunlight(vAt, n) * dapple(vAt);
  vec2 size = uSize.yx, q = vOn * size;
  float weave = uKind == 0 ? texture(uMist, q * vec2(3.0, 90.0)).r * 0.5 + texture(uMist, q * vec2(90.0, 3.0)).g * 0.5 : texture(uMist, q * 4.0).g;
  vec3 base = (uKind == 0 ? vec3(0.70, 0.69, 0.66) : vec3(0.78, 0.765, 0.725)) * (0.95 + 0.10 * weave), c = lit(base, n, sun);
  if (vFace == 0 && uKind != 1) {
    // uFrame: lề trái phải, lề trên, lề dưới, bật ghi chú.
    vec2 low = vec2(uFrame.x, uFrame.z), span = size - vec2(uFrame.x * 2.0, uFrame.y + uFrame.z), uv = (q - low) / span;
    float edge = box(uv * span - span * 0.5, span * 0.5, 0.0015), px = fwidth(edge), inside = smoothstep(px, -px, edge);
    float light = clamp(dot(lit(vec3(1.0), n, sun), vec3(0.30, 0.55, 0.15)), 0.0, 2.6);
    // Ảnh giữ đúng màu gốc; chỗ nắng rọi sáng hơn một chút, chỗ khuất dịu xuống.
    vec3 shot = undevelop(texture(uShot, clamp(uv, 0.0, 1.0)).rgb) * (uKind == 0 ? 0.98 + 0.05 * (weave - 0.5) : mix(0.86, 1.22, smoothstep(0.35, 1.9, light)));
    c = mix(c, shot, inside);
    if (uFrame.w > 0.5 && q.y < uFrame.z) c *= mix(vec3(1.0), vec3(0.016, 0.022, 0.02), texture(uNote, vec2((q.x - uFrame.x) / span.x, q.y / uFrame.z)).a);
  } else if (vFace == 1) c *= 0.8;
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const THING_V = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
uniform float uFrom;
out vec3 vAt, vNormal;
flat out int vKind;
void main() {
  vec4 at = uModel * vec4(aAt, 1.0);
  at.x = max(at.x, uFrom);
  vAt = at.xyz;
  vNormal = mat3(uModel) * aNormal;
  vKind = int(aKind + 0.5);
  gl_Position = uCamera * at;
}`;
const THING_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
flat in int vKind;
out vec4 color;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), base = vec3(0.46, 0.30, 0.16) * (0.75 + 0.5 * texture(uMist, vAt.xy * vec2(9.0, 1.2)).r);
  if (vKind == ${ROPE}) base = vec3(0.40, 0.36, 0.29) * (0.72 + 0.56 * step(0.5, fract(vAt.x * 75.0 + vAt.y * 60.0)));
  if (vKind == ${METAL}) base = vec3(0.16, 0.16, 0.165);
  vec3 c = lit(base, n, sunlight(vAt, n) * dapple(vAt));
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

/** Dòng chú thích dưới ảnh, chữ đen trên nền trong, tối đa hai dòng. */
function note(text: string, wide: number, foot: number, type: number): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d"), k = 1500;
  canvas.width = Math.round(wide * k);
  canvas.height = Math.round(foot * k);
  if (!pen) return canvas;
  const size = type * k, step = size * 1.24;
  pen.font = `620 ${size}px Archivo, sans-serif`;
  const pieces = text.includes(" ") ? text.split(" ").map((word, i) => (i ? ` ${word}` : word)) : [...text], lines = [""];
  for (const piece of pieces) {
    if (lines[lines.length - 1] && pen.measureText(lines[lines.length - 1] + piece).width > canvas.width) lines.push(piece.trimStart());
    else lines[lines.length - 1] += piece;
  }
  lines.forEach((line, i) => pen.fillText(line, 0, canvas.height * 0.5 + (i - (lines.length - 1) / 2) * step + size * 0.34));
  return canvas;
}

const LineScene: Make<LineData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700;
  await Promise.all([document.fonts.load("620 40px Archivo"), document.fonts.ready]).catch(() => undefined);
  const wall = build(gl, FULL, WALL), leaf = build(gl, LEAF_V, LEAF_F), leafCast = build(gl, LEAF_V, CAST), thing = build(gl, THING_V, THING_F), thingCast = build(gl, THING_V, CAST);
  const full = sheet(gl), paper = leafMesh(gl, 20, 2), lamp = studio(gl, small ? 1024 : 2048), mist = texture(gl, clouds(), { repeat: true }), leaves = texture(gl, branches(), { repeat: true });
  const film = reel(gl, data.film(), data.poster), shots = data.photos.map(() => plain(gl, [120, 110, 96]));
  let dead = false, loading = data.photos.length, asked = false, notes: WebGLTexture[] = [], noted: Plan | undefined;

  const shell: Slab = { data: [], index: [] }, parts: number[] = [];
  const part = (add: () => void) => { add(); parts.push(shell.index.length); };
  // Kẹp gỗ, đinh, và sợi dây dài suốt bức tường (ống sáu cạnh uốn theo độ võng).
  part(() => slab(shell, 0.0155, 0.062, 0.011, 0.003, 0.0025, WOOD, 2));
  part(() => slab(shell, 0.014, 0.014, 0.16, 0.006, 0.002, METAL, 3));
  part(() => {
    const first = shell.data.length / 9, steps = 55 * (SPANS + 1), from = -SPAN, to = SPAN * SPANS;
    for (let i = 0; i <= steps; i += 1) for (let j = 0; j < 6; j += 1) {
      const x = mix(from, to, i / steps), a = (j / 6) * Math.PI * 2;
      shell.data.push(x, rope(x) + Math.cos(a) * 0.0033, Math.sin(a) * 0.0033, 0, Math.cos(a), Math.sin(a), i, j, ROPE);
      if (!i) continue;
      const a0 = first + (i - 1) * 6 + j, a1 = first + (i - 1) * 6 + ((j + 1) % 6), b0 = a0 + 6, b1 = a1 + 6;
      shell.index.push(a0, b0, a1, a1, b0, b1);
    }
  });
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);
  const go = track([[0, 0], [GO[0] * 0.6, 0.006], [GO[1], 1], [1, 1]]);

  let width = 1, height = 1, tall = false, plan = ACROSS, push = 0, swing = 0, seen = -1;
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      tall = width / height < 0.8;
      plan = tall ? DOWN : ACROSS;
      gl.viewport(0, 0, canvas.width, canvas.height);
      if (noted !== plan) {
        notes.forEach((made) => gl.deleteTexture(made));
        notes = data.captions.map((text, i) => {
          const item = plan.hung.find((one) => one.kind === "print" && one.n === i);
          return texture(gl, note(text, (item?.wide ?? 0.6) - plan.rim * 2, plan.foot, plan.type));
        });
        noted = plan;
      }
    },
    draw({ p, enter, tilt, time, dt }: Frame) {
      // Màn dọc lấy khung theo bề ngang; máy tính bảng thì lùi ra cho đủ cả hai hàng ảnh, miễn tờ giấy còn rộng từ 340 px để dễ đọc.
      const aspect = width / height, high = 0.42, all = tall ? Math.max(0.8 / aspect, Math.min(1.62, (0.74 * height) / 340)) : Math.max(1.22, 1.72 / aspect), wide = all * aspect;
      const last = tall ? plan.last : plan.last + 0.31 + 0.12 - wide / 2, x = mix(0, last, go(p)), deep = all / 2 / Math.tan(high / 2);
      // Tới đoạn có hai hàng ảnh thì máy hạ xuống cho thấy chú thích hàng dưới, nhưng không để mất sợi dây trên.
      const dip = tall ? Math.max(0, Math.min(0.97 - all / 2, all / 2 - 0.64)) * ease(x, [0.85, 1.45]) : 0;
      const eye: Vec3 = [x + 0.10 + tilt.x * 0.12, 0.04 - dip - (1 - enter) * 0.25 - tilt.y * 0.06, deep], view = sight(eye, [x, -dip, 0], high, aspect, [0, tall ? -0.02 : 0]);
      // Máy lướt qua thì gió làm giấy đung đưa rồi lặng dần.
      const pace = seen < 0 ? 0 : (p - seen) / Math.max(dt, 0.008);
      seen = p;
      swing += (clamp01(Math.abs(pace) * 5) * 0.16 * Math.sign(pace) - swing * 9 - push * 1.7) * Math.min(dt, 0.04) * 6;
      push += swing * Math.min(dt, 0.04) * 6;
      const near = plan.hung.filter((item) => Math.abs(item.x - x) < wide / 2 + item.wide / 2 + 0.5);
      if (!asked && enter > 0.2) {
        asked = true;
        data.photos.forEach((src, i) => void picture(src).then((image) => { if (!dead) texture(gl, image, {}, shots[i]); }).catch(() => undefined).finally(() => { loading -= 1; }));
      }
      const rolling = film.run(near.some((item) => item.kind === "cloth"), Math.abs(plan.hung[0].x - x) < wide / 2 + 0.2 && enter > 0.5);

      const angle = (item: Hung) => 0.012 + Math.abs(push) * 0.9 * (item.kind === "cloth" ? 0.6 : 1) + (item.kind === "sheet" ? 0.004 : 0.010) * Math.sin(time * 0.9 + item.x * 2.3);
      /** Tờ treo: mép trên dính dây, quay quanh dây; trục dài của lưới chạy xuống dưới. */
      const hang = (item: Hung): Mat4 => {
        const y = plan.lines[item.row] + rope(item.x, item.row), a = angle(item), c = Math.cos(a), s = Math.sin(a);
        return new Float32Array([0, -c, s, 0, 0, s, c, 0, -1, 0, 0, 0, item.x + item.wide / 2, y - 0.006, OFF, 1]);
      };
      const papers = (program: Program, light: boolean) => {
        for (const item of near) {
          gl.uniformMatrix4fv(program.at("uModel"), false, hang(item));
          gl.uniform2f(program.at("uSize"), item.high, item.wide);
          const curl = item.kind === "sheet" ? 0 : 0.10 + 0.05 * Math.sin(time * 0.7 + item.x * 3.1);
          gl.uniform3f(program.at("uBend"), 0, item.kind === "cloth" ? 0.03 : curl, item.high * 0.25);
          if (light) {
            const cloth = item.kind === "cloth", rim = cloth ? 0.022 : plan.rim;
            gl.uniform1i(program.at("uKind"), cloth ? 0 : item.kind === "sheet" ? 1 : 2);
            gl.uniform4f(program.at("uFrame"), rim, cloth ? 0.034 : plan.rim, cloth ? 0.022 : plan.foot, item.kind === "print" ? 1 : 0);
            bind(gl, program, "uShot", 0, cloth ? film.texture : shots[item.n] ?? shots[0]);
            bind(gl, program, "uNote", 1, notes[item.n] ?? notes[0]);
          }
          paper.draw();
        }
      };
      const things = (program: Program) => {
        const show = (model: Mat4, i: number) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          solid.draw(i ? parts[i - 1] : 0, parts[i] - (i ? parts[i - 1] : 0));
        };
        plan.lines.forEach((y, row) => {
          // Dây dưới chỉ bắt đầu từ cái đinh đầu tiên, để không cắt ngang khối tựa.
          gl.uniform1f(program.at("uFrom"), row ? LATE : -99);
          show(place([row * LATE, y, OFF]), 2);
          gl.uniform1f(program.at("uFrom"), -99);
          for (let i = row ? 0 : -1; i <= SPANS; i += 1) if (Math.abs(i * SPAN + row * LATE - x) < wide / 2 + 0.4) show(place([i * SPAN + row * LATE, y, OFF / 2 - 0.035]), 1);
        });
        for (const item of near) {
          const y = plan.lines[item.row] + rope(item.x, item.row), spots = item.kind === "cloth" ? [-0.46, -0.155, 0.155, 0.46] : [-0.33, 0.33];
          for (const spot of spots) {
            const model = times(place([item.x + spot * item.wide, y, OFF], [-angle(item), 0, spot * 0.09]), place([0, -0.012, 0.0085], [0.05, 0, 0]));
            show(model, 0);
          }
        }
      };
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        bind(gl, program, "uLeaves", 3, leaves);
        gl.uniform1f(program.at("uTime"), time);
        // Khối tựa: màn ngang nằm bên trái tấm vải, màn dọc nằm dưới tấm vải.
        if (tall) gl.uniform4f(program.at("uCalm"), 0, -0.42, 0.46, 0.44);
        else gl.uniform4f(program.at("uCalm"), -wide / 2 + 0.3, 0, 0.52, 0.55);
        lamp.light(program, 5);
      };
      gl.disable(gl.CULL_FACE);
      lamp.cast({ ...SUN, middle: [x, 0, 0] }, (matrix) => {
        for (const [program, paint] of [[leafCast, () => papers(leafCast, false)], [thingCast, () => things(thingCast)]] as const) {
          program.use();
          gl.uniformMatrix4fv(program.at("uCamera"), false, matrix);
          paint();
        }
      });
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(wall);
      gl.uniform2f(wall.at("uDim"), tall ? -9 : 0.36, tall ? 0 : 0.35 * (1 - go(p) * 3 > 0 ? 1 - go(p) * 3 : 0));
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(leaf);
      papers(leaf, true);
      share(thing);
      things(thing);

      // Chữ thật: sơn trên tường, in trên giấy.
      const paint = (element: HTMLElement | null, left: number, top: number, span: number, model?: Mat4) => {
        if (!element) return;
        const px = Math.round((span / all) * height), unit = span / px;
        if (Math.abs(left + span / 2 - x) > wide / 2 + span) { element.style.visibility = "hidden"; return; }
        if (element.offsetWidth !== px) element.style.width = `${px}px`;
        if (!model) printOn(element, view.matrix, [left, top, 0.001], [unit, 0, 0], [0, -unit, 0], width, height);
        else {
          const right: Vec3 = [-model[8] * unit, -model[9] * unit, -model[10] * unit], under: Vec3 = [model[0] * unit, model[1] * unit, model[2] * unit];
          printOn(element, view.matrix, [model[12] + model[8] * span + model[4] * 0.002, model[13] + model[9] * span + model[5] * 0.002, model[14] + model[10] * span + model[6] * 0.002], right, under, width, height);
        }
      };
      const [title, clip, heading] = data.walls(), cloth = plan.hung[0], under = plan.lines[0] + rope(cloth.x) - cloth.high - 0.045;
      if (tall) {
        paint(clip, -0.37, under, 0.74);
        paint(title, -0.37, under - 0.045 - ((clip?.offsetHeight ?? 60) / height) * all, 0.74);
      } else {
        const left = -wide / 2 + wide * 0.046, span = cloth.x - cloth.wide / 2 - 0.09 - left;
        paint(title, left, ((title?.offsetHeight ?? 300) / height) * all * 0.5 + 0.01, span);
        paint(clip, cloth.x - cloth.wide / 2, under, cloth.wide);
      }
      paint(heading, ...plan.heading);
      data.sheets().forEach((element, i) => {
        const item = plan.hung.find((one) => one.kind === "sheet" && one.n === i);
        if (item && element) {
          const px = Math.round((item.high / all) * height);
          if (element.offsetHeight !== px) element.style.height = `${px}px`;
          paint(element, item.x - item.wide / 2, 0, item.wide, hang(item));
        }
      });
      return rolling || loading > 0 || Math.abs(swing) + Math.abs(push) > 0.0005 || true;
    },
    dispose() {
      dead = true;
      film.dispose();
      for (const element of [...data.walls(), ...data.sheets()]) element?.removeAttribute("style");
    },
  };
};

export default LineScene;
