import { ease, mix, seg, smooth, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, plain, sheet, texture } from "../gl";
import { gaze, lens, place, times } from "../space";
import type { Frame, Make } from "../stage";

// Ống kính mở cảnh. Ống kính máy quay nằm trước căn phòng thật đã mờ đi; cuộn thì nó quay mặt lại, ta tiến sát vào mặt kính,
// lá khẩu xoay mở và bên trong là ảnh thật, từ mờ tới nét. Cuối cùng tấm ảnh thu lại thành một khung trên trang giấy.
// Vỏ ống kính là khối tiện quanh trục z (mặt trước ở z = 0, bán kính vòng trước là 1). Kính và kim loại soi lại chính căn phòng thật.

export type LensData = {
  /** Căn phòng thật, nét: để kính và kim loại soi lại. */
  room: string;
  /** Cũng căn phòng đó đã xoá phông: làm nền phía sau. */
  back: string;
  /** Ảnh hiện ra sau lá khẩu, và điểm phải giữ trong khung khi cắt (0..1, gốc trên trái). */
  photo: string;
  hold: readonly [number, number];
  /** Chữ khắc trên vòng trước. */
  engraved: string;
  font: string;
  /** Khung ảnh lúc cuối nằm ở đâu, tính theo phần của màn hình: trái, trên, rộng, cao. */
  frame: (width: number, height: number) => readonly [number, number, number, number];
  paper: readonly [number, number, number];
};

const DEEP = -0.7, BORE = 0.545, BLADES = 11, ARC = 0.62;
const SATIN = 0, GLOSS = 1, BAFFLE = 2, STEEL = 3, CLAY = 4, RUBBER = 5, FRONT = 6, STOPS = 7, SCALE = 8, IRIS = 9, INDEX = 10;

// ---- khối
type Shape = { data: number[]; index: number[] };
/** Mỗi đỉnh: vị trí 3, pháp tuyến 3, uv 2, vật liệu, cụm xoay (0 đứng yên, 1 vòng nét, 2 vòng khẩu). */
const point = (shape: Shape, ...values: number[]) => shape.data.push(...values) / 10 - 1;
const quad = ({ index }: Shape, a: number, b: number, c: number, d: number) => index.push(a, b, c, a, c, d);

type Ring = readonly [r: number, z: number, material?: number, part?: number];
/** Tiện một đường gấp khúc quanh trục z, đi từ trong lòng ống ra mặt trước rồi vòng về sau. Mỗi đoạn một dải riêng nên gờ cạnh luôn sắc. */
function turn(shape: Shape, path: readonly Ring[], around: number) {
  for (let i = 0; i + 1 < path.length; i += 1) {
    const [r0, z0, material = SATIN, part = 0] = path[i], [r1, z1] = path[i + 1];
    const size = Math.hypot(r1 - r0, z1 - z0) || 1, nr = (z0 - z1) / size, nz = (r1 - r0) / size;
    let before = -1;
    for (let k = 0; k <= around; k += 1) {
      const angle = (k / around) * 2 * Math.PI, c = Math.cos(angle), s = Math.sin(angle), u = k / around;
      const a = point(shape, r0 * c, r0 * s, z0, nr * c, nr * s, nz, u, 0, material, part);
      point(shape, r1 * c, r1 * s, z1, nr * c, nr * s, nz, u, 1, material, part);
      if (k > 0) quad(shape, before, a, a + 1, before + 1);
      before = a;
    }
  }
}

/** Vành răng của vòng chỉnh nét, vòng khẩu. */
function gear(shape: Shape, r: number, high: number, z0: number, z1: number, teeth: number, part: number) {
  const step = (2 * Math.PI) / teeth, stops = [[0, 0], [0.2, 1], [0.52, 1], [0.72, 0], [1, 0]] as const;
  for (let i = 0; i < teeth; i += 1) for (let k = 0; k < 4; k += 1) {
    const [ta, ha] = stops[k], [tb, hb] = stops[k + 1], a0 = (i + ta) * step, a1 = (i + tb) * step, ra = r + ha * high, rb = r + hb * high;
    const xa = Math.cos(a0) * ra, ya = Math.sin(a0) * ra, xb = Math.cos(a1) * rb, yb = Math.sin(a1) * rb;
    const size = Math.hypot(xb - xa, yb - ya) || 1, nx = (yb - ya) / size, ny = (xa - xb) / size, lit = 0.55 + 0.45 * Math.max(ha, hb);
    const p = [[xa, ya, z0, ha], [xb, yb, z0, hb], [xb, yb, z1, hb], [xa, ya, z1, ha]].map(([x, y, z, h]) => point(shape, x, y, z, nx, ny, 0, 0, Math.min(lit, 0.4 + 0.6 * h), RUBBER, part));
    quad(shape, p[0], p[1], p[2], p[3]);
    const inner = r - 0.02;
    for (const [z, way] of [[z0, 1], [z1, -1]] as const) {
      const cap = [[Math.cos(a0) * inner, Math.sin(a0) * inner], [xa, ya], [xb, yb], [Math.cos(a1) * inner, Math.sin(a1) * inner]].map(([x, y]) => point(shape, x, y, z, 0, 0, way, 0, 0.8, RUBBER, part));
      quad(shape, cap[0], cap[1], cap[2], cap[3]);
    }
  }
}

