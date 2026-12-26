import { clamp01, mix, smooth } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, plain, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import { slab, type Slab } from "../slab";
import { cross, minus, place, plus, times, unit, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { COUNT, hit } from "./beats";

// Mặt trống lân nhìn từ trên xuống. Mỗi tiếng dùi là một lần giấy màu nhảy khỏi mặt da, tấm ảnh cũ bật đi, tấm mới rơi xuống nảy nhẹ rồi nằm yên.
// Mặt da là y = 0, tâm trống ở gốc, bán kính mặt da là 1,2.

export type DrumData = {
  /** Các khối chữ xếp chồng nhau, in trên mặt da. */
  words: () => HTMLElement | null;
  photos: readonly string[];
};

const R = 1.2, SKIN = 0, LACQUER = 1, GOLD = 2, STICK = 3, CARD = 4, PIECES = 340;
const SUN: Sun = { toward: [-0.5, 1, -0.42], middle: [0, 0, 0], half: 1.9, deep: 5, wide: 0.075, color: [1.55, 1.42, 1.18], sky: [0.42, 0.45, 0.50], bounce: [0.22, 0.17, 0.12] };

const SHARED = `
${FILMIC}
uniform sampler2D uMist;
// Bầu trời và giàn gỗ phản lên đinh đồng, sơn đỏ.
vec3 around(vec3 r) {
  float up = clamp(r.y * 0.5 + 0.5, 0.0, 1.0), beam = smoothstep(0.35, 0.6, sin(r.x * 9.0 + r.z * 3.0));
  return mix(vec3(0.10, 0.07, 0.045), vec3(0.75, 0.82, 0.92), smoothstep(0.45, 0.95, up)) * (0.55 + 0.45 * beam) + vec3(5.0, 4.4, 3.4) * pow(max(dot(r, normalize(vec3(-0.5, 1.0, -0.42))), 0.0), 60.0);
}`;

const FLOOR = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${SHARED}
${STUDIO}
void main() {
  vec3 ray = sight(vUv), at = uEye + ray * ((-1.15 - uEye.y) / min(ray.y, -1e-4));
  float plank = at.z / 0.21, row = floor(plank), gap = smoothstep(0.0, 0.05, min(fract(plank), 1.0 - fract(plank)));
  float grainy = texture(uMist, vec2(at.x * 0.35 + row * 0.37, at.z * 4.0)).r, tone = fract(sin(row * 91.7) * 4375.5);
  vec3 base = mix(vec3(0.135, 0.075, 0.045), vec3(0.205, 0.120, 0.075), tone) * (0.6 + 0.8 * grainy) * mix(0.25, 1.0, gap);
  vec3 c = lit(base, vec3(0.0, 1.0, 0.0), sunlight(at, vec3(0.0, 1.0, 0.0))) * smoothstep(1.0, 2.1, length(at.xz) + 0.15);
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.007, 1.0);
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
uniform sampler2D uShot;
uniform vec3 uEye;
uniform vec4 uBeat;
uniform vec2 uCard;
${SHARED}
${STUDIO}
float box(vec2 q, vec2 b, float r) { vec2 d = abs(q) - b + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  if (vKind == ${SKIN}) {
    // Mặt da: vàng nâu, loang theo thớ, giữa sẫm hơn vì bị gõ nhiều; tiếng trống lan thành gợn từ chỗ dùi chạm.
    float r = length(vAt.xz), a = texture(uMist, vAt.xz * 0.42).r, b = texture(uMist, vAt.xz * 1.7 + 0.3).g, pore = texture(uMist, vAt.xz * 7.0).b;
    vec2 to = vAt.xz - uBeat.xy;
    float d = length(to), wave = sin(d * 30.0 - uBeat.z * 46.0) * uBeat.w * exp(-d * 1.1) * smoothstep(0.0, 0.06, d);
    n = normalize(n + vec3(to.x, 0.0, to.y) / max(d, 0.02) * wave * 0.42);
    vec3 hide = mix(vec3(0.360, 0.238, 0.132), vec3(0.500, 0.365, 0.225), smoothstep(0.22, 0.78, a)) * (0.90 + 0.20 * b) * (0.95 + 0.10 * pore);
    hide *= mix(0.90, 1.0, smoothstep(0.0, 0.5, r)) * (1.0 - 0.34 * smoothstep(0.93, 1.0, r / ${R}));
    c = lit(hide, n, sunlight(vAt, vNormal)) + around(reflect(ray, n)) * 0.018;
  } else if (vKind == ${CARD}) {
    vec3 stock = vec3(0.86, 0.85, 0.815);
    c = lit(stock, n, sunlight(vAt, n));
    if (vOwn.z > 0.6) {
      vec2 q = (vUv - 0.5) * uCard, half2 = uCard * 0.5 - 0.022;
      float edge = box(q, half2, 0.002), px = fwidth(edge), light = clamp(dot(lit(vec3(1.0), n, sunlight(vAt, n)), vec3(0.33)), 0.0, 2.4);
      c = mix(c, undevelop(texture(uShot, q / half2 * 0.5 + 0.5).rgb) * mix(0.55, 1.10, smoothstep(0.3, 1.45, light)), smoothstep(px, -px, edge));
    }
  } else {
    vec3 base = vec3(0.42, 0.020, 0.016), shine = vec3(0.05);
    if (vKind == ${GOLD}) { base = vec3(0.30, 0.17, 0.045); shine = vec3(0.95, 0.66, 0.28); }
    if (vKind == ${STICK}) { base = mix(vec3(0.36, 0.022, 0.016), vec3(0.62, 0.43, 0.24), smoothstep(0.24, 0.23, vUv.y)) * (0.8 + 0.4 * texture(uMist, vec2(vUv.x * 0.3, vUv.y * 5.0)).r); shine = vec3(0.045); }
    float fresnel = pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
    c = lit(base, n, sunlight(vAt, n)) + around(reflect(ray, n)) * (shine + (1.0 - shine) * fresnel * 0.6);
  }
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

// Giấy màu: mỗi mảnh có chỗ nằm riêng sau từng tiếng trống, giữa hai chỗ là một cú nhảy vòng cung, vừa bay vừa xoay.
const BITS_V = `#version 300 es
precision highp float;
layout(location = 0) in vec2 aCorner;
layout(location = 1) in float aId;
uniform mat4 uCamera;
uniform float uHit, uPhase, uFinal;
uniform vec4 uKeep;
out vec3 vAt, vNormal;
flat out vec3 vTint;
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 spot(float k) {
  // Chừa chỗ cho chữ: mảnh nào rơi vào đó thì gieo lại chỗ khác.
  vec2 p;
  for (int i = 0; i < 5; i++) {
    float s = k + float(i) * 37.0, a = hash(vec2(aId, s)) * 6.28318, r = sqrt(hash(vec2(aId + 77.0, s))) * ${(R * 0.965).toFixed(4)};
    p = vec2(cos(a), sin(a)) * r;
    if (any(greaterThan(abs(p - uKeep.xy), uKeep.zw))) break;
  }
  return vec3(p.x, 0.004 + aId * 0.00001, p.y);
}
void main() {
  float wait = hash(vec2(aId, uHit + 3.0)) * 0.10, last = 0.42 + 0.34 * hash(vec2(aId, uHit + 5.0)), t = clamp((uPhase - wait * 0.3) / last, 0.0, 1.0);
  vec3 a = spot(uHit), b = spot(uHit + 1.0), p = mix(a, b, t);
  float jump = 0.16 + 0.95 * pow(hash(vec2(aId, uHit + 7.0)), 1.6);
  p.y += 4.0 * jump * t * (1.0 - t);
  float spin = hash(vec2(aId, 1.0)) * 6.28 + t * (9.0 + 12.0 * hash(vec2(aId, 2.0))), roll = t * (1.0 - t) * 4.0 * (4.0 + 9.0 * hash(vec2(aId, 4.0)));
  vec2 size = vec2(0.011 + 0.011 * hash(vec2(aId, 11.0)), 0.007 + 0.005 * hash(vec2(aId, 12.0))), q = aCorner * size;
  vec3 u = vec3(cos(spin), 0.0, sin(spin)), v = vec3(-sin(spin) * cos(roll), sin(roll), cos(spin) * cos(roll));
  vAt = p + u * q.x + v * q.y;
  vNormal = normalize(cross(v, u));
  float pick = hash(vec2(aId, 21.0));
  vTint = pick < 0.34 ? vec3(0.80, 0.50, 0.06) : pick < 0.62 ? vec3(0.56, 0.030, 0.026) : pick < 0.80 ? vec3(0.85, 0.83, 0.78) : pick < 0.92 ? vec3(0.80, 0.20, 0.26) : vec3(0.04, 0.24, 0.21);
  gl_Position = uCamera * vec4(vAt, 1.0);
}`;
const BITS_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
flat in vec3 vTint;
out vec4 color;
uniform vec3 uEye;
${FILMIC}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal);
  if (dot(n, uEye - vAt) < 0.0) n = -n;
  color = vec4(develop(lit(vTint, n, sunlight(vAt, n))) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

/** Chỗ mười tấm ảnh nằm khi trống dứt, quanh khối chữ cuối. */
const FAN_WIDE: readonly (readonly [number, number, number])[] = [[0.16, -0.42, -0.18], [0.50, -0.50, 0.10], [0.86, -0.40, -0.10], [0.24, 0.10, 0.13], [0.60, 0.02, -0.12], [0.95, 0.12, 0.16], [0.08, 0.52, -0.10], [0.42, 0.50, 0.07], [0.76, 0.54, -0.14], [0.28, -0.10, -0.06]];
const FAN_TALL: readonly (readonly [number, number, number])[] = [[-0.36, -0.94, -0.12], [-0.02, -1.0, 0.08], [0.34, -0.92, -0.06], [-0.40, -0.52, 0.12], [-0.10, -0.58, -0.10], [0.22, -0.50, 0.14], [0.46, -0.56, -0.08], [-0.26, -0.16, -0.14], [0.08, -0.14, 0.08], [0.40, -0.18, 0.05]];

const DrumScene: Make<DrumData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700;
  const floor = build(gl, FULL, FLOOR), thing = build(gl, THING_V, THING_F), thingCast = build(gl, THING_V, CAST), bits = build(gl, BITS_V, BITS_F), bitsCast = build(gl, BITS_V, CAST);
  const full = sheet(gl), lamp = studio(gl, small ? 1024 : 2048), mist = texture(gl, clouds(), { repeat: true }), shots = data.photos.map(() => plain(gl, [150, 120, 84]));
  let dead = false, asked = false, loading = 1;

  const shell: Slab & Lathe = { data: [], index: [] }, parts: number[] = [];
  const part = (add: () => void) => { add(); parts.push(shell.index.length); };
  part(() => lathe(shell, [[R + 0.02, -1.15, LACQUER], [R + 0.2, -0.6, LACQUER], [R + 0.2, -0.22, LACQUER], [R + 0.165, -0.07, LACQUER], [R + 0.14, -0.044, LACQUER], [R + 0.06, -0.038, LACQUER], [R + 0.038, -0.036, SKIN], [R + 0.032, -0.014, SKIN], [R + 0.012, 0, SKIN], [R * 0.5, 0, SKIN], [0, 0]], 128, true));
  // Hai hàng đinh đồng quanh vành trống.
  part(() => {
    for (const [count, r, y, size, turn] of [[88, R - 0.03, -0.002, 0.0185, 0], [66, R + 0.1, -0.044, 0.0235, 0.5]] as const) for (let i = 0; i < count; i += 1) {
      const from = shell.data.length, a = ((i + turn) / count) * Math.PI * 2;
      lathe(shell, [[size, 0, GOLD], [size * 0.94, size * 0.34, GOLD], [size * 0.7, size * 0.62, GOLD], [size * 0.34, size * 0.8, GOLD], [0, size * 0.84]], 12, true);
      for (let k = from; k < shell.data.length; k += 9) {
        shell.data[k] += Math.cos(a) * r;
        shell.data[k + 1] += y;
        shell.data[k + 2] += Math.sin(a) * r;
      }
    }
  });
  part(() => lathe(shell, [[0, 0, STICK], [0.016, 0.004, STICK], [0.026, 0.018, STICK], [0.028, 0.04, STICK], [0.022, 0.075, STICK], [0.0205, 0.2, STICK], [0.027, 0.9, STICK], [0.031, 1.4, STICK], [0, 1.41]], 24, true));
  const CARD_W = 0.735, CARD_H = 1.27;
  part(() => slab(shell, CARD_W, CARD_H, 0.0085, 0.006, 0.002, CARD, 2));
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);
  const flakes: number[] = [], order: number[] = [];
  for (let i = 0; i < (small ? 220 : PIECES); i += 1) {
    flakes.push(-1, -1, i, 1, -1, i, 1, 1, i, -1, 1, i);
    order.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
  }
  const confetti = mesh(gl, new Float32Array(flakes), new Uint32Array(order), [2, 1]);

  let width = 1, height = 1, tall = false;
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      tall = width / height < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt }: Frame) {
      if (!asked && enter > 0.1) {
        asked = true;
        void Promise.all(data.photos.map((src, i) => picture(src).then((image) => { if (!dead) texture(gl, image, {}, shots[i]); }).catch(() => undefined))).then(() => { loading = 0; });
      }
      const aspect = width / height, high = 0.5, all = tall ? 1.12 / aspect : Math.max(1.66, 2.5 / aspect), wide = all * aspect, deep = all / 2 / Math.tan(high / 2), lean = (tall ? 0.3 : 0.22) + (1 - enter) * 0.25;
      const step = hit(1) - hit(0), beat = Math.min(COUNT, Math.floor((p - hit(0)) / step)), since = p - hit(beat), phase = beat < 0 ? 1 : since / (beat === COUNT ? 1 - hit(COUNT) : step), shake = beat < 0 ? 0 : Math.exp(-phase * 9);
      const look: Vec3 = tall ? [0, 0, 0.02] : [0, 0, -0.02], eye: Vec3 = [look[0] + tilt.x * 0.14, look[1] + deep * Math.cos(lean) - shake * 0.03, look[2] + deep * Math.sin(lean) + tilt.y * 0.08], view = sight(eye, look, high, aspect);

      // Dùi trống: hai tay thay nhau, nhấc lên trước rồi giáng xuống đúng mốc.
      const tips: readonly Vec3[] = tall ? [[0.30, 0, 0.34], [-0.28, 0, 0.30]] : [[-0.045, 0, 0.42], [0.0, 0, 0.36]], hands: readonly Vec3[] = tall ? [[1.7, 0.35, 0.62], [-1.7, 0.35, 0.56]] : [[-0.42, 0.42, 1.75], [0.34, 0.42, 1.75]];
      const stick = (side: number): Mat4 => {
        // Lần gõ gần nhất và sắp tới của tay này.
        const turn = (p - hit(0)) / step, next = Math.max(side, Math.ceil((turn - side) / 2 - 1e-6) * 2 + side), before = next - 2;
        const down = next <= COUNT ? smooth(clamp01((turn - (next - 0.36)) / 0.36)) ** 2 : 0, up = before >= 0 ? 1 - smooth(clamp01((turn - before) / 0.34)) : 0, lift = 1 - Math.max(down, up);
        // Hết lượt thì rút hẳn ra khỏi khung.
        const away = (before >= 0 ? smooth(clamp01((turn - before - 0.4) / 0.4)) : 1) * (next <= COUNT ? smooth(clamp01((next - turn - 0.5) / 0.4)) : 1);
        const tip = tips[side], hand = hands[side], at = plus([tip[0], tip[1] + lift * 0.62, tip[2]], minus(hand, tip), away * 0.95), along = unit(minus(hand, plus(tip, [0, 1, 0], lift * 0.62))), across = unit(cross([0, 1, 0], along)), deep3 = cross(across, along);
        return new Float32Array([...across, 0, ...along, 0, ...deep3, 0, ...at, 1]);
      };
      // Tấm ảnh thứ i ở tiến độ này; null khi chưa rơi vào hoặc đã bay khỏi khung.
      const spot: Vec3 = tall ? [0, 0, -0.40] : [0.56, 0, 0], size = tall ? 0.94 : Math.min(1, (all * 0.9) / CARD_H);
      const card = (i: number): Mat4 | null => {
        if (beat < i) return null;
        const u = (p - hit(i)) / step, flat = (at: Vec3, turn: number, tip: number, k: number) => times(place(at, [-Math.PI / 2, 0, 0]), place([0, 0, 0], [tip, tip * 0.4, turn], [k, k, 1]));
        const lie = ((i * 37) % 7 - 3) * 0.012, side = i % 2 ? 1 : -1;
        if (beat === COUNT) {
          const from = i === COUNT - 1 ? 0 : 1, t = clamp01((phase - 0.02 - i * 0.028) / 0.42), [fx, fz, turn] = (tall ? FAN_TALL : FAN_WIDE)[i], k = tall ? 0.36 : 0.44;
          if (t <= 0) return from ? null : flat([spot[0], 0.008, spot[2]], lie, 0, size);
          const drop = from ? 1.9 * (1 - t) * (1 - t) : 1.5 * 4 * t * (1 - t);
          return flat([from ? fx : mix(spot[0], fx, t), 0.008 + i * 0.0035 + drop, from ? fz : mix(spot[2], fz, t)], turn + (1 - t) * side * 1.6, (1 - t) * t * 2.2 * side, from ? k : mix(size, k, smooth(t)));
        }
        if (beat > i + 1) return null;
        if (beat === i + 1) {
          // Bị tiếng trống sau hất đi, bay về phía máy quay rồi ra khỏi khung.
          const t = phase / 0.42;
          return t >= 1 ? null : flat([spot[0] + side * t * t * (tall ? 1.6 : 2.3), 0.008 + t * 2.7 - t * t * 0.55, spot[2] - t * 0.5], lie + side * t * 1.3, t * 1.5, size);
        }
        const fall = clamp01((u - 0.03) / 0.31), after = clamp01((u - 0.34) / 0.17), y = fall < 1 ? 1.75 * (1 - fall * fall) : 0.07 * 4 * after * (1 - after);
        return u < 0.03 ? null : flat([spot[0], 0.008 + y, spot[2]], lie + (1 - fall) * side * -0.55 + (fall === 1 ? 0.012 * side * Math.sin(after * Math.PI) : 0), (1 - fall) * 0.5 * side, size);
      };
      const cards = data.photos.map((_, i) => [i, card(i)] as const).filter((one): one is readonly [number, Mat4] => one[1] !== null);

      const things = (program: Program, light: boolean) => {
        const show = (model: Mat4, i: number) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          solid.draw(i ? parts[i - 1] : 0, parts[i] - (i ? parts[i - 1] : 0));
        };
        show(place([0, 0, 0]), 0);
        if (light) show(place([0, 0, 0]), 1);
        show(stick(0), 2);
        show(stick(1), 2);
        for (const [i, model] of cards) {
          if (light) bind(gl, program, "uShot", 0, shots[i]);
          show(model, 3);
        }
      };
      const scatter = (program: Program) => {
        gl.uniform1f(program.at("uHit"), beat);
        gl.uniform1f(program.at("uPhase"), beat === COUNT ? phase * 0.9 : phase);
        gl.uniform4f(program.at("uKeep"), ...(tall ? (beat < 0 ? [0, 0.52, 0.6, 0.48] : [0, 0.62, 0.6, 0.38]) : [-0.62, 0.02, 0.52, 0.42]) as [number, number, number, number]);
        confetti.draw();
      };
      gl.disable(gl.CULL_FACE);
      lamp.cast(SUN, (matrix) => {
        for (const [program, paint] of [[thingCast, () => things(thingCast, false)], [bitsCast, () => scatter(bitsCast)]] as const) {
          program.use();
          gl.uniformMatrix4fv(program.at("uCamera"), false, matrix);
          paint();
        }
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        lamp.light(program, 5);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(floor);
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(thing);
      const tip = tips[Math.max(0, beat) % 2];
      gl.uniform4f(thing.at("uBeat"), tip[0], tip[2], phase, shake);
      gl.uniform2f(thing.at("uCard"), CARD_W, CARD_H);
      things(thing, true);
      share(bits);
      scatter(bits);

      const element = data.words();
      if (element) {
        const span = tall ? 1.0 : 0.86, left = tall ? -0.5 : Math.max(-1.06, -wide / 2 + wide * 0.05), top = tall ? 0.30 : -0.5, deepness = tall ? 0.62 : 1.0, px = Math.round((span / all) * height), unit = span / px, rows = Math.round(deepness / unit);
        if (element.offsetWidth !== px) element.style.width = `${px}px`;
        if (element.offsetHeight !== rows) element.style.height = `${rows}px`;
        printOn(element, view.matrix, [left, 0.002, top], [unit, 0, 0], [0, 0, unit], width, height);
      }
      return loading > 0;
    },
    dispose() {
      dead = true;
      data.words()?.removeAttribute("style");
    },
  };
};

export default DrumScene;
