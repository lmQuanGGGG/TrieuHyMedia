import { slices, type Strip } from "./decode";
import { build, type Program } from "./gl";
import { bytes } from "./pack";
import { cross, dot, gaze, lens, minus, times, unit, type Mat4, type Vec3 } from "./space";

// Không gian dựng bằng Blender, kiểu "khối thật, màu từ hình đã dựng": khối của cả căn phòng, bên ngoài phủ bằng những tấm hình Cycles
// dựng kỹ ở từng chỗ máy sẽ đi qua. Đứng đúng chỗ dựng hình thì thấy y như hình; đi giữa hai chỗ thì mỗi điểm trên khối lấy màu từ mấy hình
// gần nhất nhìn thấy nó, nên gần xa lệch nhau như thật mà ánh sáng vẫn là ánh sáng đã tính sẵn.
// Khối: z hướng lên, đơn vị mét. Mỗi hình có thể gồm vài lớp (đèn phòng, đèn màn hình…) để trang tự cộng với cường độ tuỳ lúc.

type Box = readonly [min: Vec3, max: Vec3];
type MeshInfo = {
  vertices: number; triangles: number; position: number; index: number; wide: boolean; box: Box;
  /** Chỗ bắt đầu của màu dự phòng (3 byte mỗi đỉnh, mã hoá như hình): dùng ở chỗ không hình nào chụp tới. */
  color?: number;
};
export type Node = { mesh: number; kind: string; name: string; matrix: readonly number[]; station?: number };
export type Shot = {
  /** Tên tệp không đuôi; nhiều lớp thì mỗi lớp một tên. */
  file: readonly string[];
  /** Bộ hình: "d" khung ngang, "m" khung dọc, "fill" lấp chỗ khuất. */
  set: string;
  eye: Vec3;
  look: Vec3;
  /** Góc mở ngang (độ) và tỉ lệ ngang trên dọc. */
  fov: number;
  aspect: number;
  /** Độ phơi sáng đã nhân vào từng lớp lúc xuất hình. */
  exposure?: readonly number[];
  /** Đứng gần chỗ chụp tấm này thì những tấm nào thấy được nhiều nhất phần nó bỏ sót (số thứ tự trong `shots`), đo sẵn lúc gói cảnh. */
  help?: readonly number[];
};
/** Tệp `canh.json`, gói từ scene.json và views.json của phần dựng Blender. */
export type Sheet = {
  meshes: readonly MeshInfo[];
  nodes: readonly Node[];
  shots: readonly Shot[];
  /** Đường máy của từng bộ hình, và những tệp nên dùng khi máy đi trong từng đoạn; chỉ cảnh có đèn bật tắt mới cần. */
  path?: Readonly<Record<string, readonly { p: number; eye: Vec3; look: Vec3 }[]>>;
  segments?: Readonly<Record<string, readonly { p: readonly [number, number]; use: readonly string[] }[]>>;
};

/** Gọi đích danh một tấm hình cho lúc này, thay vì lấy mấy tấm gần nhất. */
export type Call = {
  /** Tên tệp không đuôi. */
  name: string;
  /** Cường độ của tấm này khi cộng vào màu. */
  gain: number;
  /** Phần của nó trong phép chia trung bình; 0 là lớp ánh sáng cộng thêm lên một tấm khác chụp cùng chỗ. */
  weight: number;
};

export type Look = {
  matrix: Mat4;
  eye: Vec3;
  /** Dời hẳn một món đi chỗ khác (ma trận), hoặc giấu nó (`null`); màu vẫn lấy theo chỗ cũ. */
  move?: (node: Node, index: number) => Mat4 | null | undefined;
  /** Món tròn đang xoay quanh trục đứng của nó (số thứ tự trong `nodes`): thành của nó giữ ánh sáng đứng yên. */
  round?: number;
  /** Danh sách hình phải dùng, xếp theo thứ tự quan trọng; bỏ trống thì lấy những hình chụp gần đây nhất. */
  calls?: readonly Call[];
  /** Đặt các biến riêng của cảnh. */
  set?: (program: Program) => void;
};

type Options = {
  /** Thư mục có canh.json, mesh.bin và các tệp hình. */
  folder: string;
  /** Thư mục con chứa hình, để máy nhỏ dùng bản nhẹ. */
  pictures?: string;
  /** Thư mục con chứa bản nhẹ (đúng cỡ ô hình lấp) của những khung khác: mượn chúng đi lấp chỗ khuất thì tải bản này. */
  light?: string;
  /** Bề ngang hình chính và hình lấp, đúng cỡ tệp. */
  size: number;
  fillSize?: number;
  set: string;
  layers?: number;
  /** Số hình chính và hình lấp giữ cùng lúc. */
  main?: number;
  fill?: number;
  /** Mượn thêm hình của các bộ khung khác làm hình lấp, cho cửa sổ rộng hơn hẳn khung đã dựng (máy tính bảng dựng đứng). */
  borrow?: boolean;
  /**
   * Khung trang rộng hơn hẳn khung hình (máy trượt ngang dọc một dãy dài): phần rìa lấy từ những tấm chụp ở xa, hình bù chỉ vào chỗ
   * không tấm chính nào thấy, và hai tấm giáp nhau tan vào nhau trên một dải rộng.
   */
  broad?: boolean;
  /** Vật có phần mảnh hơn một ô của bản đồ chiều sâu (dây, cuống lá), cần vẽ kỹ hơn vào bản đồ. */
  thin?: (node: Node) => boolean;
  /** Chỗ máy đứng lúc mở cảnh, để nạp trước đúng mấy hình ở đó. */
  start: Vec3;
  /** GLSL riêng của cảnh, phải có `vec3 finish(vec3 c[LAYERS], vec3 at, vec3 normal, int kind)`. */
  own: string;
  /** GLSL đổi màu của từng tấm (`c`) trước khi trộn, ví dụ giải về ánh sáng thật để cộng đèn cho đúng. */
  each?: string;
  /** Thứ tự các loại vật, để shader nhận `kind` là vị trí trong danh sách này. */
  kinds?: readonly string[];
};