function barrel(around: number) {
  const shape: Shape = { data: [], index: [] };
  turn(shape, [
    [BORE, DEEP, BAFFLE], [0.6, -0.52, BAFFLE], [0.69, -0.36, BAFFLE], [0.765, -0.16, BAFFLE], [0.765, -0.105, GLOSS], [0.8, -0.1, GLOSS], [0.806, -0.108, BAFFLE],
    [0.888, -0.01, GLOSS], [0.898, 0, FRONT], [0.985, 0, GLOSS], [1, -0.016, SATIN], [1, -0.17, SATIN], [0.982, -0.178, CLAY], [0.982, -0.2, SATIN], [1, -0.208, SATIN],
    [1, -0.52, SATIN], [0.975, -0.535, SATIN], [0.975, -0.56],
  ], around);
  gear(shape, 0.99, 0.036, -0.56, -0.8, 118, 2);
  turn(shape, [[0.975, -0.8, SATIN, 2], [0.992, -0.812, STOPS, 2], [0.992, -1.02, SATIN, 2], [0.975, -1.03, SATIN], [0.98, -1.04, SATIN], [1, -1.05, INDEX], [1, -1.13, SATIN], [0.98, -1.14, SATIN, 1], [1.004, -1.152, SCALE, 1], [1.004, -1.47, SATIN, 1], [0.985, -1.482, SATIN, 1], [0.985, -1.5]], around);
  gear(shape, 1, 0.04, -1.5, -1.86, 124, 1);
  turn(shape, [[1, -1.86, SATIN], [0.94, -1.9, SATIN], [0.94, -2.3, SATIN], [0.82, -2.4, SATIN], [0.82, -2.62, STEEL], [0.76, -2.64, STEEL], [0.76, -2.9, STEEL], [0.4, -2.9]], around);
  // Mặt lá khẩu: một đĩa phẳng, hình lá vẽ trong shader.
  const middle = point(shape, 0, 0, DEEP, 0, 0, 1, 0, 0, IRIS, 0);
  let before = -1;
  for (let k = 0; k <= 72; k += 1) {
    const angle = (k / 72) * 2 * Math.PI, at = point(shape, Math.cos(angle) * 0.6, Math.sin(angle) * 0.6, DEEP, 0, 0, 1, 0, 0, IRIS, 0);
    if (k > 0) shape.index.push(middle, before, at);
    before = at;
  }
  return shape;
}

/** Mặt kính trước: chỏm cầu hơi phồng. */
function dome() {
  const shape: Shape = { data: [], index: [] }, wide = 0.768, high = 0.1, radius = (wide * wide + high * high) / (2 * high), rings = 20, around = 96;
  for (let i = 0; i <= rings; i += 1) for (let k = 0; k <= around; k += 1) {
    const r = (i / rings) * wide, angle = (k / around) * 2 * Math.PI, x = r * Math.cos(angle), y = r * Math.sin(angle), z = Math.sqrt(radius * radius - r * r);
    point(shape, x, y, z - radius - 0.012, x / radius, y / radius, z / radius, 0, 0, 0, 0);
    if (i > 0 && k > 0) {
      const at = i * (around + 1) + k;
      quad(shape, at - around - 2, at - around - 1, at, at - 1);
    }
  }
  return shape;
}

