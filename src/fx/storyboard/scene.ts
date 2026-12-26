import { ease, mix, seg, smooth } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet, texture } from "../gl";
import { printOn } from "../print";
import { blend, cross, gaze, lens, minus, times, unit, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";

// Phân cảnh hoá thật. Tờ storyboard vẽ chì trải trên thảm cắt; bút chì tô tới đâu, nét vẽ thành ảnh thật tới đó.
// Mọi thứ phẳng nằm trên mặt bàn z = 0 nên cả bàn vẽ bằng một shader phủ kín màn hình, mỗi điểm ảnh bắn vài tia qua một thấu kính mỏng để có xoá phông thật.
// Đơn vị: 1 = 10 cm. Một ô hình 1,6 x 1; năm ô nằm ngang trên tờ giấy dài, còn màn hình đứng thì xếp dọc.
// Lời của từng bước là chữ HTML thật, được đặt nằm đúng trên mặt giấy bằng matrix3d tính từ chính máy quay của cảnh.

export type StoryboardData = {
  /** Năm cặp hình cùng cỡ: nét chì và ảnh thật. */
  frames: readonly { sketch: string; photo: string }[];
  /** Năm khối chữ ghi chú, đúng thứ tự; bề rộng của khối ứng với NOTE.wide trên giấy. */
  notes: () => readonly HTMLElement[];
  font: string;
  brand: string;
};

export const STEPS = 5;
const STROKES = 24, ANGLE = 0.92, LONG = 1.76, WIDE = 1024, HIGH = 640, HALF = (STEPS - 1) / 2;
/** Ghi chú nằm ngay dưới ô hình: lề trái, mép trên (tính từ tâm ô) và bề rộng. */
const NOTE = { left: -0.6, top: -0.565, wide: 1.4 };

/** Cách xếp tờ giấy: ngang cho màn hình rộng, dọc cho điện thoại. */
type Sheet = { step: readonly [number, number]; half: readonly [number, number]; middle: number };
const ACROSS: Sheet = { step: [1.9, 0], half: [1.9 * HALF + 1.3, 1.1], middle: 0.27 }, DOWN: Sheet = { step: [0, -1.98], half: [1.02, 1.98 * HALF + 1.16], middle: 0.27 };
const centre = ({ step, middle }: Sheet, i: number): readonly [number, number] => [(i - HALF) * step[0], (i - HALF) * step[1] + middle];

const START = 0.1, SPAN = 0.158;
const drawn = (p: number, i: number) => seg(p, [START + SPAN * (i + 0.24), START + SPAN * (i + 0.78)]);

const DESK = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec2 vUv;
uniform vec3 uEye, uRight, uUp, uAhead;
uniform vec2 uLens, uSize; // nửa góc mở theo hai chiều; cỡ khung
uniform float uFocus, uIris, uTime, uReal, uPencil, uHead;
uniform float uDone[${STEPS}];
uniform vec4 uShade; // bóng bút chì: đầu và cuối đoạn trên mặt giấy
uniform vec2 uStep, uSheet;
uniform float uMiddle;
uniform sampler2DArray uSketch, uPhoto;
uniform sampler2D uPrint;
out vec4 color;
${FILMIC}
const vec2 HALF = vec2(0.8, 0.5);

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
float box(vec2 p, vec2 b) { vec2 d = abs(p) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }

// Bút tô chéo từng nét: phía sau nét mới nhất hình còn lộ khe, vài nét nữa thì kín.
float shaded(vec2 q, float done) {
  if (done <= 0.0) return 0.0;
  if (done >= 1.0) return 1.0;
  vec2 p = q * vec2(1.6, 1.0), dir = vec2(cos(${ANGLE}), sin(${ANGLE})), side = vec2(dir.y, -dir.x);
  float s = (dot(p, side) + dir.x) / (1.6 * dir.y + dir.x), r = dot(p, dir);
  float lane = s * ${STROKES.toFixed(1)} + (noise(vec2(r * 5.0, floor(s * 40.0) * 0.7)) - 0.5) * 0.7, at = done * ${(STROKES + 2.2).toFixed(1)};
  float n = floor(at), way = mod(n, 2.0) < 0.5 ? r / 1.75 : 1.0 - r / 1.75;
  float behind = at - lane - 1.0, tip = step(way, fract(at)) * step(n, lane) * step(lane, n + 1.0);
  // Khe giữa các nét chạy dài theo chiều tô, như vệt bút màu thật.
  float gap = noise(vec2(r * 3.0, s * ${(STROKES * 7).toFixed(1)})) * 0.75 + noise(vec2(r * 9.0, s * ${(STROKES * 19).toFixed(1)})) * 0.45;
  return clamp(max(smoothstep(gap - 0.06, gap + 0.24, behind * 0.55), tip * smoothstep(0.62, 0.42, gap)), 0.0, 1.0);
}

vec3 desk(vec2 p, float foot) {
  // Thảm cắt màu rêu, ô kẻ nhạt.
  float speck = noise(p * 46.0) * 0.5 + noise(p * 170.0) * 0.5;
  vec3 c = toLinear(vec3(0.112, 0.246, 0.216)) * (0.86 + 0.26 * speck);
  vec2 cell = abs(fract(p * 2.0 + 0.5) - 0.5) / 2.0, big = abs(fract(p * 0.4 + 0.5) - 0.5) / 0.4;
  float w = foot + 0.003, line = max(1.0 - smoothstep(0.0, w * 1.6, min(cell.x, cell.y)), 0.0) * 0.16 * min(1.0, 0.004 / w + 0.12);
  line = max(line, (1.0 - smoothstep(0.002, 0.002 + w * 1.6, min(big.x, big.y))) * 0.34 * min(1.0, 0.007 / w + 0.15));
  c = mix(c, toLinear(vec3(0.62, 0.70, 0.60)), line);

  float edge = box(p, uSheet), under = box(p - vec2(0.05, -0.06), uSheet);
  c *= 1.0 - 0.62 * exp(-max(under, 0.0) * 9.0) * step(0.0, edge);
  float on = 1.0 - smoothstep(-foot, foot, edge);
  if (on > 0.0) {
    float fibre = noise(p * 90.0) * 0.4 + noise(p * vec2(30.0, 210.0)) * 0.3 + noise(p * 15.0) * 0.3;
    vec3 paper = toLinear(vec3(0.945, 0.938, 0.905)) * (0.93 + 0.11 * fibre) * (0.97 + 0.05 * sin(p.x * 0.8 + 1.3));
    vec2 uv = (p / uSheet) * 0.5 + 0.5;
    paper = mix(paper, toLinear(vec3(0.20, 0.25, 0.23)), textureLod(uPrint, uv, max(0.0, log2(foot * 300.0))).a * 0.8);
    float i = clamp(floor(dot(p, uStep) / dot(uStep, uStep) + ${(STEPS / 2).toFixed(1)}), 0.0, ${(STEPS - 1).toFixed(1)});
    vec2 at = p - (i - ${HALF.toFixed(1)}) * uStep - vec2(0.0, uMiddle);
    float frame = box(at, HALF), done = uDone[int(i)];
    // Tô xong thì tấm hình là một bản in thật, hơi nhấc khỏi giấy.
    float lift = smoothstep(0.96, 1.0, done);
    paper *= 1.0 - 0.42 * lift * exp(-max(box(at - vec2(0.014, -0.018), HALF), 0.0) * 34.0) * step(0.0, frame);
    if (frame < foot * 2.0) {
      vec2 q = at / HALF * 0.5 + 0.5;
      float lod = max(0.0, log2(foot * ${(WIDE / 1.6).toFixed(1)}));
      float lead = 1.0 - textureLod(uSketch, vec3(q, i), lod).r;
      vec3 drawing = mix(paper, toLinear(vec3(0.15, 0.17, 0.175)), lead * (0.80 + 0.2 * fibre));
      vec3 real = undevelop(textureLod(uPhoto, vec3(q, i), lod).rgb * 0.985) * 1.06;
      drawing = mix(drawing, real, shaded(q, done) * uReal);
      paper = mix(drawing, paper, smoothstep(-foot, foot, frame));
    }
    // Khung ô kẻ tay.
    float rule = abs(frame + 0.002 + (noise(p * 7.0) - 0.5) * 0.004);
    paper = mix(paper, toLinear(vec3(0.17, 0.2, 0.2)), (1.0 - smoothstep(0.003, 0.003 + foot * 1.4, rule)) * 0.75 * (1.0 - lift) * min(1.0, 0.006 / (foot + 0.002)));
    c = mix(c, paper, on);
  }
  // Bóng bút chì: gần đầu bút thì đậm và sắc, càng xa càng mềm.
  if (uPencil > 0.0) {
    vec2 along = uShade.zw - uShade.xy;
    float t = clamp(dot(p - uShade.xy, along) / dot(along, along), 0.0, 1.0), soft = 0.012 + t * 0.15 + (1.0 - uPencil) * 0.1;
    c *= 1.0 - 0.6 * mix(1.0, 0.25, t) * (1.0 - smoothstep(0.02, 0.035 + soft, length(p - uShade.xy - along * t)));
  }
  return c;
}

// Nắng cửa sổ hắt xiên lên bàn, có bóng song cửa, mép rất mềm.
vec3 sun(vec2 p) {
  vec2 q = mat2(0.86, 0.51, -0.51, 0.86) * p * 0.34 + vec2(0.12 + sin(uTime * 0.13) * 0.012, 0.05);
  vec2 bar = abs(fract(q * vec2(1.0, 0.8)) - 0.5);
  float open_ = smoothstep(0.02, 0.17, bar.x) * smoothstep(0.02, 0.15, bar.y);
  float leaf = noise(q * 5.0 + vec2(uTime * 0.03, 0.0)) * 0.6 + noise(q * 11.0 - vec2(0.0, uTime * 0.05)) * 0.4;
  open_ *= 0.72 + 0.4 * smoothstep(0.3, 0.7, leaf);
  return mix(vec3(0.40, 0.45, 0.47), vec3(1.22, 1.13, 0.98), open_);
}

void main() {
  vec2 ndc = (vUv * 2.0 - 1.0) * uLens;
  vec3 ray = uAhead + uRight * ndc.x + uUp * ndc.y, aim = uEye + ray * uFocus;
  if (ray.z > -0.02) ray.z = -0.02;
  float reach = -uEye.z / ray.z, pixel = reach * 2.0 * uLens.y / uSize.y / max(0.25, -ray.z / length(ray));
  float blur = uIris * abs(reach - uFocus) / uFocus, turn = hash(gl_FragCoord.xy) * 6.2831853;
  vec3 sum = vec3(0.0);
  int taps = blur < pixel * 0.7 ? 1 : 12;
  float foot = max(pixel * 0.75, blur * 0.42);
  for (int i = 0; i < taps; i++) {
    float r = taps == 1 ? 0.0 : sqrt((float(i) + 0.5) / 12.0), a = float(i) * 2.399963 + turn;
    vec3 eye = uEye + (uRight * cos(a) + uUp * sin(a)) * r * uIris, way = aim - eye;
    if (way.z > -0.02) way.z = -0.02;
    vec2 p = eye.xy - way.xy * eye.z / way.z;
    sum += desk(p, foot) * sun(p);
  }
  vec3 c = sum / float(taps);
  vec2 v = vUv - 0.5;
  c *= 1.0 - 0.9 * dot(v, v);
  c *= 1.0 - uHead * 0.55 * smoothstep(0.55, 1.0, vUv.y); // lúc mở, phía trên dịu xuống cho tiêu đề
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.012, 1.0);
}`;

const PEN_V = `#version 300 es
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aFace;
layout(location = 2) in vec3 aTone; // u dọc thân, mặt thứ mấy, vật liệu
uniform mat4 uView;
uniform vec3 uTip, uX, uY, uZ;
out vec3 vFace, vAt, vTone, vOwn;
void main() {
  vAt = uTip + uX * aAt.x + uY * aAt.y + uZ * aAt.z;
  vFace = uX * aFace.x + uY * aFace.y + uZ * aFace.z;
  vTone = aTone;
  vOwn = aAt;
  gl_Position = uView * vec4(vAt, 1.0);
}`;
const PEN_F = `#version 300 es
precision highp float;
in vec3 vFace, vAt, vTone, vOwn;
uniform vec3 uEye;
uniform sampler2D uPrint;
out vec4 color;
${FILMIC}
void main() {
  vec3 n = normalize(vFace), v = normalize(uEye - vAt), sunny = normalize(vec3(-0.5, 0.6, 0.85));
  int kind = int(vTone.z + 0.5);
  vec3 base = toLinear(vec3(0.76, 0.33, 0.17));
  float gloss = 0.5;
  if (kind == 1) { base = toLinear(vec3(0.86, 0.70, 0.52)) * (0.9 + 0.2 * grain(vec2(floor(vOwn.z * 90.0), floor(atan(vOwn.y, vOwn.x) * 20.0)))); gloss = 0.05; }
  else if (kind == 2) { base = vec3(0.028); gloss = 0.35; }
  else if (kind == 3) { base = toLinear(vec3(0.93, 0.92, 0.88)); }
  else if (kind == 4) { base = toLinear(vec3(0.09, 0.26, 0.225)); }
  else {
    float foil = texture(uPrint, vec2(vTone.x, vTone.y)).a;
    base = mix(base, toLinear(vec3(0.95, 0.86, 0.66)), foil * 0.9);
  }
  float lit = max(dot(n, sunny), 0.0), fill = 0.5 + 0.5 * n.z;
  vec3 h = normalize(v + sunny);
  float shine = pow(max(dot(n, h), 0.0), 60.0) * 1.6 + pow(max(dot(reflect(-v, n), normalize(vec3(0.6, 0.2, 0.9))), 0.0), 14.0) * 0.22;
  vec3 c = base * (lit * vec3(1.2, 1.1, 0.95) + fill * vec3(0.30, 0.34, 0.36) + 0.06) + gloss * shine * vec3(1.0, 0.96, 0.9) * 0.6;
  c += toLinear(vec3(0.9, 0.88, 0.82)) * max(-n.z, 0.0) * 0.16; // giấy trắng hắt ngược lên bụng bút
  color = vec4(develop(c), 1.0);
}`;

/** Bút chì sáu cạnh: đầu bút ở gốc toạ độ, thân chạy theo trục z. Trả về đỉnh: vị trí, pháp tuyến, (dọc thân, chữ, vật liệu). */
function pencil() {
  const data: number[] = [], index: number[] = [], R = 0.037;
  const ring = (r0: number, z0: number, r1: number, z1: number, sides: number, kind: number) => {
    const slope = Math.atan2(r0 - r1, z1 - z0);
    for (let i = 0; i < sides; i += 1) {
      const a = (i / sides) * 2 * Math.PI, b = ((i + 1) / sides) * 2 * Math.PI, m = (a + b) / 2, at = data.length / 9, flat = sides <= 6;
      for (const [angle, r, z, u, k] of [[a, r0, z0, 0, 0], [b, r0, z0, 0, 1], [b, r1, z1, 1, 1], [a, r1, z1, 1, 0]] as const) {
        const face = flat ? m : angle, written = kind === 0 && i === 1;
        data.push(Math.cos(angle) * r, Math.sin(angle) * r, z, Math.cos(face) * Math.cos(slope), Math.sin(face) * Math.cos(slope), Math.sin(slope), written ? 1 - u : 0, written ? 0.03 + k * 0.1 : 0.99, kind);
      }
      index.push(at, at + 1, at + 2, at, at + 2, at + 3);
    }
  };
  ring(0.002, 0, 0.0095, 0.045, 24, 2);
  ring(0.0095, 0.045, R * 0.93, 0.19, 24, 1);
  ring(R, 0.186, R, LONG - 0.16, 6, 0);
  ring(R * 1.01, LONG - 0.16, R * 1.01, LONG - 0.125, 6, 3);
  ring(R * 1.01, LONG - 0.125, R * 1.01, LONG, 6, 4);
  ring(R * 1.01, LONG, 0.0001, LONG + 0.012, 6, 4);
  return { data: new Float32Array(data), index: new Uint16Array(index) };
}

/** Phần in sẵn trên tờ giấy: tên công ty ở đầu tờ và số của từng ô. */
function print(layout: Sheet, font: string, brand: string) {
  const canvas = document.createElement("canvas"), [hw, hh] = layout.half, unit = Math.min(300, 4096 / (2 * Math.max(hw, hh))), c = canvas.getContext("2d");
  canvas.width = Math.round(2 * hw * unit);
  canvas.height = Math.round(2 * hh * unit);
  if (!c) return canvas;
  c.fillStyle = "#fff";
  const write = (words: string, x: number, y: number, size: number, weight: number) => {
    c.font = `${weight} ${size * unit}px ${font}`;
    c.fillText(words, (x + hw) * unit, (hh - y) * unit);
  };
  write(brand, centre(layout, 0)[0] - 0.8, centre(layout, 0)[1] + 0.63, 0.085, 680);
  for (let i = 0; i < STEPS; i += 1) {
    const [x, y] = centre(layout, i);
    write(String(i + 1), x - 0.8, y - 0.685, 0.13, 640);
  }
  return canvas;
}
function foil(font: string, brand: string) {
  const canvas = document.createElement("canvas"), c = canvas.getContext("2d");
  canvas.width = 2048;
  canvas.height = 512;
  if (!c) return canvas;
  c.fillStyle = "#fff";
  c.font = `640 34px ${font}`;
  c.textBaseline = "middle";
  c.letterSpacing = "2px";
  c.fillText(brand, 330, 512 - 512 * 0.08);
  return canvas;
}

async function stack(gl: WebGL2RenderingContext, sources: readonly string[], fill: readonly [number, number, number], arrived: () => void) {
  const made = gl.createTexture(), levels = 1 + Math.floor(Math.log2(WIDE));
  const hold = () => {
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, made);
  };
  hold();
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, levels, gl.RGBA8, WIDE, HIGH, sources.length);
  const flat = document.createElement("canvas"), c = flat.getContext("2d");
  flat.width = WIDE;
  flat.height = HIGH;
  if (c) {
    c.fillStyle = `rgb(${fill.join(",")})`;
    c.fillRect(0, 0, WIDE, HIGH);
  }
  const put = (source: TexImageSource, layer: number) => {
    hold();
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, layer, WIDE, HIGH, 1, gl.RGBA, gl.UNSIGNED_BYTE, source);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  };
  sources.forEach((_, layer) => put(flat, layer));
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const all = Promise.all(sources.map((source, layer) => picture(source).then((image) => {
    if (gl.isContextLost()) return;
    put(image, layer);
  }).catch(() => undefined))).then(() => {
    if (gl.isContextLost()) return;
    hold();
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    arrived();
  });
  return { made, all };
}

/** Đầu bút đang ở đâu trên ô khi đã tô `done` phần: cùng công thức với hàm shaded() trong shader. */
function tip(done: number) {
  const at = done * (STROKES + 2.2), n = Math.min(STROKES - 1, Math.floor(at)), f = at - Math.floor(at), cx = Math.cos(ANGLE), sx = Math.sin(ANGLE);
  const s = ((n + 0.5) / STROKES) * (1.6 * sx + cx) - cx;
  // Đường nét: điểm = side * s + dir * r, chỉ lấy đoạn nằm trong ô.
  const xs = [-(s * sx) / cx, (1.6 - s * sx) / cx], ys = [(s * cx) / sx, (1 + s * cx) / sx], from = Math.max(xs[0], ys[0]), to = Math.min(xs[1], ys[1]);
  const r = Math.min(to, Math.max(from, (n % 2 === 0 ? f : 1 - f) * 1.75));
  return [s * sx + r * cx - 0.8, -s * cx + r * sx - 0.5] as const;
}

type Shot = { eye: Vec3; look: Vec3; iris: number };
const orbit = (look: Vec3, far: number, turn: number, high: number): Vec3 => [look[0] + far * Math.sin(turn) * Math.cos(high), look[1] - far * Math.cos(turn) * Math.cos(high), look[2] + far * Math.sin(high)];
const TURNS = [-0.17, 0.13, -0.1, 0.15, -0.05], HEIGHTS = [1.02, 1.12, 1.0, 1.08, 1.16];

function direct(p: number, aspect: number, layout: Sheet) {
  const column = layout === DOWN, near = column ? 3.42 / Math.max(0.4, aspect) : 3.75 * Math.max(1, 1.42 / aspect);
  const shots: Shot[] = Array.from({ length: STEPS }, (_, i) => {
    const [x, y] = centre(layout, i), look: Vec3 = [x, y - (column ? 0.42 : 0.27), 0];
    return { look, eye: orbit(look, near, TURNS[i] * (column ? 0.55 : 1), HEIGHTS[i] + (column ? 0.12 : 0)), iris: column ? 0.09 : 0.05 };
  });
  // Cảnh mở: nhìn dọc theo tờ giấy, đầu gần mờ, đầu xa mờ. Cảnh kết: lùi lên cao thấy đủ năm tấm ảnh thật.
  const start: Vec3 = column ? [0.1, 3.3, 0] : [-1.4, 0.1, 0], end: Vec3 = column ? [0, -0.5, 0] : [0, -0.05, 0];
  const first: Shot = column ? { look: start, eye: orbit(start, 6.6, -0.42, 0.56), iris: 0.17 } : { look: start, eye: orbit(start, 6.4, -0.98, 0.5), iris: 0.15 };
  const last: Shot = column ? { look: end, eye: orbit(end, 16.4, 0.16, 0.86), iris: 0.12 } : { look: end, eye: orbit(end, Math.max(11.6, 19 / aspect), 0.3, 0.92), iris: 0.1 };
  const stops: [number, Shot][] = [[0, first], [0.035, first], ...shots.map((shot, i) => [START + SPAN * (i + 0.3), shot] as [number, Shot]), [0.965, last], [1, last]];
  let k = 0;
  while (k < stops.length - 2 && p > stops[k + 1][0]) k += 1;
  const [from, a] = stops[k], [to, b] = stops[k + 1], between = k >= 2 && k < stops.length - 3;
  // Ở mỗi ô máy gần như đứng yên lúc bút tô, rồi mới lướt sang ô kế.
  const rest = between ? 0.5 : k === stops.length - 3 ? 0.42 : 0, t = smooth(seg(p, [mix(from, to, rest), to]));
  const drift = k >= 2 && k < stops.length - 2 ? (seg(p, [from, to]) - 0.5) * 0.06 * (1 - t) : 0, arc = Math.sin(t * Math.PI) * (between ? 0.35 : 0);
  const look = blend(a.look, b.look, t), eye = blend(a.eye, b.eye, t);
  return { eye: [eye[0] + drift, eye[1] - arc * 0.4, eye[2] + arc] as Vec3, look, iris: mix(a.iris, b.iris, t) };
}

/** Bút chì: đang tô, đang nhấc sang ô kế, hay nằm nghỉ cạnh tờ giấy. */
function hand(p: number, layout: Sheet) {
  const pose = (i: number, done: number): Vec3 => {
    const [x, y] = centre(layout, i), [dx, dy] = tip(done);
    return [x + dx, y + dy, 0];
  };
  // Bút nằm nghỉ cạnh tờ giấy lúc đầu và lúc cuối. Khi tô, thân bút ngả lên phía trên để không che ghi chú bên dưới.
  const column = layout === DOWN, writing = unit([0.56, 0.3, 0.74]);
  const lying = column ? { at: [-0.72, 2.3, 0.036] as Vec3, way: unit([0.86, 0.52, 0]) } : { at: [-3.1, -1.5, 0.036] as Vec3, way: unit([0.985, -0.16, 0]) };
  const ending = column ? { at: [1.2, -4.6, 0.036] as Vec3, way: unit([0.16, 0.98, 0]) } : { at: [2.1, -1.62, 0.036] as Vec3, way: unit([0.99, 0.1, 0]) };
  for (let i = 0; i < STEPS; i += 1) {
    const from = START + SPAN * (i + 0.24), to = START + SPAN * (i + 0.78), done = seg(p, [from, to]);
    if (p < from) {
      const before = i === 0 ? 0.045 : START + SPAN * (i - 1 + 0.78), t = seg(p, [before, from]), up = Math.sin(t * Math.PI), start = i === 0 ? lying : { at: pose(i - 1, 1), way: writing }, at = blend(start.at, pose(i, 0), smooth(t));
      return { at: [at[0], at[1], at[2] + up * 0.55] as Vec3, way: unit(blend(start.way, writing, smooth(Math.min(1, t * 1.5)))), down: 1 - up * 0.8 };
    }
    if (done < 1) return { at: pose(i, done), way: writing, down: 1 };
  }
  const t = seg(p, [START + SPAN * (STEPS - 1 + 0.78), 0.95]), up = Math.sin(t * Math.PI), at = blend(pose(STEPS - 1, 1), ending.at, smooth(t));
  return { at: [at[0], at[1], at[2] + up * 0.6] as Vec3, way: unit(blend(writing, ending.way, smooth(t))), down: 1 - up * 0.8 };
}

const StoryboardScene: Make<StoryboardData> = async (canvas, data) => {
  const gl = open(canvas);
  await document.fonts.load(`640 40px ${data.font}`).catch(() => undefined);
  const desk = build(gl, FULL, DESK), pen = build(gl, PEN_V, PEN_F), full = sheet(gl), body = pencil(), shape = mesh(gl, body.data, body.index, [3, 3, 3]);
  let real = 0, realAt = 0, late = true, width = 1, height = 1;
  const wake = () => {
    late = true;
  };
  const sketches = await stack(gl, data.frames.map((frame) => frame.sketch), [236, 236, 236], wake), photos = await stack(gl, data.frames.map((frame) => frame.photo), [150, 140, 126], () => {
    real = 1;
    late = true;
  });
  await sketches.all;
  let layout = ACROSS, printed = texture(gl, print(layout, data.font, data.brand));
  const stamped = texture(gl, foil(data.font, data.brand)), notes = data.notes();

  /** Đặt từng khối chữ nằm đúng trên mặt giấy: điểm (u, v) của khối ứng với một điểm trên mặt bàn, chiếu qua máy quay ra màn hình. */
  const lay = (m: Mat4, focus: number, iris: number) => notes.forEach((note, i) => {
    const [x, y] = centre(layout, i), x0 = x + NOTE.left, y0 = y + NOTE.top, k = NOTE.wide / (note.offsetWidth || 1), high = note.offsetHeight * k;
    if (!printOn(note, m, [x0, y0, 0], [k, 0, 0], [0, -k, 0], width, height)) return;
    // Ghi chú nằm ngoài vùng nét thì nhạt đi, vì ở đó mặt giấy cũng đang mờ.
    const far = m[3] * x + m[7] * (y0 - high / 2) + m[15], soft = (iris * Math.abs(far - focus) * height) / (focus * far * 0.536);
    note.style.opacity = Math.min(1, Math.max(0, 1 - (soft - 2) / 9)).toFixed(3);
  });

  return {
    resize(w, h) {
      width = w;
      height = h;
      const next = w / h < 0.8 ? DOWN : ACROSS;
      if (next !== layout) {
        layout = next;
        printed = texture(gl, print(layout, data.font, data.brand), {}, printed);
      }
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt, dt }: Frame) {
      const aspect = width / height, s = direct(p, aspect, layout), fov = (30 * Math.PI) / 180;
      realAt += (real - realAt) * (1 - Math.exp(-dt / 0.2));
      const eye: Vec3 = [s.eye[0] + tilt.x * 0.12, s.eye[1] - tilt.y * 0.08, s.eye[2]], ahead = unit(minus(s.look, eye)), right = unit(cross(ahead, [0, 0, 1])), up = cross(right, ahead);
      const focus = Math.hypot(...minus(s.look, eye)), tall = Math.tan(fov / 2), pose = hand(p, layout), view = times(lens(fov, aspect, 0.1, 60), gaze(eye, s.look, [0, 0, 1]));
      gl.disable(gl.DEPTH_TEST);
      desk.use();
      gl.uniform3f(desk.at("uEye"), ...eye);
      gl.uniform3f(desk.at("uRight"), ...right);
      gl.uniform3f(desk.at("uUp"), ...up);
      gl.uniform3f(desk.at("uAhead"), ...ahead);
      gl.uniform2f(desk.at("uLens"), tall * aspect, tall);
      gl.uniform2f(desk.at("uSize"), canvas.width, canvas.height);
      gl.uniform2f(desk.at("uStep"), ...layout.step);
      gl.uniform2f(desk.at("uSheet"), ...layout.half);
      gl.uniform1f(desk.at("uMiddle"), layout.middle);
      gl.uniform1f(desk.at("uFocus"), focus);
      gl.uniform1f(desk.at("uIris"), s.iris);
      gl.uniform1f(desk.at("uTime"), time);
      gl.uniform1f(desk.at("uReal"), realAt);
      gl.uniform1f(desk.at("uHead"), 1 - ease(p, [0.05, 0.12]));
      gl.uniform1fv(desk.at("uDone"), Array.from({ length: STEPS }, (_, i) => drawn(p, i)));
      const drop = [0.6, -0.72], end = [pose.at[0] + pose.way[0] * LONG, pose.at[1] + pose.way[1] * LONG, pose.at[2] + pose.way[2] * LONG];
      gl.uniform4f(desk.at("uShade"), pose.at[0] + drop[0] * pose.at[2], pose.at[1] + drop[1] * pose.at[2], end[0] + drop[0] * end[2], end[1] + drop[1] * end[2]);
      gl.uniform1f(desk.at("uPencil"), pose.down);
      bind(gl, desk, "uSketch", 0, sketches.made, gl.TEXTURE_2D_ARRAY);
      bind(gl, desk, "uPhoto", 1, photos.made, gl.TEXTURE_2D_ARRAY);
      bind(gl, desk, "uPrint", 2, printed);
      full.draw();

      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      pen.use();
      const side = unit(cross([0, 0, 1], pose.way)), over = cross(pose.way, side);
      gl.uniformMatrix4fv(pen.at("uView"), false, view);
      gl.uniform3f(pen.at("uTip"), ...pose.at);
      gl.uniform3f(pen.at("uX"), ...side);
      gl.uniform3f(pen.at("uY"), ...over);
      gl.uniform3f(pen.at("uZ"), ...pose.way);
      gl.uniform3f(pen.at("uEye"), ...eye);
      bind(gl, pen, "uPrint", 0, stamped);
      shape.draw();
      lay(view, focus, s.iris);
      const more = late || Math.abs(real - realAt) > 0.004;
      late = false;
      return more;
    },
    dispose() {},
  };
};

export default StoryboardScene;
