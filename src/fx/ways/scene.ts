import { mix, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, plain, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { branches } from "../leaves";
import { clouds } from "../noise";
import { sight, SIGHT } from "../sight";
import { plate, slab, type Slab } from "../slab";
import { place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { STOPS, TITLE } from "./beats";

// Cây cột chỉ đường ngoài trời buổi sớm: ba tấm bảng gỗ khắc chữ, mỗi tấm quay về một hướng. Trục y dọc theo cột, đơn vị là mét.

export type WaysData = { boards: readonly { letter: string; name: string }[] };

const LONG = 1.46, HIGH = 0.25, TIP = 0.16, THICK = 0.036, TAIL = 0.27, POLE = 0.056;
/** Độ cao, hướng quay của từng bảng; `way` là mũi tên chỉ sang phải (1) hay sang trái (-1). */
const BOARDS = [{ y: 2.5, yaw: 0.36, way: 1 }, { y: 2.13, yaw: -0.62, way: -1 }, { y: 1.76, yaw: 1.18, way: 1 }] as const;
const WOOD = 0, TRUNK = 1, IRON = 2;
const SUN: Sun = { toward: [0.18, 0.86, 0.78], middle: [0, 2.1, 0], half: 1.55, deep: 5, wide: 0.032, color: [2.5, 2.16, 1.66], sky: [0.60, 0.72, 0.88], bounce: [0.30, 0.31, 0.20] };

const SHARED = `
${FILMIC}
uniform sampler2D uMist, uLeaves;
uniform float uTime, uFog;
uniform vec2 uSize;
uniform vec3 uSun;
// Màn dọc: sương sớm phủ nửa dưới, chân cột chìm vào đó và chữ nằm trên nền sáng.
vec3 finish(vec3 c) {
  float high = gl_FragCoord.y / uSize.y;
  c = mix(c, vec3(1.75, 1.66, 1.45), uFog * smoothstep(0.55, 0.40, high));
  return develop(c) + grain(gl_FragCoord.xy) * 0.006;
}
// Tán cây phía trên lọc nắng thành từng đốm rơi lên bảng.
float leaves(vec3 at) {
  vec2 p = vec2(at.x * 0.9 + at.z * 0.5, at.y - at.z * 0.8), sway = vec2(sin(uTime * 0.7), cos(uTime * 0.5)) * 0.009;
  float where = smoothstep(0.40, 0.62, textureLod(uMist, p * 0.24 + vec2(0.13, 0.42), 2.0).g);
  return 1.0 - where * clamp(textureLod(uLeaves, p * 0.62 + sway, 2.0).r * 0.8 + textureLod(uLeaves, p.yx * 0.41 + 0.2 - sway, 3.2).r * 0.55, 0.0, 0.84);
}
// Trời sớm: nhạt ở chân, xanh dần lên cao, mây mỏng đã nhoè vì ở ngoài vùng nét. Dưới cùng là rặng cây.
vec3 outside(vec3 r, float soft) {
  vec3 c = mix(vec3(1.62, 1.36, 1.00), vec3(0.300, 0.590, 0.960), smoothstep(-0.12, 0.70, r.y));
  vec2 q = r.xz / (max(r.y, 0.0) + 0.42);
  float puff = textureLod(uMist, q * 0.115 + vec2(0.23, 0.36) + uTime * 0.0006, 1.5 + soft).r * 0.62 + textureLod(uMist, q * 0.31 + 0.4, 2.0 + soft).g * 0.30 + textureLod(uMist, q * 0.8, 3.0 + soft).b * 0.08;
  c = mix(c, vec3(1.95, 1.78, 1.52), smoothstep(0.42, 0.78, puff) * 0.74);
  c += vec3(0.62, 0.46, 0.26) * pow(max(dot(r, uSun), 0.0), 7.0);
  float a = atan(r.x, -r.z), crown = -0.055 + 0.17 * textureLod(uMist, vec2(a * 0.17 + 0.1, 0.35), 3.0).r + 0.05 * textureLod(uMist, vec2(a * 0.55, 0.7), 2.5).g, green = smoothstep(crown + 0.034, crown - 0.034, r.y);
  float clump = textureLod(uMist, vec2(a * 0.7, r.y * 1.5), 3.2 + soft).r * 0.6 + textureLod(uMist, vec2(a * 1.9 + 0.3, r.y * 3.2), 3.0 + soft).g * 0.4, high = smoothstep(crown - 0.26, crown, r.y);
  vec3 trees = mix(vec3(0.050, 0.090, 0.036), vec3(0.300, 0.345, 0.120), smoothstep(0.18, 0.90, clump) * mix(0.45, 1.0, high));
  // Nắng lọt qua kẽ lá thành các đốm tròn mềm, đúng kiểu ống kính mở lớn.
  for (int k = 0; k < 2; k++) {
    vec2 cell = vec2(a, r.y) * (k == 0 ? 19.0 : 31.0) + float(k) * 0.37, id = floor(cell), on = fract(cell) - 0.5;
    float pick = fract(sin(dot(id, vec2(127.1, 311.7)) + float(k)) * 43758.5453), size = 0.20 + 0.24 * fract(pick * 71.0);
    vec2 off = (vec2(fract(pick * 13.0), fract(pick * 37.0)) - 0.5) * (1.0 - 2.0 * size);
    trees += vec3(0.95, 0.88, 0.52) * smoothstep(size, size * 0.72, length(on - off)) * step(0.78, pick) * high * mix(0.04, 0.13, fract(pick * 91.0));
  }
  return mix(c, trees, green);
}`;

const SKY = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${SHARED}
void main() {
  vec2 v = vUv - 0.5;
  color = vec4(finish(outside(sight(vUv), 0.0) * (1.0 - dot(v, v) * 0.22)), 1.0);
}`;

const THING_V = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
out vec3 vAt, vNormal, vOwn, vFlat;
out vec2 vUv;
flat out int vKind;
void main() {
  vec4 at = uModel * vec4(aAt, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * aNormal;
  vOwn = aAt;
  vFlat = aNormal;
  vUv = aUv;
  vKind = int(aKind + 0.5);
  gl_Position = uCamera * at;
}`;
const THING_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal, vOwn, vFlat;
in vec2 vUv;
flat in int vKind;
out vec4 color;
uniform sampler2D uInk;
uniform mat4 uModel;
uniform vec3 uEye;
uniform float uSeed;
${SHARED}
${STUDIO.replace("uniform vec3 uSun,", "uniform vec3")}
// Vân gỗ: vòng năm uốn quanh mắt gỗ, thớ mảnh chạy dọc, vết nứt nhỏ theo thớ. x dọc theo thớ, tính bằng mét.
vec3 timber(vec2 q, out float rise) {
  float bend = texture(uMist, vec2(q.x * 0.30, q.y * 0.8) + uSeed).r, wave = texture(uMist, vec2(q.x * 0.8, q.y * 1.7) + uSeed * 1.7).g;
  float ring = q.y * 27.0 + bend * 4.6 + wave * 0.7, line = 0.5 + 0.5 * sin(ring * 6.2832);
  float fibre = texture(uMist, vec2(q.x * 1.5, q.y * 24.0) + uSeed).r * 0.55 + texture(uMist, vec2(q.x * 4.6, q.y * 66.0) + uSeed).g * 0.45;
  float split = smoothstep(0.70, 0.80, texture(uMist, vec2(q.x * 0.9, q.y * 19.0) + uSeed * 2.3).b);
  vec3 c = mix(vec3(0.175, 0.080, 0.034), vec3(0.470, 0.262, 0.122), clamp(0.20 + 0.30 * pow(line, 1.4) + 0.70 * (fibre - 0.30), 0.0, 1.0));
  c = mix(c, c * vec3(0.80, 0.88, 0.98) + 0.035, smoothstep(0.45, 0.8, bend) * 0.5);
  rise = fibre * 0.9 + line * 0.35 - split * 1.2;
  return c * (1.0 - 0.62 * split);
}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  float sun = sunlight(vAt, n) * leaves(vAt);
  if (vKind == ${IRON}) {
    float grit = texture(uMist, vAt.xy * 9.0).r;
    n = normalize(n + (texture(uMist, vAt.yz * 14.0 + vAt.x).rgb - 0.5) * 0.22);
    float fresnel = 0.10 + 0.6 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
    c = lit(mix(vec3(0.018, 0.019, 0.020), vec3(0.060, 0.036, 0.024), smoothstep(0.55, 0.85, grit)), n, sun) + outside(reflect(ray, n), 2.5) * fresnel * 0.55 + uSunColor * pow(max(dot(reflect(ray, n), uSun), 0.0), 34.0) * 0.20 * sun;
  } else {
    bool board = vKind == ${WOOD};
    vec3 own = normalize(vFlat);
    vec2 q = board ? (abs(own.y) > 0.7 ? vOwn.xz + vec2(0.0, 0.31) : abs(own.x) > 0.7 ? vOwn.zy * 2.0 : vOwn.xy + vec2(0.0, own.z * 0.2)) : vec2(vOwn.y, vUv.x * 0.352);
    float rise, near;
    vec3 base = timber(q, rise);
    vec2 e = vec2(0.0012, 0.0);
    timber(q + e.yx, near);
    float dark = 1.0;
    vec3 side = board ? vec3(0.0, 1.0, 0.0) : vec3(-own.z, 0.0, own.x), tilt = side * (rise - near) * 0.10;
    if (board && own.z > 0.5) {
      // Chữ khắc chìm, sơn kem trong lòng rãnh: mép trên khuất nắng, mép dưới hứng nắng.
      vec2 s = vec2(${LONG}, ${HIGH}), d = vec2(0.0024, 0.0);
      float ink = texture(uInk, vUv).a, gx = texture(uInk, vUv + d.xy / s).a - texture(uInk, vUv - d.xy / s).a, gy = texture(uInk, vUv + d.yx / s).a - texture(uInk, vUv - d.yx / s).a;
      vec3 local = transpose(mat3(uModel)) * uSun;
      dark = 1.0 - 0.62 * ink * (1.0 - texture(uInk, vUv + local.xy * 0.0062 / s).a);
      float worn = smoothstep(0.62, 0.86, texture(uMist, vec2(q.x * 3.0, q.y * 21.0) + 0.3).r + 0.14 * texture(uMist, q * 7.0).g);
      base = mix(base, vec3(0.80, 0.765, 0.665) * (0.94 + 0.08 * rise), ink * (1.0 - 0.75 * worn));
      tilt = tilt * (1.0 - ink * 0.7) + vec3(gx, gy, 0.0) * 0.62;
    }
    // Cạnh bảng mòn nên sáng hơn, đầu gỗ cắt ngang hút dầu nên sẫm.
    float edge = 1.0 - max(max(abs(own.x), abs(own.y)), abs(own.z));
    if (board) base = mix(base * (abs(own.x) > 0.7 ? 0.62 : 1.0), base * 1.25 + 0.03, smoothstep(0.04, 0.25, edge));
    else base *= vec3(0.70, 0.72, 0.76);
    n = normalize(n + mat3(uModel) * tilt);
    float fresnel = 0.022 + 0.24 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
    c = lit(base, n, sun * dark) + outside(reflect(ray, n), 3.0) * fresnel * 0.55 + uSunColor * pow(max(dot(reflect(ray, n), uSun), 0.0), 22.0) * 0.035 * sun;
  }
  color = vec4(finish(c), 1.0);
}`;

// Cành lá ngay trước ống kính, nhoè hẳn, trôi ngược chiều máy nên thấy rõ chiều sâu.
const NEAR = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform float uTurn, uAspect;
${SHARED}
void main() {
  vec2 p = vec2((vUv.x - 0.5) * uAspect, vUv.y - 0.5), sway = vec2(sin(uTime * 0.6), cos(uTime * 0.45)) * 0.006;
  float corner = smoothstep(0.34, 0.80, abs(vUv.x - 0.42) * 0.72 + 0.80 * (vUv.y - 0.38));
  float leaf = textureLod(uLeaves, p * 0.40 + vec2(uTurn * 0.42, 0.12) + sway, 4.2).r * 1.5 + textureLod(uLeaves, p.yx * 0.30 + vec2(0.4, uTurn * 0.3) - sway, 4.6).r * 1.2;
  float a = smoothstep(0.16, 0.52, leaf * corner) * 0.94;
  vec3 c = mix(vec3(0.030, 0.062, 0.024), vec3(0.200, 0.275, 0.070), smoothstep(0.35, 1.0, leaf));
  a *= 1.0 - uFog * smoothstep(0.57, 0.46, vUv.y);
  color = vec4(develop(c) * a, a);
}`;

/** Chữ khắc trên một tấm bảng: tên hướng đi ở phần có mũi tên, chữ cái ở đuôi bảng bên kia cột. */
function carved(letter: string, name: string, way: number): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d"), wide = 2048, k = wide / LONG;
  canvas.width = wide;
  canvas.height = Math.round(HIGH * k);
  if (!pen) return canvas;
  const font = (size: number) => `condensed 700 ${size}px Archivo, sans-serif`, from = TAIL + POLE + 0.03, room = (LONG - from - TIP * 0.72) * k, middle = canvas.height / 2;
  pen.fillStyle = "#fff";
  pen.textAlign = "center";
  pen.textBaseline = "alphabetic";
  pen.font = font(100);
  const size = Math.min(canvas.height * 0.56, (100 * room) / pen.measureText(name).width), x = from * k + room / 2;
  pen.font = font(size);
  pen.fillText(name, way > 0 ? x : wide - x, middle + size * 0.35);
  const mark = canvas.height * 0.5, at = ((TAIL - POLE) / 2 + 0.004) * k;
  pen.font = font(mark);
  pen.fillText(letter, way > 0 ? at : wide - at, middle + mark * 0.35);
  return canvas;
}