// ---- chữ khắc: một dải dài quấn quanh vòng
function engrave(font: string, text: string, most: number) {
  const canvas = document.createElement("canvas"), wide = Math.min(8192, most), high = wide / 16;
  canvas.width = wide;
  canvas.height = high;
  const c = canvas.getContext("2d");
  if (!c) return canvas;
  const row = high / 4;
  const write = (words: string, x: number, y: number, size: number, weight: number, colour: string) => {
    c.font = `${weight} ${size}px ${font}`;
    c.fillStyle = colour;
    c.fillText(words, x, y);
  };
  c.textBaseline = "middle";
  c.textAlign = "center";
  // Hàng 0: vòng trước, chữ lặp hai lần để lúc nào cũng thấy.
  for (const turn of [0.25, 0.75]) write(text, wide * turn, row * 0.52, row * 0.5, 600, "#fff");
  for (const turn of [0, 0.5, 1]) write("35 mm  T1.5", wide * turn, row * 0.52, row * 0.42, 500, "#fff");
  // Hàng 1: các nấc khẩu độ. Hàng 2 và 3: thang khoảng cách.
  ["1.5", "2", "2.8", "4", "5.6", "8", "11", "16", "22"].forEach((stop, i) => {
    for (const turn of [0, 0.5]) {
      const x = wide * (turn + 0.03 + i * 0.05);
      write(stop, x, row * 1.56, row * 0.5, 600, i === 0 ? "#ff8a4c" : "#fff");
      c.fillRect(x - 2, row * 1.08, 4, row * 0.16);
    }
  });
  ["0.4", "0.5", "0.6", "0.7", "0.8", "1", "1.2", "1.5", "2", "3", "5", "10", "∞"].forEach((far, i) => {
    for (const turn of [0, 0.5]) {
      const x = wide * (turn + 0.02 + i * 0.037);
      write(far, x, row * 2.62, row * 0.46, 600, i % 4 === 3 ? "#ff8a4c" : "#fff");
      for (let k = 0; k < 5; k += 1) c.fillRect(x + wide * 0.0074 * k - 1.5, row * 2.08, 3, row * (k === 0 ? 0.24 : 0.13));
    }
  });
  return canvas;
}

/** Căn phòng trải quanh ống kính (kiểu bản đồ thế giới): phía trước là ảnh thật, phía sau là ảnh lật tối hơn, thêm cửa sổ và dải đèn cho kim loại bắt sáng. */
function surround(room: HTMLImageElement) {
  const canvas = document.createElement("canvas"), w = (canvas.width = 1024), h = (canvas.height = 512), c = canvas.getContext("2d");
  if (!c) return canvas;
  const wash = c.createLinearGradient(0, 0, 0, h);
  wash.addColorStop(0, "#0c0a08");
  wash.addColorStop(0.45, "#2c221a");
  wash.addColorStop(1, "#130e0a");
  c.fillStyle = wash;
  c.fillRect(0, 0, w, h);
  const paste = (x: number, wide: number, flip: boolean, strong: number) => {
    c.save();
    c.globalAlpha = strong;
    c.translate(x + (flip ? wide : 0), h * 0.16);
    c.scale(flip ? -1 : 1, 1);
    c.drawImage(room, 0, 0, wide, h * 0.68);
    c.restore();
  };
  paste(w * 0.25, w * 0.5, false, 0.9);
  paste(-w * 0.25, w * 0.5, true, 0.42);
  paste(w * 0.75, w * 0.5, true, 0.42);
  // Mép trên dưới của ảnh tan vào trần, sàn.
  for (const [from, to] of [[0.1, 0.3], [0.9, 0.7]]) {
    const fade = c.createLinearGradient(0, h * from, 0, h * to);
    fade.addColorStop(0, "#120e0b");
    fade.addColorStop(1, "rgba(18,14,11,0)");
    c.fillStyle = fade;
    c.fillRect(0, Math.min(from, to) * h, w, Math.abs(to - from) * h);
  }
  // Cửa sổ có song bên trái, dải sáng hẹp bên phải, đèn trần.
  c.fillStyle = "#fffaf0";
  for (let i = 0; i < 3; i += 1) for (let k = 0; k < 3; k += 1) c.fillRect(w * (0.325 + i * 0.03), h * (0.25 + k * 0.073), w * 0.027, h * 0.066);
  // Hộp đèn dài bên phải và trên trần: nhờ chúng thân ống kính có vệt sáng chạy dọc, tách khỏi nền tối.
  c.fillStyle = "#fff2e0";
  c.fillRect(w * 0.7, h * 0.24, w * 0.034, h * 0.42);
  c.fillRect(w * 0.53, h * 0.07, w * 0.26, h * 0.045);
  c.fillStyle = "#ffdcb4";
  c.fillRect(w * 0.06, h * 0.22, w * 0.05, h * 0.3);
  return canvas;
}