const NEAR = 0.04, FAR = 90;

const VERTEX = `#version 300 es
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec4 aBase;
uniform mat4 uNode, uCamera, uMove;
// centroid: điểm ảnh nằm vắt ngang mép vật thì lấy chỗ ở trong mép, không thì vị trí văng ra ngoài vật và lấy nhầm màu nền.
centroid out vec3 vAt, vHere;
centroid out vec4 vBase;
invariant gl_Position;
void main() {
  vec4 at = uNode * vec4(aAt, 1.0), here = uMove * at;
  vAt = at.xyz;
  vHere = here.xyz;
  vBase = aBase;
  gl_Position = uCamera * here;
}`;

const BLANK = `#version 300 es
precision mediump float;
void main() {}`;

const fragment = (main: number, fill: number, layers: number, own: string, each: string, broad: boolean) => `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2DArray;
#define LAYERS ${layers}
centroid in vec3 vAt, vHere;
// Màu dự phòng gắn sẵn ở từng đỉnh; a = 0 là khối này không có.
centroid in vec4 vBase;
uniform sampler2DArray uPhoto, uDeep, uSpare, uSpareDeep;
uniform mat4 uShot[${main}], uFill[${fill}];
uniform float uShare[${main}], uGain[${main}], uPart[${main}], uHelp[${fill}];
uniform vec2 uGrain, uFillGrain;
uniform vec3 uEye, uFrom[${main}], uAside[${fill}];
uniform mat3 uRay[${main}], uFillRay[${fill}];
uniform int uKind, uRound;
out vec4 color;

float reach(float d) { return ${((2 * FAR * NEAR) / (FAR - NEAR)).toFixed(7)} / (${((FAR + NEAR) / (FAR - NEAR)).toFixed(7)} - (d * 2.0 - 1.0)); }

// Hình có nhìn thấy điểm này không. x: có thấy; y: thấy sạch, tức quanh đó không có vật nào đứng trước nó; z: vật đứng trước cách nó bao xa.
// lean: phía không bị vật nào đứng trước, tính theo khung hình; lùi về phía đó mà lấy màu thì không dính viền của vật ấy.
// Mặt nằm xiên thì chính nó đã xa gần khác nhau giữa hai điểm ảnh liền kề; phải trừ phần đó đi, không thì mặt bàn nhìn chéo bị tưởng là có vật che.
// Bản đồ chiều sâu do card vẽ nên gốc ở dưới, còn hình thì gốc ở trên.
vec3 see(sampler2DArray deep, float layer, vec2 uv, float far1, vec2 dot1, out vec2 lean) {
  uv.y = 1.0 - uv.y;
  vec2 gx = dFdx(uv), gy = dFdy(uv);
  float wx = dFdx(far1), wy = dFdy(far1), det = gx.x * gy.y - gx.y * gy.x;
  vec2 slope = abs(det) < 1e-14 ? vec2(0.0) : vec2(wx * gy.y - wy * gx.y, wy * gx.x - wx * gy.x) / det * dot1;
  slope = clamp(slope, -0.12 * far1, 0.12 * far1);
  float most = 0.0, least = 1e9, open = 0.0, bare = 0.0;
  lean = vec2(0.0);
  for (int i = 0; i < 5; i++) {
    vec2 off = i == 0 ? vec2(0.0) : vec2(i < 3 ? 1.6 : -1.6, (i & 1) == 0 ? 1.6 : -1.6);
    // Bản đồ ghi chiều sâu ở giữa ô, nên phần trừ tính từ giữa ô chứ không phải từ điểm đang xét.
    vec2 cell = floor(uv / dot1 + off) + 0.5;
    float q = reach(textureLod(deep, vec3(cell * dot1, layer), 0.0).r) - dot(slope, cell - uv / dot1);
    most = max(most, q);
    least = min(least, q);
    float clear = step(far1 - 0.02, q);
    if (i == 0) bare = clear;
    lean += off * clear;
    open += clear;
  }
  lean /= max(open, 1.0);
  // Vật che mảnh như sợi dây nằm đúng giữa, hai bên đều trống: tránh sang một bên.
  if (bare < 0.5 && dot(lean, lean) < 0.3) lean.x += 1.2;
  lean *= dot1 * vec2(0.7, -0.7);
  return vec3(step(far1, most + 0.004 + 0.0015 * far1), 1.0 - smoothstep(0.02, 0.045, far1 - least), max(0.0, far1 - least));
}

// Sát mép một vật đứng trước thì màu trong hình có thể lem màu vật đó. Nhìn từ gần chỗ chụp thì vết lem nằm khuất dưới chính vật ấy nên vẫn tin được;
// nhìn từ chỗ khác thì vết lem trượt ra thành một đường viền lơ lửng. Đây là góc nó trượt: quá một điểm ảnh thì lấy màu lùi ra khỏi mép, quá nửa độ thì thôi không dùng.
float slip(vec3 at, vec3 from, float far1, float gap) {
  vec3 off = from - uEye, ray = normalize(at - uEye);
  return gap * length(off - ray * dot(off, ray)) / (far1 * max(far1 - gap, 0.05));
}
float hold(float slid) { return 1.0 - smoothstep(0.004, 0.010, slid); }
float step1(float slid) { return smoothstep(0.0003, 0.0014, slid); }

// Chỗ chụp tấm hình và mắt người xem có ở cùng một phía của mặt này không. Khác phía thì tấm đó chụp mặt lưng (nắp máy tính, mặt ngoài chụp đèn),
// chỉ dùng tới khi không còn tấm nào khác.
float alike(vec3 at, vec3 normal, vec3 from) {
  float mine = dot(normal, uEye - at), theirs = dot(normal, normalize(from - at));
  return mix(0.00002, 1.0, smoothstep(-0.02, 0.01, mine < 0.0 ? -theirs : theirs));
}

// Tấm hình nhìn chỗ này rõ tới đâu so với mắt người xem: 1 là gần và thẳng ngang mắt trở lên, càng xa càng xiên thì càng nhoè, nên nhường tấm khác.
float fine(vec3 at, vec3 normal, vec3 from) {
  vec3 a = from - at, b = uEye - at;
  float theirs = abs(dot(normal, a)) / pow(dot(a, a), 1.5), mine = abs(dot(normal, b)) / pow(dot(b, b), 1.5), r = clamp(theirs / max(mine, 0.000001), 0.02, 1.0);
  return r * r;
}

// Bao nhiêu phần màu ở điểm này là mượn tạm vì không hình nào thấy (0 tới 1); phần riêng của cảnh có thể dựa vào đây để bớt lớp đèn mạnh.
float lent = 0.0;

${own}

vec3 each(vec3 c) { return ${each}; }

// Mượn màu cho điểm không hình nào thấy (khe sau lưng đồ vật, ngoài khung). Tìm theo vòng xoáy quanh đó những chỗ nằm trên cùng một mặt phẳng với nó,
// tức là cùng bức tường, cùng mặt sàn hay cùng mặt bàn, để khỏi vơ nhầm màu của vật đang che. same: tìm được nhiều hay ít.
void borrow(sampler2DArray photo, sampler2DArray deep, int k, mat4 shot, mat3 ray, vec3 from, vec3 at, vec3 normal, vec3 power, float lod, inout vec3 loan[LAYERS], inout float owed, inout float same) {
  vec4 c = shot * vec4(at, 1.0);
  if (power.x <= 0.0 || c.w < 0.05) return;
  vec2 uv = c.xy / c.w * 0.5 + 0.5, held = clamp(uv, 0.03, 0.97);
  float fair = alike(at, normal, from) / (1.0 + 40.0 * dot(uv - held, uv - held));
  for (int i = 0; i < ${broad ? 28 : 12}; i++) {
    float turn = float(i) * 2.4, out1 = ${broad ? "(0.0036 + 0.06 * length(uv - held))" : "0.012"} * float(i);
    vec2 to = clamp(held + out1 * vec2(cos(turn), sin(turn)), 0.02, 0.98);
    vec3 found = from + reach(textureLod(deep, vec3(to, float(k)), 0.0).r) * (ray * vec3(to * 2.0 - 1.0, 1.0));
    float close = fair / (1.0 + ${broad ? "0.06" : "0.3"} * float(i * i)), flush = exp(-abs(dot(normal, found - at)) / (0.004 + 0.006 * c.w)), w = power.x * close * (flush + 0.00004);
    for (int l = 0; l < LAYERS; l++) loan[l] += each(textureLod(photo, vec3(to.x, 1.0 - to.y, float(k * LAYERS + l)), lod).rgb) * (w * power.y);
    owed += w * power.z;
    same += close * flush;
  }
}

void main() {
  vec3 at = vAt, normal = normalize(cross(dFdx(vAt), dFdy(vAt))), turned = normalize(cross(dFdx(vHere), dFdy(vHere))), sum[LAYERS];
  // Núm tròn đang xoay: mặt trên xoay theo núm, còn thành núm thì chỗ nào cũng như nhau nên giữ ánh sáng đứng yên; lấy theo núm thì lòi ra phía sau lưng nó.
  if (uRound == 1 && abs(normal.z) < 0.7) { at = vHere; normal = turned; }
  for (int l = 0; l < LAYERS; l++) sum[l] = vec3(0.0);
  // whole: sức nặng nếu khung hình nào cũng rộng vô tận; cover: điểm này nằm sâu trong khung của một hình chính tới đâu (0 ngay mép, 1 hẳn bên trong).
  // front: có tấm nào chụp rõ đúng mặt đang nhìn không, hay chỉ có những tấm chụp mặt lưng của nó hoặc dính viền của vật đứng trước.
  // best: tấm hình chính thấy chỗ này rõ nhất thì rõ tới đâu, không kể nó chụp ở gần hay xa.
  float weight = 0.0, whole = 0.0, cover = 0.0, front = 0.0, best = 0.0;
  for (int k = 0; k < ${main}; k++) {
    vec4 c = uShot[k] * vec4(at, 1.0);
    vec2 uv = c.xy / c.w * 0.5 + 0.5;
    uv.y = 1.0 - uv.y;
    vec2 dx = dFdx(uv), dy = dFdy(uv), side = min(uv, 1.0 - uv);
    float inside = ${broad ? "smoothstep(0.0, 0.045, side.y) * pow(smoothstep(0.0, 0.2, side.x), 2.0)" : "smoothstep(0.0, 0.045, min(side.x, side.y))"};
    if (uShare[k] > 0.0 && c.w > 0.05 && inside > 0.0) {
      vec2 lean;
      vec3 s = see(uDeep, float(k), uv, c.w, uGrain, lean);
      // Thấy nhưng sát mép vật khác thì chỉ được nói nhỏ, để viền vật phía trước không in lên tường phía sau.
      float slid = slip(at, uFrom[k], c.w, s.z), still = hold(slid), facing = alike(at, normal, uFrom[k]), clear = s.x * (s.y + 0.0004 * still) * facing, seen = uShare[k] * clear, sharp = inside * fine(at, normal, uFrom[k]), w = seen * sharp;
      best = max(best, s.y * clear * sharp);
      whole += seen;
      if (w > 0.0 && facing > 0.5 && max(s.y, still) > 0.4) front = 1.0;
      cover = max(cover, inside * step(0.0001, ${broad ? "clear" : "seen"}));
      if (w > 0.0) {
        uv += lean * step1(slid);
        for (int l = 0; l < LAYERS; l++) sum[l] += each(textureGrad(uPhoto, vec3(uv, float(k * LAYERS + l)), dx, dy).rgb) * (w * uGain[k]);
        weight += w * uPart[k];
      }
    }
  }
  // Gần mép khung thì hình bù vào dần dần, không thì mắt thấy ngay một đường kẻ chỗ hai tấm giáp nhau.
  float edge = 0.3 * (1.0 - cover) * whole, helped = 0.0, spare = ${broad ? "0.002 * (1.0 - smoothstep(0.02, 0.25, best))" : "0.002"};
  if ((weight < 0.03 || cover < 0.999) && spare + edge > 0.0) {
    for (int k = 0; k < ${fill}; k++) {
      vec4 c = uFill[k] * vec4(at, 1.0);
      vec2 uv = c.xy / c.w * 0.5 + 0.5;
      uv.y = 1.0 - uv.y;
      vec2 side = min(uv, 1.0 - uv);
      float inside = smoothstep(0.0, 0.03, min(side.x, side.y));
      if (uHelp[k] > 0.0 && c.w > 0.05 && inside > 0.0) {
        vec2 lean;
        vec3 s = see(uSpareDeep, float(k), uv, c.w, uFillGrain, lean);
        float slid = slip(at, uAside[k], c.w, s.z), still = hold(slid), facing = alike(at, normal, uAside[k]), w = uHelp[k] * inside * s.x * (s.y + 0.02 * still) * (spare + edge) * facing * fine(at, normal, uAside[k]);
        if (w > 0.0 && facing > 0.5 && max(s.y, still) > 0.4) front = 1.0;
        if (w > 0.0) {
          uv += lean * step1(slid);
          for (int l = 0; l < LAYERS; l++) sum[l] += each(textureLod(uSpare, vec3(uv, float(k * LAYERS + l)), 0.0).rgb) * w;
          helped += w;
        }
      }
    }
  }
  weight += helped;
  // Không hình nào thấy: mượn màu quanh đó, đã nhoè. Ở mép khung cũng vào dần như hình bù, nhưng màu mượn thì nhoè nên chỉ được lấn vào sát mép:
  // ở đúng chỗ dựng hình, mép khung chính là mép màn hình.
  float need = weight < 0.00000001 ? 1.0 : helped < 0.0000001 ? 0.3 * whole * (1.0 - smoothstep(0.0, 0.03, cover)) : 0.0;
  if (need > 0.0 || front < 0.5) {
    vec3 loan[LAYERS];
    for (int l = 0; l < LAYERS; l++) loan[l] = vec3(0.0);
    float owed = 0.0, same = 0.0;
    for (int k = 0; k < ${main}; k++) borrow(uPhoto, uDeep, k, uShot[k], uRay[k], uFrom[k], at, normal, vec3(uShare[k], uGain[k], uPart[k]), 2.8, loan, owed, same);
    for (int k = 0; k < ${fill}; k++) borrow(uSpare, uSpareDeep, k, uFill[k], uFillRay[k], uAside[k], at, normal, vec3(uHelp[k], 1.0, 1.0), 2.0, loan, owed, same);
    owed = max(owed, 1e-20);
    // Chỉ có mặt lưng (lòng chụp đèn trắng mà hình chụp vỏ ngoài đen), hay chỉ có màu dính viền: mượn được màu ngay cạnh trên cùng mặt thì bỏ hẳn màu ấy đi.
    if (need < 1.0 && front < 0.5) need = 0.0;
    // Quanh đó không có chỗ nào cùng mặt phẳng mà thấy được thì màu mượn chỉ là màu của vật khác: thay bằng màu dự phòng của chính nó.
    if (vBase.a > 0.5) {
      float blind = 1.0 - smoothstep(0.02, 0.2, same);
      loan[0] = mix(loan[0] / owed, each(vBase.rgb), blind) * owed;
      same = max(same, 0.2 * blind);
    }
    float swap = need > 0.0 ? 0.0 : smoothstep(0.02, 0.12, same);
    if (swap > 0.0) {
      for (int l = 0; l < LAYERS; l++) sum[l] = mix(sum[l] / max(weight, 1e-20), loan[l] / owed, swap);
      weight = 1.0;
      lent = swap;
    } else if (need > 0.0) {
      need = need == 1.0 ? 1.0 : need / owed;
      for (int l = 0; l < LAYERS; l++) sum[l] += loan[l] * need;
      lent = owed * need / max(weight + owed * need, 1e-20);
      weight += owed * need;
    }
  }
  for (int l = 0; l < LAYERS; l++) sum[l] /= max(weight, 1e-20);
  color = vec4(finish(sum, at, normal, uKind), 1.0);
}`;