const WaysScene: Make<WaysData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700;
  await Promise.all([document.fonts.load("condensed 700 40px Archivo"), document.fonts.ready]).catch(() => undefined);
  const sky = build(gl, FULL, SKY), thing = build(gl, THING_V, THING_F), cast = build(gl, THING_V, CAST), front = build(gl, FULL, NEAR), full = sheet(gl), lamp = studio(gl, small ? 1024 : 2048);
  const mist = texture(gl, clouds(), { repeat: true, mips: true }), shade = texture(gl, branches(), { repeat: true, mips: true }), blank = plain(gl, [0, 0, 0, 0]);
  const inks = BOARDS.map(({ way }, i) => texture(gl, carved(data.boards[i]?.letter ?? "", data.boards[i]?.name ?? "", way), { mips: true }));

  const shell: Slab & Lathe = { data: [], index: [] }, parts: number[] = [];
  const part = (add: () => void) => { add(); parts.push(shell.index.length); };
  const half = LONG / 2, tall = HIGH / 2, right = [[-half, -tall], [half - TIP, -tall], [half, 0], [half - TIP, tall], [-half, tall]] as const;
  part(() => plate(shell, right, LONG, HIGH, THICK, 0.008, 0.005, WOOD));
  part(() => plate(shell, right.map(([x, y]) => [-x, y] as const).toReversed(), LONG, HIGH, THICK, 0.008, 0.005, WOOD));
  part(() => lathe(shell, [[POLE * 1.2, -3.2, TRUNK], [POLE, 2.92, TRUNK], [POLE * 0.9, 2.955, TRUNK], [POLE * 0.5, 2.985, TRUNK], [0, 2.995]], 48, true));
  part(() => slab(shell, 0.044, HIGH + 0.012, 0.006, 0.006, 0.002, IRON, 3));
  part(() => lathe(shell, [[0.0135, 0, IRON], [0.0135, 0.003, IRON], [0.0105, 0.0085, IRON], [0.005, 0.0108, IRON], [0, 0.0112]], 20, true));
  part(() => lathe(shell, [[POLE + 0.0035, -0.022, IRON], [POLE + 0.0065, -0.02, IRON], [POLE + 0.0065, 0.02, IRON], [POLE + 0.0035, 0.022, IRON]], 40));
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);
  const [RIGHT_N, LEFT_N, POLE_N, STRAP_N, BOLT_N, RING_N] = [0, 1, 2, 3, 4, 5];

  // Mọi thứ đứng yên, chỉ máy đi: tính sẵn chỗ đặt một lần.
  const things: { part: number; model: Mat4; ink: WebGLTexture | null; seed: number }[] = [{ part: POLE_N, model: place([0, 0, 0]), ink: blank, seed: 0.37 }];
  BOARDS.forEach(({ y, yaw, way }, i) => {
    const at = place([0, y, 0], [0, yaw, 0]), face = POLE + 0.002;
    things.push({ part: way > 0 ? RIGHT_N : LEFT_N, model: times(at, place([way * (LONG / 2 - TAIL), 0, face + THICK / 2])), ink: inks[i], seed: 0.17 + i * 0.29 });
    things.push({ part: STRAP_N, model: times(at, place([0, 0, face + THICK + 0.003])), ink: blank, seed: 0 });
    for (const dy of [-1, 1]) things.push({ part: BOLT_N, model: times(at, place([0, dy * (HIGH / 2 - 0.035), face + THICK + 0.006], [Math.PI / 2, 0, 0])), ink: blank, seed: 0 });
    for (const dy of [-1, 1]) things.push({ part: RING_N, model: times(at, place([0, dy * 0.075, 0])), ink: blank, seed: 0 });
  });

  let width = 1, height = 1, upright = false;
  const hold = STOPS.flatMap(([from, to], i) => [[from, i + 1], [Math.min(1, to), i + 1]] as const), stop = track([[0, 0], [TITLE[1] - 0.04, 0], ...hold]);
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      upright = width / height < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt, time }: Frame) {
      const aspect = width / height, open3 = upright ? 0.62 : 0.5, slope = Math.tan(open3 / 2);
      // Khoảng cách vừa đủ để vật rộng `wide` chiếm đúng phần `share` của bề ngang khung.
      const away = (wide: number, share: number) => wide / (2 * slope * aspect * share);
      const views = [
        { turn: 0.02, high: upright ? -0.34 : -0.20, look: [0, upright ? 2.02 : 2.06, 0] as Vec3, far: Math.max(away(2.5, upright ? 0.98 : 0.60), 1.55 / (2 * slope * 0.72)), side: upright ? 0 : 0.36, up: upright ? 0.24 : 0.02 },
        ...BOARDS.map(({ y, yaw, way }) => {
          const reach = way * (LONG / 2 - TAIL), look: Vec3 = [Math.cos(yaw) * reach + Math.sin(yaw) * POLE, y, -Math.sin(yaw) * reach + Math.cos(yaw) * POLE];
          return { turn: yaw - way * 0.30, high: upright ? -0.36 : -0.24, look, far: away(LONG, upright ? 0.90 : 0.545), side: upright ? 0 : 0.40, up: upright ? 0.30 : 0.06 };
        }),
      ];
      const at = Math.min(stop(p), views.length - 1), i = Math.min(Math.floor(at), views.length - 2), t = at - i, a = views[i], b = views[i + 1], slide = p * 0.5;
      const between = (from: number, to: number) => mix(from, to, t), swell = Math.sin(Math.PI * t);
      const look: Vec3 = [between(a.look[0], b.look[0]), between(a.look[1], b.look[1]) - (1 - enter) * 0.12, between(a.look[2], b.look[2])];
      const turn = between(a.turn, b.turn) + tilt.x * 0.05 + (slide - 0.25) * 0.06, high = between(a.high, b.high) - tilt.y * 0.03, far = between(a.far, b.far) * (1 + swell * 0.16);
      const eye: Vec3 = [look[0] + Math.sin(turn) * Math.cos(high) * far, look[1] + Math.sin(high) * far, look[2] + Math.cos(turn) * Math.cos(high) * far];
      const view = sight(eye, look, open3, aspect, [between(a.side, b.side), between(a.up, b.up)], 0.05, 30);

      gl.disable(gl.CULL_FACE);
      gl.disable(gl.BLEND);
      const paint = (program: Program, light: boolean) => {
        for (const { part: n, model, ink, seed } of things) {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          if (light) {
            bind(gl, program, "uInk", 0, ink);
            gl.uniform1f(program.at("uSeed"), seed);
          }
          solid.draw(n ? parts[n - 1] : 0, parts[n] - (n ? parts[n - 1] : 0));
        }
      };
      lamp.cast(SUN, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        paint(cast, false);
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        bind(gl, program, "uLeaves", 3, shade);
        gl.uniform1f(program.at("uTime"), time);
        gl.uniform1f(program.at("uFog"), upright ? 1 : 0);
        gl.uniform2f(program.at("uSize"), canvas.width, canvas.height);
        lamp.light(program, 5);
      };
      gl.disable(gl.DEPTH_TEST);
      share(sky);
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(thing);
      paint(thing, true);
      gl.disable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      share(front);
      gl.uniform1f(front.at("uTurn"), turn);
      gl.uniform1f(front.at("uAspect"), aspect);
      full.draw();
      gl.disable(gl.BLEND);
      return true;
    },
    dispose() {
      gl.getExtension("WEBGL_lose_context")?.loseContext();
    },
  };
};

export default WaysScene;