// ---- shader
const VERTEX = `#version 300 es
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aFace;
layout(location = 2) in vec2 aUv;
layout(location = 3) in vec2 aKind;
uniform mat4 uModel, uView;
uniform vec2 uTurn; // góc xoay của vòng nét, vòng khẩu
out vec3 vAt, vFace, vOwn;
out vec2 vUv;
flat out int vMat;
void main() {
  float angle = aKind.y < 0.5 ? 0.0 : aKind.y < 1.5 ? uTurn.x : uTurn.y, c = cos(angle), s = sin(angle);
  mat2 spin = mat2(c, s, -s, c);
  vec3 at = vec3(spin * aAt.xy, aAt.z), face = vec3(spin * aFace.xy, aFace.z);
  vOwn = at;
  vec4 world = uModel * vec4(at, 1.0);
  vAt = world.xyz;
  vFace = mat3(uModel) * face;
  vUv = aUv;
  vMat = int(aKind.x + 0.5);
  gl_Position = uView * world;
}`;

const LIGHT = `
uniform sampler2D uAround;
// Căn phòng quanh ống kính; vùng sáng được nới lên vì ảnh chụp đã bị ép về 0..1.
vec3 around(vec3 d, float blur) {
  vec2 uv = vec2(atan(d.x, d.z) * 0.1591549 + 0.5, 1.0 - acos(clamp(d.y, -1.0, 1.0)) * 0.3183099);
  vec3 c = toLinear(textureLod(uAround, uv, blur).rgb);
  float top = max(c.r, max(c.g, c.b));
  return c * (1.0 + 9.0 * smoothstep(0.55, 1.0, top));
}`;