/** Máy ở `eye` nhìn vào `look`, ống kính của tấm hình đó. */
const shotCamera = ({ eye, look, fov, aspect }: Shot): Mat4 => {
  const tall = 2 * Math.atan(Math.tan((fov * Math.PI) / 360) / aspect);
  return times(lens(tall, aspect, NEAR, FAR), gaze(eye, look, [0, 0, 1]));
};

const shotRays = ({ eye, look, fov, aspect }: Shot): number[] => {
  const wide = Math.tan((fov * Math.PI) / 360), ahead = unit(minus(look, eye)), right = unit(cross(ahead, [0, 0, 1])), up = cross(right, ahead);
  return [...right.map((x) => x * wide), ...up.map((x) => (x * wide) / aspect), ...ahead];
};

/** Máy quay của cảnh: `tall` là góc mở dọc (radian), trục z hướng lên, cùng tầm gần xa với các bản đồ chiều sâu. */
export const camera = (eye: Vec3, look: Vec3, tall: number, aspect: number, shift: readonly [number, number] = [0, 0]): Mat4 =>
  times(lens(tall, aspect, NEAR, FAR, shift), gaze(eye, look, [0, 0, 1]));

/** Một dãy ô nhớ, mỗi ô giữ một tấm hình và bản đồ chiều sâu nhìn từ chỗ chụp tấm hình đó. */
type Rack = {
  photo: WebGLTexture;
  deep: WebGLTexture;
  wide: number;
  tall: number;
  deepWide: number;
  deepTall: number;
  /** Số bản của mỗi tấm, tấm gốc rồi tới các bản nhỏ đi một nửa. */
  levels: number;
  slots: { shot: number; ready: boolean }[];
  cameras: Float32Array;
  /** Chỗ chụp của từng tấm, và ba trục của máy (sang phải, lên trên, tới trước) đã nhân góc mở: đi từ một điểm trong hình ra chỗ của nó trong phòng. */
  eyes: Float32Array;
  rays: Float32Array;
};

