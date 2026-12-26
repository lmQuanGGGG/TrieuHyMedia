import { clamp01, ease, mix, seg, smooth } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { branches } from "../leaves";
import { clouds } from "../noise";
import { printOn } from "../print";
import { reel } from "../reel";
import { sight, SIGHT } from "../sight";
import { blend, place, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { BRUSH } from "./beats";

// Buổi vẽ màu nước của các bạn nhỏ: tờ giấy vẽ dán trên bàn gỗ cạnh cửa sổ, mấy chén màu nấu từ rau củ, cây cọ quét từng nét ngang.
// Nét cọ đi tới đâu thì phim của buổi sáng hôm đó hiện ra tới đó, viền loang như màu nước thật. Đơn vị: chiều cao tờ giấy là 1.

export type PaintData = {
  /** Khối chữ, in lên phần giấy trống. */
  words: () => HTMLElement | null;
  film: () => HTMLVideoElement | null;
  poster: string;
};

const SWEEPS = 6, BLEED = 0.03;
/** Màu từ củ dền, rau bina, nghệ, cà rốt. */
const INKS: readonly Vec3[] = [[0.27, 0.022, 0.105], [0.115, 0.262, 0.042], [0.80, 0.40, 0.012], [0.74, 0.133, 0.024]];
const SUN: Sun = { toward: [-0.62, 1, -0.42], middle: [0, 0.1, 0], half: 1.12, deep: 3.4, wide: 0.055, color: [2.05, 1.88, 1.6], sky: [0.42, 0.46, 0.52], bounce: [0.22, 0.17, 0.12] };
const CLAY = 0, INK = 1, HAIR = 2, METAL = 3, HANDLE = 4;

const SHARED = `
${FILMIC}
uniform sampler2D uLeaves, uMist;
uniform float uTime;
// Nắng qua cành lá ngoài cửa sổ: phần sáng còn lại ở điểm này.
float dapple(vec3 at) {
  vec2 to = at.xz + at.y * vec2(0.62, 0.42);
  float sway = sin(uTime * 0.6 + to.x * 1.7) * 0.012 + sin(uTime * 1.4 + to.y * 3.0) * 0.004;
  float a = textureLod(uLeaves, to * vec2(0.50, 0.56) + vec2(0.13 + sway, 0.41), 3.4).r, b = textureLod(uLeaves, to * vec2(0.83, 0.74) + vec2(0.52 - sway * 1.5, 0.17), 4.2).r;
  return 1.0 - 0.80 * smoothstep(0.02, 0.62, max(a, b * 0.8));
}
vec3 window(vec3 r) {
  float pane = smoothstep(0.30, 0.42, -r.x) * smoothstep(0.98, 0.84, -r.x) * smoothstep(0.30, 0.45, r.y);
  return mix(vec3(0.10, 0.09, 0.08), vec3(2.6, 2.7, 2.8), pane * (0.65 + 0.35 * step(0.06, abs(fract(r.z * 2.2) - 0.5))));
}`;

const GROUND = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform sampler2D uWood, uFilm;
uniform vec4 uPaper, uArea;
uniform vec4 uDabs[4];
uniform vec3 uInks[4];
uniform vec3 uTone;
${SIGHT}
${SHARED}
${STUDIO}
float box(vec2 q, vec2 b) { vec2 d = abs(q) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
// Vùng đã quét màu: dương là ở trong, càng lớn càng xa mép. y: đã quét được bao lâu.
vec2 wash(vec2 q, vec2 half2, float done, vec2 wob) {
  vec2 best = vec2(-1.0, 0.0);
  float each = 2.0 * half2.y / ${SWEEPS}.0;
  for (int i = 0; i < ${SWEEPS}; i++) {
    float f = float(i), way = mod(f, 2.0) < 0.5 ? 1.0 : -1.0, reach = half2.x + ${BLEED} * (0.7 + 0.8 * fract(f * 0.618));
    float mid = -half2.y + (f + 0.5) * each + 0.012 * sin(q.x * 9.0 + f * 2.3) + 0.018 * way * q.x / half2.x;
    float t = clamp((q.x * way) / (2.0 * reach) + 0.5, 0.0, 1.0), off = q.y - mid;
    float side = each * 0.62 + (i == 0 || i == ${SWEEPS - 1} ? ${BLEED} * 0.6 : 0.0) - length(vec2(max(abs(q.x) - reach + each * 0.55, 0.0), off));
    float late = (f + t) / ${SWEEPS}.0 + off * off * 1.1, front = (done - late) * ${SWEEPS}.0 * 2.0 * reach;
    // Màu còn ướt nên loang thêm ra sau khi cọ đi qua, khe hở giữa hai nét dần khép lại.
    side += each * 0.42 * smoothstep(0.04, 0.42, done - late) * smoothstep(reach + 0.004, reach - 0.05, abs(q.x));
    float inside = min(side + wob.x, front + wob.y);
    if (inside > best.x) best = vec2(inside, done - late);
  }
  return best;
}
void main() {
  vec3 ray = sight(vUv);
  float far = -uEye.y / min(ray.y, -1e-4);
  vec3 p = uEye + ray * far, n = vec3(0.0, 1.0, 0.0), r = reflect(ray, n);
  float px = far * 0.0008, sun = sunlight(p, n) * dapple(p);
  vec3 light = uSunColor * uSun.y * sun + uSky;

  // Mặt bàn gỗ óc chó, bóng tờ giấy viền sát mép.
  float rim = box(p.xz, uPaper.xy);
  vec3 wood = toLinear(texture(uWood, p.zx * vec2(0.62, 0.50) + vec2(0.31, 0.12)).rgb) * vec3(0.50, 0.47, 0.46);
  vec3 c = wood * light * (1.0 - 0.5 * exp(-max(rim + 0.004, 0.0) * 90.0)) + window(r) * (0.02 + 0.3 * pow(1.0 - max(-ray.y, 0.0), 5.0)) * 0.25;

  if (rim < 0.004) {
    // Giấy vẽ màu nước: mặt sần, nắng xiên làm nổi từng hạt.
    vec2 g = p.xz * vec2(5.3, 5.3);
    float a = texture(uMist, g).r, b = texture(uMist, g + vec2(0.0045, 0.003)).r, fine = texture(uMist, g * 2.7).g, wide = texture(uMist, p.xz * 1.3).b;
    float relief = clamp((a - b) * 2.6, -0.5, 0.5);
    vec3 paper = vec3(0.86, 0.845, 0.80) * (1.0 + 0.02 * (wide - 0.5)), lit2 = light * (1.0 + relief * 0.34 * sun);
    vec3 sheet2 = paper * lit2;

    // Phim lộ ra theo nét cọ. Mép nét đọng màu đậm, ngoài khung phim thì màu loang thành vệt nhạt.
    vec2 q = p.xz - uPaper.zw, half2 = uArea.xy, wob = vec2((texture(uMist, p.xz * 1.9).r - 0.5) * 0.050 + (a - 0.5) * 0.016, (texture(uMist, p.xz * vec2(1.2, 6.5)).g - 0.5) * 0.12);
    vec2 w = wash(q, half2, uArea.z, wob);
    float on = smoothstep(-0.0012, 0.0016 + px, w.x), pool = exp(-max(w.x, 0.0) * 260.0), out2 = max(0.0, box(q, half2));
    vec2 uv = clamp(q / half2 * vec2(0.5, -0.5) + 0.5, 0.004, 0.996);
    vec3 film = undevelop(textureLod(uFilm, uv, smoothstep(0.0, 0.02, out2) * 4.5).rgb);
    float grainy = 1.0 + (0.5 - a) * 0.16 + (fine - 0.5) * 0.08, wet = exp(-max(w.y, 0.0) * 9.0) * on;
    float dense = grainy * (1.0 + 0.55 * pool) * mix(1.0, 0.50, smoothstep(0.0, 0.045, out2));
    vec3 pigment = pow(max(film, 0.0008), vec3(dense));
    vec3 painted = pigment * lit2 / uTone * (1.0 - 0.10 * wet);
    c = mix(sheet2, painted, on);

    // Mấy chấm thử màu bên cạnh.
    for (int i = 0; i < 4; i++) {
      vec2 k = p.xz - uDabs[i].xy;
      float d = uDabs[i].z * uDabs[i].w - length(k * vec2(1.0, 1.35 - 0.2 * float(i % 2))) + (texture(uMist, p.xz * 3.1 + float(i) * 0.23).r - 0.5) * 0.045;
      float m = smoothstep(-0.001, 0.0016 + px, d) * step(0.02, uDabs[i].w), deep = 0.74 + 0.5 * exp(-max(d, 0.0) * 210.0) + 0.5 * (texture(uMist, p.xz * 4.3 + 0.4).g - 0.45);
      c = mix(c, c * mix(vec3(1.0), pow(uInks[i] * 1.12, vec3(0.85)), clamp(deep * grainy, 0.0, 1.0)), m);
    }
    // Chỗ còn ướt thì bóng, bắt ánh cửa sổ.
    vec3 slick = reflect(ray, normalize(vec3((a - 0.5) * 0.10 + (texture(uMist, p.xz * 2.2).b - 0.5) * 0.22, 1.0, (fine - 0.5) * 0.06)));
    c += window(slick) * wet * 0.085;

    // Băng giấy dán bốn góc.
    for (int i = 0; i < 4; i++) {
      vec2 s = vec2(i < 2 ? -1.0 : 1.0, i % 2 == 0 ? -1.0 : 1.0), k = p.xz - s * (uPaper.xy - vec2(0.012, 0.010));
      k = mat2(0.788, 0.616, -0.616, 0.788) * vec2(k.x * s.x * s.y, k.y);
      float tape = box(k + vec2(0.0, (fract(k.x * 60.0) - 0.5) * 0.0015), vec2(0.022, 0.066));
      c = mix(c, vec3(0.76, 0.63, 0.38) * light * (0.90 + 0.10 * fine), smoothstep(px, -px, tape) * 0.86) * (1.0 - 0.22 * exp(-max(tape, 0.0) * 240.0) * step(0.0, tape));
    }
  } else {
    for (int i = 0; i < 4; i++) {
      vec2 s = vec2(i < 2 ? -1.0 : 1.0, i % 2 == 0 ? -1.0 : 1.0), k = p.xz - s * (uPaper.xy - vec2(0.012, 0.010));
      k = mat2(0.788, 0.616, -0.616, 0.788) * vec2(k.x * s.x * s.y, k.y);
      float tape = box(k, vec2(0.022, 0.066));
      c = mix(c, vec3(0.72, 0.59, 0.35) * light, smoothstep(px, -px, tape) * 0.86);
    }
  }
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const BODY_V = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aRound;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
out vec3 vAt, vNormal, vOwn;
out vec2 vRound;
flat out int vKind;
void main() {
  vec4 at = uModel * vec4(aAt, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * aNormal;
  vOwn = aAt;
  vRound = aRound;
  vKind = int(aKind + 0.5);
  gl_Position = uCamera * at;
}`;
const BODY_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal, vOwn;
in vec2 vRound;
flat in int vKind;
out vec4 color;
uniform vec3 uEye, uInk;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  if (vKind == ${INK}) n = normalize(vec3((texture(uMist, vAt.xz * 5.0).r - 0.5) * 0.05, 1.0, (texture(uMist, vAt.xz * 5.0).g - 0.5) * 0.05));
  if (vKind == ${HAIR}) n = normalize(n + 0.35 * sin(vRound.x * 240.0) * normalize(cross(n, vec3(0.3, 1.0, 0.2))));
  vec3 r = reflect(ray, n);
  float sun = sunlight(vAt, n) * dapple(vAt), fresnel = 0.04 + 0.7 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
  if (vKind == ${CLAY}) c = lit(vec3(0.80, 0.79, 0.75), n, sun) + window(r) * fresnel * 0.8;
  else if (vKind == ${INK}) c = lit(uInk * mix(0.20, 0.52, smoothstep(0.86, 0.30, length(vOwn.xz))), n, sun) + window(r) * fresnel * 1.3;
  else if (vKind == ${HAIR}) c = lit(mix(uInk * 0.8, vec3(0.16, 0.075, 0.03), smoothstep(0.035, 0.085, vOwn.y)), n, sun) + window(r) * 0.05;
  else if (vKind == ${METAL}) c = window(r) * vec3(0.72, 0.70, 0.66) * 0.55 + lit(vec3(0.34, 0.33, 0.31), n, sun);
  else c = lit(vOwn.y > 0.94 ? vec3(0.60, 0.10, 0.03) : vec3(0.80, 0.44, 0.10), n, sun) + window(r) * fresnel;
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const PaintScene: Make<PaintData> = async (canvas, data) => {
  const gl = open(canvas), wood = await picture("/fx/paint/oc-cho.webp");
  const ground = build(gl, FULL, GROUND), body = build(gl, BODY_V, BODY_F), cast = build(gl, BODY_V, CAST), full = sheet(gl), lamp = studio(gl, window.innerWidth < 700 ? 1024 : 1536);
  const walnut = texture(gl, wood, { repeat: true }), leaves = texture(gl, branches(), { repeat: true }), mist = texture(gl, clouds(), { repeat: true }), film = reel(gl, data.film(), data.poster);

  const shell: Lathe = { data: [], index: [] };
  // Chén sứ có màu; đáy ở y = 0, miệng rộng 1.
  lathe(shell, [[0.42, 0, CLAY], [0.62, 0.04, CLAY], [0.9, 0.3, CLAY], [1, 0.52, CLAY], [0.985, 0.55, CLAY], [0.94, 0.54, CLAY], [0.83, 0.3, CLAY], [0.8, 0.26]], 48, true);
  lathe(shell, [[0.86, 0.35, INK], [0, 0.35]], 48);
  const ink = shell.index.length;
  // Cây cọ: đầu lông chạm y = 0, cán dài lên trên.
  lathe(shell, [[0, 0, HAIR], [0.007, 0.012, HAIR], [0.0165, 0.045, HAIR], [0.0195, 0.075, HAIR], [0.0165, 0.115, METAL], [0.0155, 0.13, METAL], [0.0165, 0.134, METAL], [0.0155, 0.138, METAL], [0.0135, 0.205, HANDLE], [0.0165, 0.27, HANDLE], [0.0185, 0.36, HANDLE], [0.012, 0.7, HANDLE], [0.0085, 1.02, HANDLE], [0.006, 1.05, HANDLE], [0, 1.055]], 32, true);
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);

  let width = 1, height = 1, aspect = 1.6, tall = false;
  // Tờ giấy, khung vẽ, chén màu, chấm thử: xếp lại theo hình dạng màn hình.
  let paper = { x: 0.78, z: 0.5 }, area = { x: 0.4, z: 0, w: 0.236, h: 0.42 }, cups: readonly Vec3[] = [], dabs: readonly Vec3[] = [], block: readonly [x: number, z: number, w: number] = [-0.6, -0.4, 0.7];

  /** Đầu cọ đang ở đâu khi đã quét được phần `done`. */
  const head = (done: number): Vec3 => {
    const at = clamp01(done) * SWEEPS, i = Math.min(SWEEPS - 1, Math.floor(at)), t = at - i, way = i % 2 ? -1 : 1, x = (t * 2 - 1) * way * (area.w + BLEED), each = (2 * area.h) / SWEEPS;
    const turn = i + 1 < SWEEPS ? smooth(clamp01((t - 0.86) / 0.14)) * 0.5 : 0, back = i ? (1 - smooth(clamp01(t / 0.14))) * 0.5 : 0;
    return [area.x + x, 0.004, area.z - area.h + (i + 0.5 + turn - back) * each];
  };

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      aspect = width / height;
      tall = aspect < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
      if (tall) {
        const x = Math.min(0.42, aspect * 0.53), h = Math.min(0.264, (x * 0.68) / 0.5625);
        paper = { x, z: 0.5 };
        area = { x: -0.012, z: -0.5 + 0.045 + h, w: h * 0.5625, h };
        cups = [0, 1, 2].map((i) => [x * 0.77, i * 0.125 - 0.385, x * 0.17] as Vec3);
        dabs = [0, 1, 2, 3].map((i) => [-x * 0.82, i * 0.115 - 0.40, x * 0.11] as Vec3);
        block = [-x + 0.032, area.z + area.h + 0.045, x * 2 - 0.064];
      } else {
        const x = Math.min(0.86, Math.max(0.6, aspect * 0.485));
        paper = { x, z: 0.5 };
        area = { x: x - 0.34, z: 0, w: 0.42 * 0.5625, h: 0.42 };
        cups = [0, 1, 2, 3].map((i) => [0.13 + i * 0.175 - x, 0.485 + 0.012 * ((i * 7) % 3), 0.066] as Vec3);
        dabs = [0, 1, 2, 3].map((i) => [area.x - area.w - 0.115 + 0.012 * ((i * 5) % 3), i * 0.17 - 0.27, 0.042] as Vec3);
        block = [-x + 0.1, -0.33, area.x - area.w - 0.2 + x - 0.1];
      }
    },
    draw({ p, enter, tilt, time }: Frame) {
      const playing = film.run(p < 0.9 || enter > 0.2, p > 0.06 && enter > 0.5);
      const done = seg(p, BRUSH), high = 0.42, see = 2 * Math.tan(high / 2), all = Math.max(tall ? 1.16 : 1.13, (paper.x * 2 + (tall ? 0.03 : 0.1)) / aspect), deep = all / see;
      const lean = 0.17 + (1 - enter) * 0.25, eye: Vec3 = [tilt.x * 0.05, deep * Math.cos(lean), deep * Math.sin(lean) + 0.0], view = sight(eye, [0, 0, 0], high, aspect, [0, tall ? -0.045 : -0.06]);

      // Cọ nhúng vào chén, quét sáu nét, rồi nhấc đi khỏi khung.
      const dip: Vec3 = [cups[0][0], 0.03, cups[0][1]], start = head(0), end = head(1), go = ease(p, [0.045, BRUSH[0]]), leave = ease(p, [BRUSH[1] + 0.004, BRUSH[1] + 0.13]);
      const away: Vec3 = [paper.x + 0.75, 0.42, 0.75], tip = done <= 0 ? blend(dip, start, go) : done >= 1 ? blend(end, away, leave) : head(done), hop = done <= 0 ? Math.sin(Math.PI * go) * 0.14 + Math.sin(Math.PI * seg(p, [0, 0.045])) * 0.03 : Math.sin(Math.PI * Math.min(1, leave * 1.4)) * 0.05;
      const drag = done > 0 && done < 1 ? Math.cos(done * SWEEPS * Math.PI) : 0, brush = place([tip[0], tip[1] + hop, tip[2]], [0.62, 0.86 + drag * 0.16, 0], tall ? 0.8 : 1);
      const blot = INKS.map((_, i) => smooth(seg(p, [-0.02 + i * 0.012, 0.08 + i * 0.016])));

      const things = (program: Program, light: boolean) => {
        const show = (model: Float32Array, from: number, count: number, tint: Vec3) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          if (light) gl.uniform3f(program.at("uInk"), ...tint);
          solid.draw(from, count);
        };
        cups.forEach(([x, z, r], i) => show(place([x, 0, z], [0, i, 0], r), 0, ink, INKS[i]));
        if (leave < 1) show(brush, ink, shell.index.length - ink, INKS[0]);
      };
      lamp.cast(SUN, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        things(cast, false);
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uLeaves", 1, leaves);
        bind(gl, program, "uMist", 2, mist);
        gl.uniform1f(program.at("uTime"), time);
        lamp.light(program, 5);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(ground);
      bind(gl, ground, "uFilm", 0, film.texture);
      bind(gl, ground, "uWood", 3, walnut);
      gl.uniform4f(ground.at("uPaper"), paper.x, paper.z, area.x, area.z);
      gl.uniform4f(ground.at("uArea"), area.w, area.h, done > 0 ? mix(-0.01, 1.06, done) : -1, 0);
      // Độ sáng của tờ giấy giữa nắng: phim được chia cho nó để màu dưới nắng đúng y màu gốc.
      const tone = [0, 1, 2].map((i) => (SUN.color[i] * 0.8 + SUN.sky[i])) as [number, number, number];
      gl.uniform3f(ground.at("uTone"), ...tone);
      dabs.forEach(([x, z, r], i) => {
        gl.uniform4f(ground.at(`uDabs[${i}]`), x, z, r, blot[i]);
        gl.uniform3f(ground.at(`uInks[${i}]`), ...INKS[i]);
      });
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(body);
      things(body, true);

      const element = data.words();
      if (element) {
        const [x, z, w] = block, px = Math.round((w / all) * height), unit = w / px;
        if (element.offsetWidth !== px) element.style.width = `${px}px`;
        printOn(element, view.matrix, [x, 0.001, z], [unit, 0, 0], [0, 0, unit], width, height);
      }
      return playing || p < 0.99;
    },
    dispose() {
      film.dispose();
      data.words()?.removeAttribute("style");
    },
  };
};

export default PaintScene;