const BODY = `#version 300 es
precision highp float;
in vec3 vAt, vFace, vOwn;
in vec2 vUv;
flat in int vMat;
uniform vec3 uEye;
uniform mat4 uModel;
uniform sampler2D uPrint, uPhoto;
uniform vec2 uSize, uCover, uHold;
uniform float uHole, uTwist, uBlur, uZoom, uLit, uGain;
out vec4 color;
${FILMIC}${LIGHT}

vec3 photo(float blur) {
  vec2 at = gl_FragCoord.xy / uSize, uv = (uHold * (1.0 - uCover) + at * uCover - 0.5) / uZoom + 0.5;
  if (blur < 0.0015) return undevelop(texture(uPhoto, uv).rgb);
  vec3 sum = vec3(0.0);
  float turn = grain(gl_FragCoord.xy) * 0.7, all = 0.0;
  vec2 shape = vec2(1.0, uSize.x / uSize.y) * uCover;
  float level = max(0.0, log2(blur * float(textureSize(uPhoto, 0).x) * 0.32));
  for (int i = 0; i < 22; i++) {
    float r = sqrt((float(i) + 0.5) / 22.0), a = float(i) * 2.399963 + turn;
    vec3 c = undevelop(textureLod(uPhoto, uv + vec2(cos(a), sin(a)) * r * blur * shape, level).rgb);
    float w = 1.0 + 0.6 * min(3.0, dot(c, vec3(0.33))); // điểm sáng nở thành đốm tròn như ống kính thật
    sum += c * w;
    all += w;
  }
  return sum / all;
}

// Khoảng cách tới cung tròn của lá thứ i; dương là lá đó che điểm này.
float leaf(vec2 p, int i) {
  float a = (float(i) / ${BLADES.toFixed(1)}) * 6.2831853 + uTwist;
  return distance(p, vec2(cos(a), sin(a)) * (${ARC.toFixed(2)} - uHole)) - ${ARC.toFixed(2)};
}

vec3 iris(vec2 p, vec3 v) {
  float most = -1.0;
  int top = -1;
  float before = leaf(p, ${BLADES - 1}), over = 1.0, own = 0.0;
  for (int i = 0; i < ${BLADES}; i++) {
    float f = leaf(p, i);
    most = max(most, f);
    if (f > 0.0 && before <= 0.0) { top = i; over = -before; own = f; }
    before = f;
  }
  float w = fwidth(most) + 0.0001, shut = smoothstep(-w, w, most);
  vec3 inside = photo(uBlur) * uLit / uGain;
  if (shut <= 0.0) return inside;
  float a = (float(max(top, 0)) / ${BLADES.toFixed(1)}) * 6.2831853 + uTwist;
  // Mỗi lá hơi nghiêng một chiều nên bắt sáng khác nhau; vân xước chạy theo cung của lá.
  float close = 1.0 - smoothstep(0.2, 0.9, fwidth(own) * 420.0), lines = grain(vec2(floor(own * 420.0), float(top))) * 0.022 * close;
  vec3 n = normalize(vec3(cos(a + 1.1) * 0.2 + p.x * 0.22 + lines, sin(a + 1.1) * 0.2 + p.y * 0.22 - lines, 1.0));
  n = normalize(mat3(uModel) * n);
  vec3 r = reflect(-v, n);
  vec3 c = around(r, 4.4) * 0.11 + around(r, 6.0) * 0.12;
  c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 0.22) * vec3(0.92, 1.0, 0.98) + vec3(0.006); // lá thép sơn đen mờ: gần như không màu
  c *= 0.34 + 0.66 * smoothstep(0.0, 0.07, over);                    // lá trên đổ bóng lên lá dưới
  c += (0.05 + inside * 0.35) * (1.0 - smoothstep(0.0, 0.006, own));  // mép lá mỏng ăn sáng từ trong ra
  c += inside * 0.05 * exp(-own * 14.0);
  c *= smoothstep(0.60, 0.42, length(p)) * 0.75 + 0.25;
  return mix(inside, c, shut);
}

void main() {
  vec3 n = normalize(vFace), v = normalize(uEye - vAt), c;
  if (vMat == ${IRIS}) {
    c = iris(vOwn.xy, v);
    color = vec4(develop(c * uGain) + grain(gl_FragCoord.xy) * 0.008, 1.0);
    return;
  }
  float rough = 0.36, ao = 1.0;
  vec3 base = vec3(0.020, 0.021, 0.022), f0 = vec3(0.07);
  vec4 ink = vec4(0.0);
  float radius = length(vOwn.xy), depth = -vOwn.z;
  if (vMat == ${GLOSS}) { rough = 0.16; f0 = vec3(0.075); }
  else if (vMat == ${BAFFLE}) {
    // Lòng ống phay rãnh để không loé: mỗi rãnh một mặt đón sáng, một mặt tối.
    float cut = fract(depth * 46.0 + radius * 6.0), wide = fwidth(depth * 46.0 + radius * 6.0);
    n = normalize(n + (uModel * vec4(0.0, 0.0, 1.0, 0.0)).xyz * (cut < 0.5 ? 0.9 : -0.5) * (1.0 - smoothstep(0.25, 0.8, wide)));
    rough = 0.55; base = vec3(0.012); f0 = vec3(0.03);
    ao = mix(0.95, 0.16, smoothstep(0.0, 0.62, depth));
  }
  else if (vMat == ${STEEL}) { rough = 0.26; base = vec3(0.02); f0 = vec3(0.52, 0.5, 0.47); }
  else if (vMat == ${CLAY}) { rough = 0.4; base = vec3(0.40, 0.085, 0.022); f0 = vec3(0.04); }
  else if (vMat == ${RUBBER}) { rough = 0.5; ao = vUv.y; base = vec3(0.016); }
  else if (vMat == ${FRONT}) { ink = texture(uPrint, vec2(-vUv.x, 1.0 - (1.0 - vUv.y) * 0.25)); rough = 0.3; }
  else if (vMat == ${STOPS}) ink = texture(uPrint, vec2(vUv.x, 0.75 - vUv.y * 0.25));
  else if (vMat == ${SCALE}) ink = texture(uPrint, vec2(vUv.x, 0.5 - vUv.y * 0.25));
  else if (vMat == ${INDEX}) ink = vec4(vec3(1.0), 1.0 - smoothstep(0.0009, 0.0013, abs(fract(vUv.x * 2.0) * 0.5 - 0.11)));
  // Vân tiện mảnh chạy vòng quanh thân.
  if (vMat != ${BAFFLE} && vMat != ${RUBBER}) {
    float line = grain(vec2(floor((abs(n.z) > 0.9 ? radius : depth) * 900.0), 3.0));
    n = normalize(n + (uModel * vec4(0.0, 0.0, 1.0, 0.0)).xyz * line * 0.035);
  }
  float nv = clamp(dot(n, v), 0.0, 1.0);
  vec3 r = reflect(-v, n), fresnel = f0 + (max(vec3(1.0 - rough), f0) - f0) * pow(1.0 - nv, 5.0);
  c = around(r, rough * 8.0) * fresnel * ao + around(n, 6.6) * base * 1.6 * ao;
  c = mix(c, toLinear(ink.rgb) * (0.12 + around(n, 6.2) * 0.9), ink.a * 0.92);
  color = vec4(develop(c * uGain) + grain(gl_FragCoord.xy) * 0.008, 1.0);
}`;