/** Dời cả khung hình đi một chút trên màn (phần của nửa bề ngang và nửa bề cao). */
const nudge = (view: Mat4, x: number, y: number): Mat4 => {
  const to = new Float32Array(view);
  for (let i = 0; i < 16; i += 4) {
    to[i] += x * view[i + 3];
    to[i + 1] += y * view[i + 3];
  }
  return to;
};

const IDENTITY = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);

export type Views = Awaited<ReturnType<typeof views>>;

export async function views(gl: WebGL2RenderingContext, { folder, pictures = "views", light = pictures, size, fillSize = size, set, layers = 1, main = 4, fill = 3, borrow = false, broad = false, thin, start, own, each = "c", kinds = ["static", "tv", "glass", "sky"] }: Options) {
  const [sheet, raw] = await Promise.all([
    fetch(`${folder}/canh.json`).then((answer) => answer.json() as Promise<Sheet>),
    bytes(`${folder}/mesh.bin`),
  ]);
  const program = build(gl, VERTEX, fragment(main, fill, layers, own, each, broad)), depth = build(gl, VERTEX, BLANK);

  // ---- khối
  const store = gl.createBuffer(), corners = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, store);
  gl.bufferData(gl.ARRAY_BUFFER, raw, gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, corners);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, raw, gl.STATIC_DRAW);
  const shapes = sheet.meshes.map((info) => {
    const shape = gl.createVertexArray();
    gl.bindVertexArray(shape);
    gl.bindBuffer(gl.ARRAY_BUFFER, store);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, corners);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 6, info.position);
    if (info.color !== undefined) {
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.UNSIGNED_BYTE, true, 3, info.color);
    }
    return shape;
  });
  gl.bindVertexArray(null);
  // Khối không có màu dự phòng thì mọi đỉnh nhận giá trị này.
  gl.vertexAttrib4f(1, 0, 0, 0, 0);
  const nodes = sheet.nodes.map((node) => {
    const [lo, hi] = sheet.meshes[node.mesh].box;
    const matrix = times(new Float32Array(node.matrix), new Float32Array([hi[0] - lo[0], 0, 0, 0, 0, hi[1] - lo[1], 0, 0, 0, 0, hi[2] - lo[2], 0, lo[0], lo[1], lo[2], 1]));
    return { node, matrix, kind: Math.max(0, kinds.indexOf(node.kind)) };
  });
  /** Món này có nằm trong khung nhìn không: cả tám góc hộp cùng ở ngoài một mép thì bỏ. */
  const shown = (view: Mat4, matrix: Mat4) => {
    const out = [0, 0, 0, 0, 0];
    for (let i = 0; i < 8; i += 1) {
      const p = [0, 1, 2].map((a) => matrix[12 + a] + (i & 1 ? matrix[a] : 0) + (i & 2 ? matrix[4 + a] : 0) + (i & 4 ? matrix[8 + a] : 0));
      const [x, y, , w] = [0, 1, 2, 3].map((r) => view[r] * p[0] + view[4 + r] * p[1] + view[8 + r] * p[2] + view[12 + r]);
      out[0] += Number(x < -w);
      out[1] += Number(x > w);
      out[2] += Number(y < -w);
      out[3] += Number(y > w);
      out[4] += Number(w < NEAR);
    }
    return out.every((count) => count < 8);
  };
  const paint = (on: Program, view: Mat4, move?: Look["move"], round = -1, only?: (node: Node) => boolean) => {
    gl.uniformMatrix4fv(on.at("uCamera"), false, view);
    nodes.forEach(({ node, matrix, kind }, index) => {
      if (only && !only(node)) return;
      const to = move?.(node, index);
      if (to === null || !shown(view, to ? times(to, matrix) : matrix)) return;
      const info = sheet.meshes[node.mesh];
      gl.uniformMatrix4fv(on.at("uNode"), false, matrix);
      gl.uniformMatrix4fv(on.at("uMove"), false, to ?? IDENTITY);
      gl.uniform1i(on.at("uKind"), kind);
      gl.uniform1i(on.at("uRound"), Number(index === round));
      gl.bindVertexArray(shapes[node.mesh]);
      gl.drawElements(gl.TRIANGLES, info.triangles * 3, info.wide ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, info.index);
    });
    gl.bindVertexArray(null);
  };

  // ---- hình
  const target = gl.createFramebuffer(), big = gl.createFramebuffer(), half = gl.createFramebuffer(), store2 = (count: number, wide: number, aspect: number): Rack => {
    const tall = Math.round(wide / aspect), levels = Math.min(7, 1 + Math.floor(Math.log2(Math.max(wide, tall)))), deepWide = wide > 1600 ? 1536 : Math.min(1024, wide), deepTall = Math.round(deepWide / aspect);
    const photo = gl.createTexture(), deep = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, photo);
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, levels, gl.RGBA8, wide, tall, count * layers);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, deep);
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.DEPTH_COMPONENT24, deepWide, deepTall, count);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return { photo, deep, wide, tall, deepWide, deepTall, levels, slots: Array.from({ length: count }, () => ({ shot: -1, ready: false })), cameras: new Float32Array(16 * count), eyes: new Float32Array(3 * count), rays: new Float32Array(9 * count) };
  };
  const inSet = (name: string) => sheet.shots.map((shot, index) => ({ shot, index })).filter(({ shot }) => shot.set === name);
  const spare = borrow ? sheet.shots.map((shot, index) => ({ shot, index })).filter(({ shot }) => shot.set !== set) : inSet("fill"), named = new Map(sheet.shots.map((shot, index) => [shot.file[0], index]));
  /** Đang ở đúng cỡ hình của bộ nào; đổi khung ngang sang dọc thì gọi `use`. */
  let current = set;
  let gone = false, chosen = inSet(set), rack = store2(main, size, chosen[0].shot.aspect);
  const extra = store2(fill, spare.length || chosen.some(({ shot }) => shot.help) ? fillSize : 4, spare[0]?.shot.aspect ?? 1);

  /** Hình đã giải nén, chờ tới lượt đưa lên card, mỗi khung hình vài việc để cuộn không khựng. Việc nặng trả về `true`: làm xong thì nghỉ tới khung sau. */
  const waiting: (() => boolean)[] = [];
  /** Tệp hình giữ nguyên dạng nén cho nhẹ bộ nhớ, tới lúc cần mới giải. */
  const known = new Map<string, Promise<Blob>>();
  const fetchShot = ({ file, set: from }: Shot, aside: boolean) => Promise.all(file.slice(0, layers).map((name) => {
    const src = `${folder}/${aside && from !== current && from !== "fill" ? light : pictures}/${name}.webp`;
    const coming = known.get(src) ?? fetch(src).then((answer) => {
      if (!answer.ok) throw new Error(`Thiếu hình: ${src}`);
      return answer.blob();
    });
    known.set(src, coming);
    coming.catch(() => known.delete(src));
    return coming;
  }));
  const lay = (to: Rack, layer: number, { from, image }: Strip) => {
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, to.photo);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, from, layer, image.width, image.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, image);
  };
  /** Tạo các bản nhỏ của đúng một tấm. `generateMipmap` làm lại cho cả chồng, tức gấp nhiều lần việc cần làm mỗi khi thêm một tấm. */
  const shrink = ({ photo, wide, tall, levels }: Rack, layer: number) => {
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, big);
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, half);
    for (let level = 1; level < levels; level += 1) {
      gl.framebufferTextureLayer(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, photo, level - 1, layer);
      gl.framebufferTextureLayer(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, photo, level, layer);
      gl.blitFramebuffer(0, 0, Math.max(1, wide >> (level - 1)), Math.max(1, tall >> (level - 1)), 0, 0, Math.max(1, wide >> level), Math.max(1, tall >> level), gl.COLOR_BUFFER_BIT, gl.LINEAR);
    }
  };
  /** Mọi dải đã lên đủ: tạo bản thu nhỏ, vẽ bản đồ chiều sâu từ chỗ chụp. */
  const settle = (to: Rack, slot: number, shot: Shot) => {
    for (let layer = 0; layer < layers; layer += 1) shrink(to, slot * layers + layer);
    const view = shotCamera(shot), before = gl.getParameter(gl.VIEWPORT) as Int32Array;
    gl.bindFramebuffer(gl.FRAMEBUFFER, target);
    gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, to.deep, 0, slot);
    gl.drawBuffers([gl.NONE]);
    gl.viewport(0, 0, to.deepWide, to.deepTall);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);
    gl.depthFunc(gl.LESS);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    depth.use();
    paint(depth, view);
    // Dây, cuống lá mảnh hơn một ô thì lần vẽ nào cũng có chỗ lọt qua khe: vẽ thêm bốn lần, mỗi lần lệch nửa ô về một góc.
    // Bốn bản lệch lùi ra sau chừng một phân, không thì chính món đó bị tưởng là đang nấp sau bản lệch của mình.
    if (thin) {
      gl.enable(gl.POLYGON_OFFSET_FILL);
      gl.polygonOffset(1, 1800);
      for (let i = 0; i < 4; i += 1) paint(depth, nudge(view, (i & 1 ? 1 : -1) / to.deepWide, (i & 2 ? 1 : -1) / to.deepTall), undefined, -1, thin);
      gl.disable(gl.POLYGON_OFFSET_FILL);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(before[0], before[1], before[2], before[3]);
    to.cameras.set(view, slot * 16);
    to.eyes.set(shot.eye, slot * 3);
    to.rays.set(shotRays(shot), slot * 9);
  };
  const load = async (to: Rack, slot: number, index: number, now: boolean) => {
    const at = to.slots[slot], shot = sheet.shots[index];
    at.shot = index;
    at.ready = false;
    try {
      const pictures = await Promise.all((await fetchShot(shot, to === extra)).map((file) => slices(file, to.wide, to.tall))), wanted = () => !gone && at.shot === index;
      const jobs: (() => boolean)[] = pictures.flatMap((strips, layer) => strips.map((strip) => () => {
        if (wanted()) lay(to, slot * layers + layer, strip);
        strip.image.close();
        return false;
      }));
      jobs.push(() => {
        if (!wanted()) return false;
        settle(to, slot, shot);
        at.ready = true;
        return true;
      });
      if (now) jobs.forEach((job) => job());
      else waiting.push(...jobs);
    } catch (reason) {
      // Thiếu một tấm thì các tấm khác vẫn đỡ được, nhưng phải báo để còn biết vì sao cảnh kém nét.
      console.warn(reason);
      if (at.shot === index) at.shot = -1;
    }
  };
  /** Lệch ngang so với chỗ chụp mới làm hình xô nhau; tiến lùi dọc hướng nhìn thì xô ít hơn. */
  const away = (shot: Shot, eye: Vec3) => {
    const ahead = unit(minus(shot.look, shot.eye)), off = minus(eye, shot.eye), along = dot(off, ahead);
    return Math.hypot(Math.sqrt(Math.max(0, dot(off, off) - along * along)), along * 0.4);
  };
  /** Hình lấp hợp với chỗ này: gần chỗ máy đang nhìn vào và cùng hướng. */
  const aside = (shot: Shot, eye: Vec3) => {
    const off = minus(shot.look, eye);
    return Math.hypot(...off) * 0.4 + Math.hypot(...minus(shot.eye, eye)) * 0.6;
  };
  const nearest = (from: readonly { shot: Shot; index: number }[], eye: Vec3, far: (shot: Shot, eye: Vec3) => number) =>
    from.map(({ shot, index }) => ({ index, d: far(shot, eye) })).sort((a, b) => a.d - b.d).map(({ index }) => index);
  /**
   * Hình bù cho chỗ này. Xen kẽ danh sách của hai hình chính gần nhất nên đi từ hình này sang hình kia vẫn là chừng ấy tấm,
   * không tấm nào phải nạp lại giữa đường. Cảnh chưa đo thì lấy hình lấp gần nhất.
   */
  const helpers = (eye: Vec3) => {
    const [one = [], two = []] = nearest(chosen, eye, away).slice(0, 2).map((index) => sheet.shots[index].help ?? []);
    const mixed = Array.from({ length: Math.max(one.length, two.length) }, (_, n) => [one[n], two[n]]).flat().filter((index) => index !== undefined);
    return [...new Set([...mixed, ...nearest(spare, eye, aside)])].filter((index) => !rack.slots.some(({ shot }) => shot === index));
  };
  /** Cho những tấm trong danh sách vào ô, tấm nào đang ngồi sẵn thì thôi; ô thừa giữ tấm cũ. */
  const seat = (to: Rack, list: readonly number[], now = false) => {
    const wanted = list.slice(0, to.slots.length), jobs: Promise<void>[] = [];
    for (const index of wanted) {
      if (to.slots.some((slot) => slot.shot === index)) continue;
      const free = to.slots.findIndex((slot) => slot.shot < 0 || !wanted.includes(slot.shot));
      if (free >= 0) jobs.push(load(to, free, index, now));
    }
    return Promise.all(jobs);
  };
  /** Máy đang đứng gần tấm chính thứ mấy; tải trước tới mấy tấm nữa; những tấm đã gọi; số tệp đang tải cùng lúc. */
  let place = 0, reach = -1, lanes = 0;
  const called = new Set<number>();
  /** Những tấm nên có sẵn trong máy, gần trước xa sau: đường phía trước đáng lo hơn đường đã qua, tấm chính đáng lo hơn hình bù của nó. */
  const ahead = () => chosen.flatMap(({ shot, index }, i) => {
    const far = i < place ? (place - i) * 3 : i - place;
    if (far > reach) return [];
    return [{ index, far, aside: false }, ...(shot.help ?? nearest(spare, shot.eye, aside).slice(0, fill)).map((other) => ({ index: other, far: far + 1.5, aside: true }))];
  }).sort((a, b) => a.far - b.far);
  const lane = async () => {
    for (;;) {
      const next = gone ? undefined : ahead().find(({ index }) => !called.has(index));
      if (!next) break;
      called.add(next.index);
      await fetchShot(sheet.shots[next.index], next.aside).catch(() => undefined);
    }
    lanes -= 1;
  };
  const stock = () => {
    for (let free = 3 - lanes; free > 0 && reach >= 0; free -= 1) {
      lanes += 1;
      void lane();
    }
  };
  const first = seat(rack, nearest(chosen, start, away), true);
  await Promise.all([first, seat(extra, helpers(start), true)]);

  const share = new Float32Array(main), gain = new Float32Array(main).fill(1), part = new Float32Array(main).fill(1), help = new Float32Array(fill);
  return {
    sheet,
    program,
    /** Đổi sang bộ hình khác (khung dọc, khung ngang), `wide` là bề ngang tệp của bộ đó. */
    use(name: string, eye: Vec3, wide = size) {
      if (name === current) return;
      current = name;
      chosen = inSet(name);
      called.clear();
      gl.deleteTexture(rack.photo);
      gl.deleteTexture(rack.deep);
      rack = store2(main, wide, chosen[0].shot.aspect);
      void seat(rack, nearest(chosen, eye, away), true);
    },
    /**
     * Tải trước hình về máy để cuộn tới đâu có sẵn tới đó, bắt đầu từ chỗ máy đang đứng. `far` là chỉ lo trước chừng ấy tấm trên đường:
     * điện thoại hay chạy mạng di động, người xem dừng ở đầu trang thì không việc gì phải tải cả quãng đường. Bỏ trống thì tải dần cho hết.
     */
    warm(far = Infinity) {
      reach = far;
      stock();
    },
    /** Còn hình đang chờ đưa lên card không; còn thì cảnh phải vẽ tiếp. */
    get busy() { return waiting.length > 0 || rack.slots.some((slot) => slot.shot >= 0 && !slot.ready); },
    draw({ matrix, eye, move, round, calls, set: more }: Look) {
      const near = nearest(chosen, eye, away), at = chosen.findIndex(({ index }) => index === near[0]);
      if (at !== place) {
        place = at;
        stock();
      }
      void seat(rack, calls ? calls.flatMap(({ name }) => named.get(name) ?? []) : near);
      void seat(extra, helpers(eye));
      for (let done = 0, until = performance.now() + 4; done < 4 && waiting.length && performance.now() < until; done += 1) if (waiting.shift()?.()) break;
      let least = Infinity;
      const wanted = rack.slots.map(({ shot, ready }) => ready && (!calls || calls.some(({ name }) => named.get(name) === shot)));
      // Vừa nhảy tới chỗ mới, chưa tấm nào kịp về: tạm dùng những tấm đang có chứ không để tối đen.
      const shown = wanted.some(Boolean) ? wanted : rack.slots.map(({ ready }) => ready);
      rack.slots.forEach(({ shot }, k) => { if (shown[k]) least = Math.min(least, away(sheet.shots[shot], eye)); });
      rack.slots.forEach(({ shot }, k) => {
        const call = calls?.find(({ name }) => named.get(name) === shot);
        share[k] = shown[k] ? ((least + 0.02) / (away(sheet.shots[shot], eye) + 0.02)) ** 3 : 0;
        gain[k] = call?.gain ?? 1;
        part[k] = call?.weight ?? 1;
        // Lớp đèn đang tắt thì khỏi đọc hình.
        if (!gain[k] && !part[k]) share[k] = 0;
      });
      extra.slots.forEach(({ ready }, k) => { help[k] = ready ? 1 : 0; });

      gl.enable(gl.DEPTH_TEST);
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      // Vẽ chiều sâu trước để mỗi điểm ảnh chỉ phải tính màu một lần.
      gl.depthMask(true);
      gl.depthFunc(gl.LESS);
      gl.colorMask(false, false, false, false);
      depth.use();
      paint(depth, matrix, move);
      gl.colorMask(true, true, true, true);
      gl.depthFunc(gl.LEQUAL);
      program.use();
      [["uPhoto", rack.photo], ["uDeep", rack.deep], ["uSpare", extra.photo], ["uSpareDeep", extra.deep]].forEach(([name, made], unit1) => {
        gl.activeTexture(gl.TEXTURE0 + unit1);
        gl.bindTexture(gl.TEXTURE_2D_ARRAY, made as WebGLTexture);
        gl.uniform1i(program.at(name as string), unit1);
      });
      gl.uniformMatrix4fv(program.at("uShot"), false, rack.cameras);
      gl.uniformMatrix4fv(program.at("uFill"), false, extra.cameras);
      gl.uniform3fv(program.at("uFrom"), rack.eyes);
      gl.uniform3fv(program.at("uAside"), extra.eyes);
      gl.uniformMatrix3fv(program.at("uRay"), false, rack.rays);
      gl.uniformMatrix3fv(program.at("uFillRay"), false, extra.rays);
      gl.uniform1fv(program.at("uShare"), share);
      gl.uniform1fv(program.at("uGain"), gain);
      gl.uniform1fv(program.at("uPart"), part);
      gl.uniform1fv(program.at("uHelp"), help);
      gl.uniform2f(program.at("uGrain"), 1 / rack.deepWide, 1 / rack.deepTall);
      gl.uniform2f(program.at("uFillGrain"), 1 / extra.deepWide, 1 / extra.deepTall);
      gl.uniform3f(program.at("uEye"), ...eye);
      more?.(program);
      paint(program, matrix, move, round);
      gl.depthFunc(gl.LESS);
    },
    dispose() {
      gone = true;
      waiting.splice(0).forEach((job) => job());
    },
  };
}
