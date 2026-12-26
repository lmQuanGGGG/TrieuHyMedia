import { ease, mix, seg, smooth, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet, texture, type Program } from "../gl";
import { lathe, type Lathe } from "../lathe";
import { blend, gaze, lens, place, times, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { COUNT, stop } from "./beats";

// Bàn soi phim: bảy dải phim nằm trên mặt kính sáng, mỗi dải là một chuyện. Kính lúp trượt từ dải này sang dải kia, khung hình dưới kính hiện to.
// Đơn vị đo là bề rộng một dải phim 35 mm. Mặt kính ở y = 0, dải phim chạy ra xa người xem.

export type TableData = {
  /** Bảng 8 cột 7 hàng: mỗi hàng là một dải phim, mỗi ô một khung hình. */
  sheet: string;
  /** Hai khung giữa của từng dải, bản lớn cho kính lúp. */
  frames: readonly string[];
  /** Chữ in ở mép từng dải phim. */
  marks: readonly string[];
};

const STEP = 0.543, LEAD = 0.448, LONG = 8 * STEP + 2 * LEAD, GAP = 2.7, FIRST = 1.2;
/** Hai khung mà kính lúp dừng, tính từ tâm dải ra xa. */
const NEAR = -0.5 * STEP, FAR = 0.5 * STEP;
const STRIPS = [[0.12, 0.06], [-0.24, -0.09], [0.2, 0.05], [-0.1, -0.045], [0.24, 0.1], [-0.2, -0.07], [0.1, 0.05]].map(([z, turn], i) => ({ x: FIRST + i * GAP, z, turn }));
const EDGE: readonly [number, number, number, number] = [-1.1, FIRST + 6 * GAP + 2.1, -3.15, 3.15];
const BORE = 0.545;

const COMMON = `
uniform sampler2D uSheet, uMarks;
uniform highp sampler2DArray uFrames;
uniform vec4 uStrip[${COUNT}];
uniform vec3 uLoupe;
float box(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
// Mặt kính sữa có đèn bên dưới: giữa sáng, mép dịu, lấm tấm bụi.
vec3 glow(vec2 at) {
  vec2 middle = vec2(${((EDGE[0] + EDGE[1]) / 2).toFixed(3)}, 0.0), size = vec2(${((EDGE[1] - EDGE[0]) / 2).toFixed(3)}, ${EDGE[3].toFixed(3)});
  float rim = box(at - middle, size, 0.06), tubes = 0.5 + 0.5 * cos(at.y * 4.1);
  float foot = length(at - uLoupe.xy), ring = exp(-pow((foot - 0.66) / 0.05, 2.0)) * exp(-uLoupe.z * 22.0) * 0.34 + exp(-pow(max(foot - 0.6, 0.0) / 0.3, 2.0)) * 0.10;
  return vec3(1.55, 1.52, 1.42) * (1.0 - 0.34 * exp(min(rim, 0.0) * 2.6)) * (0.965 + 0.05 * tubes) * (1.0 - ring);
}
// Ánh sáng xuyên qua một điểm của dải phim. at.x ngang phim, at.y dọc phim, foot là cỡ một điểm ảnh.
vec3 through(int which, vec2 at, float foot, vec3 under) {
  float n = (at.y - ${LEAD.toFixed(3)}) / ${STEP.toFixed(3)}, k = floor(n);
  vec2 q = vec2(at.x, (n - k - 0.5) * ${STEP.toFixed(3)}), uv = q / vec2(0.62, 0.465) + 0.5;
  vec3 c = vec3(0.0125, 0.0085, 0.0068) * (0.8 + under * 0.3);
  if (k >= 0.0 && k < 8.0) {
    vec3 image;
    if (k == 3.0 || k == 4.0) image = textureLod(uFrames, vec3(clamp(uv, 0.002, 0.998), float(which * 2) + k - 3.0), log2(max(foot * 1290.0, 1.0)) - 0.35).rgb;
    else {
      float lod = log2(max(foot * 619.0, 1.0)) - 0.3, inset = 0.0016 * exp2(max(lod, 0.0));
      vec2 cell = clamp(uv, inset, 1.0 - inset);
      image = textureLod(uSheet, vec2((k + cell.x) / 8.0, 1.0 - (float(which) + 1.0 - cell.y) / 7.0), lod).rgb;
    }
    c = mix(c, undevelop(image) * 1.04 + 0.004, smoothstep(foot, -foot, box(q, vec2(0.305, 0.2285), 0.02)));
    // Vòng khoanh bút sáp đỏ quanh khung được chọn.
    if (k == (which % 2 == 0 ? 3.0 : 4.0) || abs(k - 3.5) < 1.6) {
      vec2 o = vec2(at.x, at.y - ${LEAD.toFixed(3)} - (which % 2 == 0 ? 3.5 : 4.5) * ${STEP.toFixed(3)});
      float turn = atan(o.y, o.x), far = length(o / vec2(0.372, 0.292)) + 0.035 * sin(turn * 2.0 + float(which)) + 0.02 * sin(turn * 5.0 + 1.3);
      float wax = smoothstep(0.034 + foot * 3.0, 0.012, abs(far - 1.0)) * (0.82 + 0.18 * sin(turn * 60.0) * sin(far * 90.0));
      c = mix(c, vec3(0.62, 0.040, 0.018) * 1.05, wax * 0.93);
    }
  }
  float m = (fract(at.y / ${(STEP / 4).toFixed(5)}) - 0.5) * ${(STEP / 4).toFixed(5)};
  if (at.x < -0.449) c += vec3(1.0, 0.50, 0.09) * 0.62 * textureLod(uMarks, vec2(at.y / 1.9, (float(which) + clamp((-0.4535 - at.x) / 0.0365, 0.04, 0.96)) / 8.0), log2(max(foot * 540.0, 1.0)) - 0.5).r;
  return mix(c, under, smoothstep(foot, -foot, box(vec2(abs(at.x) - 0.402, m), vec2(0.040, 0.0282), 0.012)));
}
// Phòng tối quanh bàn: một ô đèn mềm trên trần, ánh hắt từ mặt kính ở dưới.
vec3 room(vec3 r) {
  float lamp = smoothstep(0.30, 0.22, abs(r.x / max(r.y, 0.05) - 0.35)) * smoothstep(0.62, 0.5, abs(r.z / max(r.y, 0.05) + 0.25)) * step(0.05, r.y);
  return vec3(0.010, 0.012, 0.012) + vec3(1.0, 0.93, 0.82) * 2.6 * lamp + vec3(1.5, 1.46, 1.36) * smoothstep(0.10, -0.42, r.y);
}
uniform vec4 uShade;
uniform vec2 uSize;
// Phía có chữ thì mặt kính sáng loá, che bớt đồ nằm dưới chữ.
vec3 finish(vec3 c, vec2 at) {
  float cover = uShade.z > 0.5 ? smoothstep(uShade.x, uShade.x - uShade.y, at.y) : smoothstep(uShade.x, uShade.x - uShade.y, at.x);
  c = mix(c, vec3(1.42, 1.40, 1.31), cover * uShade.w);
  vec2 v = at - 0.5;
  return develop(c * (1.0 - 0.22 * dot(v, v))) + grain(gl_FragCoord.xy) * 0.012;
}`;

const TABLE = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec2 vUv;
uniform vec3 uEye, uRight, uUp, uAhead;
uniform vec2 uShift;
out vec4 color;
${FILMIC}
${COMMON}
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
void main() {
  vec2 s = vUv * 2.0 - 1.0 + uShift;
  vec3 ray = normalize(uAhead + uRight * s.x + uUp * s.y), c = vec3(0.0045, 0.006, 0.0058);
  float far = -uEye.y / min(ray.y, -1e-4);
  vec3 p = uEye + ray * far;
  if (ray.y < 0.0 && far < 60.0) {
    vec2 middle = vec2(${((EDGE[0] + EDGE[1]) / 2).toFixed(3)}, 0.0), size = vec2(${((EDGE[1] - EDGE[0]) / 2).toFixed(3)}, ${EDGE[3].toFixed(3)});
    float rim = box(p.xz - middle, size, 0.06), foot = far * 0.0011 / max(-ray.y, 0.12);
    float wood = noise(p.xz * vec2(0.9, 14.0)) * 0.6 + noise(p.xz * vec2(3.0, 60.0)) * 0.4;
    vec3 desk = vec3(0.050, 0.029, 0.017) * (0.45 + wood) * (1.5 / (1.0 + pow(max(rim - 0.2, 0.0) * 1.15, 2.0)) + 0.05);
    desk += vec3(1.3, 1.2, 1.0) * 0.05 * exp(-max(rim - 0.2, 0.0) * 1.7) * pow(1.0 - max(-ray.y, 0.0), 3.0);
    vec3 r = reflect(ray, vec3(0, 1, 0));
    // Khung thép: khe tối sát mặt kính, vát trong bắt đèn bàn, mặt phẳng phay xước, gờ ngoài sáng mảnh.
    float brush = noise(p.xz * vec2(9.0, 150.0)) - 0.5;
    vec3 steel = vec3(0.150, 0.152, 0.146) * (0.8 + 0.5 * brush) + room(normalize(r + vec3(0.0, 0.0, 0.2 * brush))) * 0.10;
    steel = mix(steel, vec3(0.86, 0.84, 0.77), smoothstep(0.066 + foot, 0.066 - foot, rim) * 0.72);
    steel *= mix(0.10, 1.0, smoothstep(0.012 - foot, 0.012 + foot, rim));
    steel += vec3(0.30) * smoothstep(0.016 + foot, 0.0, abs(rim - 0.188));
    c = mix(c, desk, smoothstep(34.0, 7.0, far));
    c = mix(steel, c, smoothstep(0.2 - foot, 0.2 + foot, rim));
    vec3 lit = glow(p.xz);
    lit *= 1.0 - 0.10 * smoothstep(0.80, 0.98, noise(p.xz * 34.0)) * hash(floor(p.xz * 34.0)) - 0.02 * noise(p.xz * 5.0);
    c = mix(lit, c, smoothstep(-foot, foot, rim));
  }
  color = vec4(finish(c, vUv), 1.0);
}`;

const STRIP_V = `#version 300 es
layout(location = 0) in vec2 aAt;
uniform mat4 uCamera;
uniform vec4 uPlace;
uniform vec3 uCurl;
out vec3 vAt, vNormal;
out vec2 vOn;
// Dải phim vừa ra khỏi cuộn nên mép hơi vênh, thân lượn nhẹ.
float lift(vec2 at) { return 0.012 + uCurl.x * 4.0 * at.x * at.x + uCurl.y * (0.5 + 0.5 * sin(at.y * 1.7 + uCurl.z)) + 0.10 * pow(max(abs(at.y - ${(LONG / 2).toFixed(3)}) / ${(LONG / 2).toFixed(3)}, 0.0), 6.0); }
vec3 where(vec2 at) {
  float z = ${(LONG / 2).toFixed(3)} - at.y;
  return vec3(uPlace.x + at.x * uPlace.z + z * uPlace.w, lift(at), uPlace.y - at.x * uPlace.w + z * uPlace.z);
}
void main() {
  vAt = where(aAt);
  vNormal = normalize(cross(where(aAt + vec2(0.0, 0.01)) - vAt, where(aAt + vec2(0.01, 0.0)) - vAt)) * -1.0;
  if (vNormal.y < 0.0) vNormal = -vNormal;
  vOn = aAt;
  gl_Position = uCamera * vec4(vAt, 1.0);
}`;
const STRIP_F = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec3 vAt, vNormal;
in vec2 vOn;
uniform vec3 uEye;
uniform int uWhich;
out vec4 color;
${FILMIC}
${COMMON}
void main() {
  vec2 dx = dFdx(vOn), dy = dFdy(vOn);
  float a = length(dx), b = length(dy), foot = mix(min(a, b), max(a, b), 0.45);
  vec3 c = through(uWhich, vOn, foot, glow(vAt.xz)), ray = normalize(vAt - uEye), n = normalize(vNormal), r = reflect(ray, n);
  float fresnel = 0.035 + 0.6 * pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
  c += room(vec3(r.x, abs(r.y), r.z)) * fresnel * 1.3;
  color = vec4(finish(c, gl_FragCoord.xy / uSize), 1.0);
}`;

const BODY_V = `#version 300 es
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aRound;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
out vec3 vAt, vNormal, vOwn;
out vec2 vRound;
flat out int vKind;
void main() {
  vec4 p = uModel * vec4(aAt, 1.0);
  vAt = p.xyz;
  vNormal = mat3(uModel) * aNormal;
  vOwn = aAt;
  vRound = aRound;
  vKind = int(aKind + 0.5);
  gl_Position = uCamera * p;
}`;
const BLACK = 0, BRASS = 1, KNURL = 2, CLEAR = 3, GLASS = 4, TOP = 5, WAX = 6, PAPER = 7;
const BODY_F = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec3 vAt, vNormal, vOwn;
in vec2 vRound;
flat in int vKind;
uniform vec3 uEye;
out vec4 color;
${FILMIC}
${COMMON}
vec3 below(vec2 hit, float foot) {
  vec3 under = glow(hit), c = under;
  for (int i = 0; i < ${COUNT}; i++) {
    vec2 o = hit - uStrip[i].xy;
    if (abs(o.x) > 1.4) continue;
    vec2 at = vec2(o.x * uStrip[i].z - o.y * uStrip[i].w, ${(LONG / 2).toFixed(3)} - (o.x * uStrip[i].w + o.y * uStrip[i].z));
    if (abs(at.x) < 0.5 && at.y > 0.0 && at.y < ${LONG.toFixed(3)}) c = through(i, at, foot, under);
  }
  return c;
}
void main() {
  vec3 ray = normalize(vAt - uEye), n = normalize(vNormal), c;
  float alpha = 1.0;
  if (dot(n, ray) > 0.0) n = -n;
  float facing = clamp(dot(-ray, n), 0.0, 1.0), fresnel = pow(1.0 - facing, 5.0);
  vec3 r = reflect(ray, n);
  if (vKind == ${GLASS}) {
    // Thấu kính: tia đi qua mặt kính bị bẻ về giữa, nên khung hình bên dưới hiện to và cong nhẹ ở mép.
    vec2 q = vAt.xz - uLoupe.xy, slope = ray.xz / -ray.y;
    float far = length(q) / ${BORE.toFixed(3)}, foot = length(fwidth(q)) * 0.36, wall = 0.0;
    vec3 seen = vec3(0.0);
    for (int i = 0; i < 3; i++) {
      float bend = 0.40 + 0.085 * far * far + (float(i) - 1.0) * 0.006 * far * far;
      vec2 hit = q * (1.0 - bend) + slope * 0.16;
      vec3 one = below(uLoupe.xy + hit, foot);
      seen[i] = one[i];
      wall = smoothstep(0.50, 0.56, length(hit));
    }
    vec3 dome = normalize(vec3(q.x * 0.42, 1.0, q.y * 0.42)), shine = reflect(ray, dome);
    c = mix(seen, vec3(0.9, 0.88, 0.8), wall * 0.7) * (1.0 - 0.55 * smoothstep(0.86, 1.0, far));
    c += room(vec3(shine.x, abs(shine.y), shine.z)) * (0.030 + 0.5 * pow(1.0 - clamp(dot(-ray, dome), 0.0, 1.0), 5.0));
  } else if (vKind == ${CLEAR}) {
    // Chân nhựa trong: mép dày bắt sáng, giữa gần như không thấy.
    float side = pow(1.0 - facing, 2.0), streak = smoothstep(0.05, 0.0, abs(n.x * 0.8 + n.z * 0.6 - 0.62)) + 0.6 * smoothstep(0.03, 0.0, abs(n.x + 0.72)), lip = smoothstep(0.045, 0.02, vOwn.y);
    c = mix(vec3(1.36, 1.33, 1.23), vec3(0.42, 0.42, 0.39), smoothstep(0.30, 0.86, side) * 0.85 + lip * 0.35) + vec3(1.5) * streak;
    alpha = clamp(0.09 + 0.86 * smoothstep(0.12, 0.9, side) + 0.42 * streak + 0.5 * lip, 0.0, 0.95);
  } else if (vKind == ${WAX} || vKind == ${PAPER}) {
    vec3 base = vKind == ${WAX} ? vec3(0.52, 0.030, 0.016) : vec3(0.44, 0.024, 0.014);
    if (vKind == ${PAPER}) base *= 0.86 + 0.14 * smoothstep(0.02, 0.05, abs(fract(vOwn.y * 0.9 + vRound.x) - 0.5));
    c = base * (0.10 + 1.25 * smoothstep(0.55, -0.9, n.y) + 0.30 * max(n.y, 0.0)) + room(r) * (0.03 + 0.4 * fresnel);
  } else {
    vec3 tint = vKind == ${BRASS} ? vec3(0.86, 0.60, 0.27) : vec3(0.017);
    // Mặt đứng soi mặt kính sáng ở chân và phòng tối ở trên, nên tối dần lên trên; hai bên hông bắt đèn trần.
    float up = clamp((vOwn.y - 0.46) / 0.5, 0.0, 1.0), flank = pow(max(dot(n, normalize(vec3(0.75, 0.1, 0.5))), 0.0), 6.0) + 0.5 * pow(max(dot(n, normalize(vec3(-0.9, 0.1, 0.2))), 0.0), 9.0);
    c = room(r) * mix(tint, vec3(1.0), fresnel * 0.5) * (abs(n.y) < 0.4 ? mix(1.0, 0.34, up) : 1.0) + (vKind == ${BRASS} ? vec3(0.05, 0.032, 0.012) : vec3(0.0042, 0.0048, 0.0048)) + flank * (vKind == ${BRASS} ? vec3(0.5, 0.35, 0.16) : vec3(0.05, 0.048, 0.044));
    if (vKind == ${KNURL}) c *= mix(0.26, 1.25, smoothstep(-0.5, 0.7, sin(vRound.x * 6.2832 * 104.0)) * smoothstep(0.012, 0.003, fwidth(vRound.x)) + 0.4 * smoothstep(0.003, 0.012, fwidth(vRound.x)));
    if (vKind == ${TOP}) {
      float reach = (length(vOwn.xz) - 0.560) / 0.056, u = fract(0.5 + atan(vOwn.x, vOwn.z) / 6.28318) * 2.0;
      if (reach > 0.0 && reach < 1.0) c += vec3(0.78, 0.76, 0.70) * texture(uMarks, vec2(u, (7.0 + 1.0 - reach) / 8.0)).g;
    }
  }
  color = vec4(finish(c, gl_FragCoord.xy / uSize), alpha);
}`;

/** Chữ in mép phim (kênh đỏ, mỗi dải một hàng) và chữ khắc trên vành kính lúp (kênh xanh lá, hàng cuối). */
async function marks(words: readonly string[]): Promise<HTMLCanvasElement> {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  canvas.width = 1024;
  canvas.height = 8 * 32;
  if (!pen) return canvas;
  await document.fonts.load('600 22px Archivo').catch(() => undefined);
  pen.fillStyle = "#000";
  pen.fillRect(0, 0, 1024, 256);
  pen.textBaseline = "middle";
  words.forEach((word, i) => {
    // Hàng 0 nằm dưới cùng vì ảnh được lật khi đưa lên card đồ hoạ.
    const y = 256 - (i + 0.5) * 32;
    pen.font = "600 21px Archivo, sans-serif";
    pen.fillStyle = "#f00";
    pen.fillText(word, 14, y);
    pen.fillText("▸", 700, y);
    pen.fillText(`${i + 1}A`, 760, y);
  });
  pen.font = "600 24px Archivo, sans-serif";
  pen.letterSpacing = "7px";
  pen.fillStyle = "#0f0";
  pen.textAlign = "center";
  pen.fillText("TRIEU HY MEDIA", 512, 16);
  return canvas;
}

const TableScene: Make<TableData> = async (canvas, data) => {
  const gl = open(canvas), table = build(gl, FULL, TABLE), film = build(gl, STRIP_V, STRIP_F), body = build(gl, BODY_V, BODY_F), full = sheet(gl);
  const phone = Math.min(window.innerWidth, window.innerHeight) < 600;
  const [small, words] = await Promise.all([picture(phone ? data.sheet.replace(".webp", "-nhe.webp") : data.sheet), marks(data.marks)]);
  const cells = texture(gl, small), print = texture(gl, words, { repeat: true });

  // Khung lớn nạp dần: dải nào sắp tới thì tải trước, chưa có thì tạm lấy ô nhỏ trong bảng.
  const w = phone ? 480 : 800, h = w * 0.75, large = gl.createTexture(), draft = document.createElement("canvas"), pen = draft.getContext("2d");
  draft.width = w;
  draft.height = h;
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D_ARRAY, large);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 6, gl.RGBA8, w, h, COUNT * 2);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  let changed = true, dead = false;
  const put = (layer: number, source: CanvasImageSource, x = 0, y = 0, wide = w, high = h) => {
    if (!pen || dead) return;
    pen.drawImage(source, x, y, wide, high, 0, 0, w, h);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, large);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, layer, w, h, 1, gl.RGBA, gl.UNSIGNED_BYTE, draft);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    changed = true;
  };
  const cw = small.naturalWidth / 8, ch = small.naturalHeight / 7, asked = new Set<number>();
  for (let i = 0; i < COUNT * 2; i += 1) put(i, small, (3 + (i % 2)) * cw, (i >> 1) * ch, cw, ch);
  const ask = (i: number) => {
    if (i < 0 || i >= COUNT || asked.has(i)) return;
    asked.add(i);
    for (const k of [0, 1]) picture(data.frames[i * 2 + k]).then((image) => put(i * 2 + k, image, 0, 0, image.naturalWidth, image.naturalHeight)).catch(() => undefined);
  };

  const grid: number[] = [], corners: number[] = [], rows = 72, columns = 8;
  for (let j = 0; j <= rows; j += 1) for (let i = 0; i <= columns; i += 1) {
    grid.push(i / columns - 0.5, (j / rows) * LONG);
    if (i && j) {
      const at = j * (columns + 1) + i;
      corners.push(at - columns - 2, at - columns - 1, at - 1, at - 1, at - columns - 1, at);
    }
  }
  const ribbon = mesh(gl, new Float32Array(grid), new Uint16Array(corners), [2]);
  const shell: Lathe = { data: [], index: [] };
  lathe(shell, [[0.665, 0, CLEAR], [0.605, 0.5, CLEAR]], 96);
  const skirt = shell.index.length;
  lathe(shell, [
    [0.60, 0.46, BLACK], [0.655, 0.50, BLACK], [0.672, 0.53, BRASS], [0.678, 0.545, BRASS], [0.678, 0.585, BRASS], [0.668, 0.6, BLACK], [0.66, 0.61, BLACK], [0.66, 0.64, KNURL], [0.672, 0.65, KNURL], [0.672, 0.88, KNURL],
    [0.66, 0.89, BLACK], [0.655, 0.93, BLACK], [0.632, 0.965, TOP], [0.555, 0.972, BLACK], [BORE, 0.955, BLACK], [BORE, 0.90],
  ], 128);
  const ring = shell.index.length;
  lathe(shell, Array.from({ length: 9 }, (_, i) => [BORE * (1 - i / 8), 0.905 + 0.05 * Math.sin((i / 8) * Math.PI * 0.5), GLASS] as const), 96);
  const glass = shell.index.length;
  lathe(shell, [[0, -2.42, WAX], [0.03, -2.4, WAX], [0.055, -2.2, WAX], [0.06, -2.1, PAPER], [0.112, -1.98, PAPER], [0.116, -1.9, PAPER], [0.116, 2.2, PAPER], [0.105, 2.23, WAX], [0, 2.23]], 40, true);
  const solid = mesh(gl, new Float32Array(shell.data), new Uint32Array(shell.index), [3, 3, 2, 1]);

  // Kính lúp: trượt trong một dải từ khung gần ra khung xa, rồi nhấc nhẹ sang dải kế.
  const over = track([[0, 0], ...Array.from({ length: COUNT }, (_, i) => [[stop(i) - 0.036, i], [stop(i) + 0.036, i]] as const).flat()]);
  const slide = track([[0, NEAR], ...Array.from({ length: COUNT }, (_, i) => { const up = i % 2 === 0; return [[stop(i) - 0.006, up ? NEAR : FAR], [stop(i) + 0.014, up ? FAR : NEAR]] as const; }).flat()]);
  const lie = place([5.3, 0.118, 2.05], [0, 0.2, -Math.PI / 2]);
  let width = 1, height = 1;

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, at = over(p), low = Math.floor(at), step = at - low, one = STRIPS[Math.min(low, COUNT - 1)], two = STRIPS[Math.min(low + 1, COUNT - 1)];
      ask(low);
      ask(low + 1);
      // Nhìn hơi chếch nên kính đứng lùi về phía người xem một chút thì khung hình mới nằm giữa kính.
      const spot = (strip: (typeof STRIPS)[number]): Vec3 => [strip.x - Math.sin(strip.turn) * slide(p), 0, strip.z - Math.cos(strip.turn) * slide(p) + 0.075];
      const lifted = 0.12 * smooth(1 - Math.abs(step * 2 - 1)), here = blend(spot(one), spot(two), smooth(step)), loupe: Vec3 = [here[0], lifted, here[2]];
      const down = ease(p, [0.045, 0.142]), drift = p > 0.14 ? seg(p, [0.14, 1]) : 0;
      const aim: Vec3 = blend([one.x, 0, one.z], [two.x, 0, two.z], smooth(step));
      // Mở đầu đứng trong phòng tối nhìn cả bàn, rồi hạ xuống sát mặt kính.
      const eye: Vec3 = tall
        ? blend([-1.5, 4.0, 8.8], [aim[0] - 0.1, 5.4, aim[2] + 2.6], down)
        : blend([-3.5 + tilt.x * 0.3, 2.5, 7.3 + (1 - enter) * 0.4], [aim[0] - 0.42 + tilt.x * 0.24, 3.62, aim[2] + 1.92 + tilt.y * 0.12], down);
      const look: Vec3 = tall ? blend([3.2, 0, -1.2], [aim[0], 0.2, aim[2] - 0.1], down) : blend([3.6, 0.1, -1.1], [aim[0] + 0.02, 0.28, aim[2] - 0.14], down);
      const high = tall ? mix(0.66, 0.6, down) : mix(0.6, 0.58, down), shift: [number, number] = tall ? [mix(0.16, 0, down), mix(-0.42, 0.36, down)] : [mix(0.2, 0.35, down), mix(-0.36, 0.02, down) - drift * 0.02];
      const facing = gaze(eye, look), camera = times(lens(high, aspect, 0.1, 60, shift), facing), t = Math.tan(high / 2), row = (r: number, k: number): Vec3 => [facing[r] * k, facing[4 + r] * k, facing[8 + r] * k];

      const share = (program: Program) => {
        program.use();
        bind(gl, program, "uSheet", 0, cells);
        bind(gl, program, "uMarks", 1, print);
        bind(gl, program, "uFrames", 2, large, gl.TEXTURE_2D_ARRAY);
        if (changed) {
          gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
          changed = false;
        }
        STRIPS.forEach(({ x, z, turn }, i) => gl.uniform4f(program.at(`uStrip[${i}]`), x, z, Math.cos(turn), Math.sin(turn)));
        gl.uniform3f(program.at("uLoupe"), loupe[0], loupe[2], lifted);
        gl.uniform3f(program.at("uEye"), ...eye);
        gl.uniform2f(program.at("uSize"), canvas.width, canvas.height);
        gl.uniform4f(program.at("uShade"), tall ? 0.42 : 0.47, tall ? 0.13 : 0.2, Number(tall), smooth(seg(p, [0.108, 0.142])) * 0.94);
        gl.uniformMatrix4fv(program.at("uCamera"), false, camera);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(table);
      gl.uniform3f(table.at("uRight"), ...row(0, t * aspect));
      gl.uniform3f(table.at("uUp"), ...row(1, t));
      gl.uniform3f(table.at("uAhead"), ...row(2, -1));
      gl.uniform2f(table.at("uShift"), -shift[0], -shift[1]);
      full.draw();

      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(film);
      STRIPS.forEach(({ x, z, turn }, i) => {
        if (down > 0.99 && Math.abs(x - aim[0]) > 4.4) return;
        gl.uniform1i(film.at("uWhich"), i);
        gl.uniform4f(film.at("uPlace"), x, z, Math.cos(turn), Math.sin(turn));
        gl.uniform3f(film.at("uCurl"), 0.03 + 0.012 * ((i * 5) % 3), 0.035 + 0.014 * ((i * 7) % 4), i * 1.9);
        ribbon.draw();
      });
      share(body);
      gl.uniformMatrix4fv(body.at("uModel"), false, lie);
      solid.draw(glass);
      gl.uniformMatrix4fv(body.at("uModel"), false, place(loupe, [0, 0, 0]));
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.enable(gl.CULL_FACE);
      gl.depthMask(false);
      gl.cullFace(gl.FRONT);
      solid.draw(0, skirt);
      gl.disable(gl.CULL_FACE);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      solid.draw(skirt, ring - skirt);
      solid.draw(ring, glass - ring);
      gl.enable(gl.BLEND);
      gl.enable(gl.CULL_FACE);
      gl.cullFace(gl.BACK);
      solid.draw(0, skirt);
      gl.disable(gl.CULL_FACE);
      return changed || asked.size === 0;
    },
    dispose() {
      dead = true;
    },
  };
};

export default TableScene;