// Kính chỉ cộng thêm ánh phản chiếu. Dưới mặt trước còn nhiều mặt kính cong khác nhau, mỗi mặt soi lại căn phòng một cỡ, một màu tráng phủ.
const GLASS = `#version 300 es
precision highp float;
in vec3 vAt, vFace, vOwn;
uniform vec3 uEye;
uniform mat4 uModel;
uniform float uShine, uGain;
out vec4 color;
${FILMIC}${LIGHT}
vec3 inner(vec3 v, vec3 own, vec3 way, float deep, float bend, float reach) {
  vec3 p = own + way * (deep / max(0.2, -way.z));
  float edge = 1.0 - smoothstep(reach * 0.93, reach, length(p.xy));
  if (edge <= 0.0) return vec3(0.0);
  vec3 n = normalize(mat3(uModel) * vec3(p.xy * bend, 1.0));
  return around(reflect(-v, n), 1.8 + abs(bend)) * edge;
}
void main() {
  vec3 n = normalize(vFace), v = normalize(uEye - vAt), way = normalize(transpose(mat3(uModel)) * -v);
  float nv = clamp(dot(n, v), 0.0, 1.0), graze = pow(1.0 - nv, 4.0);
  vec3 c = around(reflect(-v, n), 0.6) * (0.016 + 0.5 * graze) * mix(vec3(0.95, 0.72, 1.0), vec3(0.7, 0.95, 0.9), nv);
  c += inner(v, vOwn, way, 0.06, 0.55, 0.76) * vec3(0.40, 0.42, 0.62) * 0.017;
  c += inner(v, vOwn, way, 0.20, -0.62, 0.70) * vec3(0.26, 0.56, 0.42) * 0.024;
  c += inner(v, vOwn, way, 0.34, 1.15, 0.62) * vec3(0.72, 0.46, 0.24) * 0.022;
  c += inner(v, vOwn, way, 0.50, -1.7, 0.56) * vec3(0.32, 0.46, 0.66) * 0.014;
  color = vec4(pow(clamp(c * uShine * uGain * 1.5, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0);
}`;

const BACK = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uBack;
uniform vec2 uCover, uSlide;
uniform float uDim, uGain, uTall;
out vec4 color;
${FILMIC}
void main() {
  vec2 uv = (vUv - 0.5) * uCover * 0.86 + 0.5 + uSlide;
  vec3 c = toLinear(texture(uBack, uv).rgb);
  // Nửa để chữ thì dịu xuống.
  float side = uTall > 0.5 ? smoothstep(0.30, 1.0, vUv.y) : 1.0 - smoothstep(0.12, 0.78, vUv.x);
  c *= mix(1.0, 0.34, side) * uDim;
  c *= 1.0 - 0.45 * dot(vUv - 0.5, vUv - 0.5) * 2.0;
  color = vec4(develop(c * uGain) + grain(gl_FragCoord.xy) * 0.012, 1.0);
}`;

// Đoạn cuối: lá khẩu đã mở hết, chỉ còn tấm ảnh thu về khung của nó trên nền giấy.
const FRAME = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uPhoto;
uniform vec2 uSize, uCover, uHold;
uniform vec4 uBox; // trái, dưới, rộng, cao, theo phần của khung
uniform vec3 uPaper;
uniform float uZoom, uRound;
out vec4 color;
${FILMIC}
void main() {
  vec2 at = (vUv - uBox.xy) / uBox.zw, uv = uHold * (1.0 - uCover) + at * uCover;
  uv = (uv - 0.5) / uZoom + 0.5;
  vec3 c = texture(uPhoto, uv).rgb;
  vec2 half_ = uBox.zw * uSize * 0.5, q = abs((vUv - uBox.xy) * uSize - half_) - half_ + uRound;
  float edge = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - uRound;
  color = vec4(mix(c, uPaper, smoothstep(-0.75, 0.75, edge)), 1.0);
}`;

const TALL = (30 * Math.PI) / 180, REACH = 0.505;

/** Mốc của cả cảnh. Chữ ở LensStage.tsx dùng chung nên luôn khớp hình. */
export const BEATS = { title: [0, 0.1], face: [0.07, 0.36], rest: [0.36, 0.46], push: [0.46, 0.64], open: [0.62, 0.8], frame: [0.86, 0.97] } as const;

/** Hỏi mốc nào trả lời ngay mốc đó, không nhớ gì, nên cuộn ngược hay nhảy cóc đều đúng. */
function direct(p: number, enter: number, aspect: number) {
  const tall = aspect < 0.8, t = Math.tan(TALL / 2);
  // Đứng cách bao xa thì vòng trước vừa khung, và cách bao xa thì lá khẩu phủ kín bốn góc.
  const facing = tall ? 1.18 / aspect / t : 1.62 / t, inside = DEEP + REACH / (t * Math.hypot(1, aspect));
  const turned = ease(p, BEATS.face), push = track([[BEATS.push[0], 0], [mix(BEATS.push[0], BEATS.push[1], 0.55), 0.62], [BEATS.push[1], 1]])(p);
  const start = tall ? { x: 0.52, y: -1.32, far: facing * 1.12, yaw: -0.62, pitch: 0.2 } : { x: 1.3 * Math.min(1.25, aspect / 1.6), y: -0.1, far: 5.7, yaw: -0.8, pitch: 0.12 };
  const breath = seg(p, [0, BEATS.face[0]]) * 0.12 + (1 - enter) * -0.5;
  const far = mix(mix(start.far - breath, facing, turned), facing * 0.965, seg(p, BEATS.rest));
  // Tiến theo cấp số nhân: càng gần càng chậm lại, mắt thấy đều tay.
  const eye = Math.exp(mix(Math.log(far - DEEP), Math.log(inside - DEEP), push)) + DEEP;
  const opened = track([[BEATS.open[0], 0], [mix(...BEATS.open, 0.35), 0.16], [BEATS.open[1], 1]])(p);
  return {
    x: mix(start.x, 0, turned), y: mix(start.y, 0, turned), yaw: mix(start.yaw, 0, turned), pitch: mix(start.pitch, 0, turned), eye,
    hole: mix(0.045, 0.6, opened), twist: opened * 1.15, blur: mix(0.05, 0, ease(p, [mix(...BEATS.open, 0.4), BEATS.open[1] + 0.015])),
    zoom: mix(1.16, 1.02, ease(p, [BEATS.open[0], BEATS.frame[0]])), lit: mix(0.85, 1, opened), shine: 1 - 0.94 * ease(p, [mix(...BEATS.push, 0.35), BEATS.push[1]]),
    focus: ease(p, [0.0, BEATS.face[1]]) * 1.9 + p * 0.4, framed: ease(p, BEATS.frame), tall,
  };
}

const LensScene: Make<LensData> = async (canvas, data) => {
  const gl = open(canvas);
  const [room, back] = await Promise.all([picture(data.room), picture(data.back), document.fonts.load(`600 40px ${data.font}`)]);
  const body = build(gl, VERTEX, BODY), glass = build(gl, VERTEX, GLASS), behind = build(gl, FULL, BACK), final = build(gl, FULL, FRAME);
  const phone = window.matchMedia("(max-width: 700px)").matches, solid = barrel(phone ? 128 : 224), cap = dome();
  const parts = [3, 3, 2, 2], shell = mesh(gl, new Float32Array(solid.data), new Uint32Array(solid.index), parts), front = mesh(gl, new Float32Array(cap.data), new Uint32Array(cap.index), parts), full = sheet(gl);
  const around = texture(gl, surround(room), { repeat: true }), backdrop = texture(gl, back, { mips: false });
  const print = texture(gl, engrave(data.font, data.engraved, Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), phone ? 4096 : 8192)), { repeat: true });
  const smoothly = gl.getExtension("EXT_texture_filter_anisotropic");
  if (smoothly) gl.texParameterf(gl.TEXTURE_2D, smoothly.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  let photo = plain(gl, [120, 96, 74]), shape = 16 / 9, width = 1, height = 1, late = true, dead = false;
  let born: number | undefined;
  void picture(data.photo).then((image) => {
    if (dead) return;
    photo = texture(gl, image);
    shape = image.naturalWidth / image.naturalHeight;
    late = true;
  }).catch(() => undefined);

  /** Ảnh phủ kín một khung theo tỉ lệ `aspect`: mỗi chiều dùng bao nhiêu phần của ảnh. */
  const cover = (aspect: number, own: number) => (aspect > own ? [1, own / aspect] : [aspect / own, 1]) as [number, number];

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt, time }: Frame) {
      // Vừa vào trang: lá khẩu hé ra rồi khép lại, vòng lấy nét xoay về chỗ, như máy vừa được bật.
      born ??= time;
      const age = time - born, waking = age < 2.7, blink = ease(age, [0.35, 1.2]) * (1 - ease(age, [1.45, 2.5]));
      const aspect = width / height, s = direct(p, enter, aspect), px = canvas.width, py = canvas.height;
      const hold = [data.hold[0], 1 - data.hold[1]] as const;
      gl.disable(gl.BLEND);
      if (s.framed > 0) {
        const [left, top, wide, high] = data.frame(width, height), t = s.framed;
        const box = [mix(0, left, t), mix(0, 1 - top - high, t), mix(1, wide, t), mix(1, high, t)];
        gl.disable(gl.DEPTH_TEST);
        final.use();
        bind(gl, final, "uPhoto", 0, photo);
        gl.uniform2f(final.at("uSize"), px, py);
        gl.uniform2f(final.at("uCover"), ...cover((box[2] * width) / (box[3] * height), shape));
        gl.uniform2f(final.at("uHold"), ...hold);
        gl.uniform4f(final.at("uBox"), box[0], box[1], box[2], box[3]);
        gl.uniform3f(final.at("uPaper"), ...data.paper);
        gl.uniform1f(final.at("uZoom"), s.zoom);
        gl.uniform1f(final.at("uRound"), (4 * px * t) / width);
        full.draw();
        return late && !(late = false);
      }
      const eye = [tilt.x * 0.16 * (1 - seg(p, BEATS.push)), -tilt.y * 0.1 * (1 - seg(p, BEATS.push)), s.eye] as const;
      const view = times(lens(TALL, aspect, 0.05, 40), gaze(eye, [eye[0] * 0.25, eye[1] * 0.25, DEEP]));
      const model = place([s.x, s.y, 0], [s.pitch - tilt.y * 0.03, s.yaw + tilt.x * 0.05, 0]), gain = 1.25;

      gl.disable(gl.DEPTH_TEST);
      if (p < BEATS.push[1]) {
        behind.use();
        bind(gl, behind, "uBack", 0, backdrop);
        gl.uniform2f(behind.at("uCover"), ...cover(aspect, 4 / 3));
        gl.uniform2f(behind.at("uSlide"), s.yaw * 0.05 + 0.02 - tilt.x * 0.008, tilt.y * 0.006 - 0.05);
        gl.uniform1f(behind.at("uDim"), mix(1, 0.5, ease(p, BEATS.face)));
        gl.uniform1f(behind.at("uGain"), gain);
        gl.uniform1f(behind.at("uTall"), Number(s.tall));
        full.draw();
      }
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      const share = (program: typeof body) => {
        program.use();
        gl.uniformMatrix4fv(program.at("uModel"), false, model);
        gl.uniformMatrix4fv(program.at("uView"), false, view);
        gl.uniform3f(program.at("uEye"), ...eye);
        gl.uniform2f(program.at("uTurn"), s.focus - 0.6 * (1 - ease(age, [0.2, 2.5])), (s.twist + blink * 0.36) * 0.8);
        gl.uniform1f(program.at("uGain"), gain);
        bind(gl, program, "uAround", 0, around);
      };
      share(body);
      bind(gl, body, "uPrint", 1, print);
      bind(gl, body, "uPhoto", 2, photo);
      gl.uniform2f(body.at("uSize"), px, py);
      gl.uniform2f(body.at("uCover"), ...cover(aspect, shape));
      gl.uniform2f(body.at("uHold"), ...hold);
      for (const [name, value] of [["uHole", s.hole + blink * 0.17], ["uTwist", s.twist + blink * 0.36], ["uBlur", s.blur], ["uZoom", s.zoom], ["uLit", s.lit]] as const) gl.uniform1f(body.at(name), value);
      shell.draw();
      if (s.shine > 0.06) {
        share(glass);
        gl.uniform1f(glass.at("uShine"), smooth(s.shine));
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_COLOR);
        gl.depthMask(false);
        front.draw();
        gl.depthMask(true);
        gl.disable(gl.BLEND);
      }
      return waking || (late && !(late = false));
    },
    dispose() {
      dead = true;
    },
  };
};

export default LensScene;
