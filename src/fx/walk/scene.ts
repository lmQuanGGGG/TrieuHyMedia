import { ease, mix, seg } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, sheet, texture } from "../gl";
import { clouds } from "../noise";
import type { Frame, Make } from "../stage";
import { MOVES } from "./beats";

// Đi trong ảnh thật. Mỗi tấm ảnh phòng được chiếu ngược lên một cái hộp đúng kích thước căn phòng (tường, sàn, trần),
// bàn ghế và đèn tách ra đứng đúng chỗ của nó. Máy đứng ở chỗ người chụp thì thấy y nguyên tấm ảnh, dời máy đi thì mọi thứ có trước có sau.
// Chỗ bị đồ vật che và chỗ ảnh không chụp tới (sàn ngay dưới chân) đã lấp sẵn bằng chính hoạ tiết sàn, gạch của phòng đó.
// Bốn phòng xếp cạnh nhau như nhà cắt đôi, giữa các phòng là sàn bê tông và tường gạch có bề dày.

export type WalkData = {
  /** Bốn ảnh 1448 × 1086: sân trước, góc cà phê, tầng trên, văn phòng. */
  photos: readonly [string, string, string, string];
  /** Cùng bốn ảnh đã bỏ đồ vật, xếp 2 × 2. */
  empty: string;
  /** Mặt nạ đồ vật 2 × 2: đỏ là số thứ tự × 40, lục là độ đậm, lam là vùng cần thay nền. */
  things: string;
  /** Phần gần chân 2 × 2: sàn góc cà phê, tầng trên, văn phòng (cách máy 4,4 m tới 1 m), tường gạch văn phòng (3,4 m tới 0,5 m). */
  near: string;
  /** Ghế dài ngoài sân đã vá chỗ bị chậu cây và bàn thấp che. */
  sofa: string;
};

type Pair = readonly [number, number];
type Room = {
  /** Chỗ người chụp đứng, tính bằng mét trong toà nhà. */
  eye: readonly [number, number, number];
  /** Điểm tụ trên ảnh, px. */
  vanish: Pair;
  /** Hộp phòng quanh chỗ đứng: trái, sàn, tường sau; phải, trần. */
  low: readonly [number, number, number];
  high: Pair;
  /** Đồ vật từ xa tới gần: [số thứ tự, mặt phẳng]. Số dương là tấm đứng cách máy bấy nhiêu mét, số âm là mặt bàn ở độ cao đó. */
  things: readonly Pair[];
  /** Tâm khung hình trên ảnh: màn ngang [x, y], màn dọc x. */
  frame: readonly [number, number, number];
};

const FACADE = -8.2, STAND = FACADE - 0.2, FRONT = STAND - 1.3, PHOTO = [1448, 1086] as const;
const ROOMS: readonly [Room, Room, Room, Room] = [
  { eye: [0, 0, 0], vanish: [760, 545], low: [-5, -1.5, FACADE], high: [5.25, 1.3], things: [[1, 4.8], [3, 3.7], [2, 3.25]], frame: [470, 590, 610] },
  { eye: [-0.75, 0.36, STAND], vanish: [748, 431], low: [-3.61, -1.86, -9.95], high: [3.5, 1.78], things: [[5, 4.9], [4, 4.55], [3, -1.11], [2, 3.75], [1, 3]], frame: [724, 530, 748] },
  { eye: [-0.75, 4.3, STAND], vanish: [790, 442], low: [-3.4, -1.71, -8], high: [1.46, 3.26], things: [[2, -0.95], [3, 2.85], [1, 2.5]], frame: [724, 560, 740] },
  { eye: [3.48, 4.19, STAND], vanish: [765, 455], low: [-2.39, -1.6, -8.9], high: [2.36, 1.22], things: [[6, 4], [4, -0.85], [2, 3.25], [3, 3.2], [1, 2.6], [5, 2.35]], frame: [724, 530, 620] },
];

const SCENE = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec2 vUv;
uniform sampler2DArray uPhotos, uEmpty, uThings, uNear;
uniform sampler2D uNoise, uSofa;
uniform vec3 uEye, uShade;
uniform vec2 uLens, uAim, uVanish[4], uHigh[4];
uniform vec3 uStand[4], uLow[4];
uniform vec2 uItem[24];
uniform float uLight[4], uTime, uTall;
out vec4 color;
${FILMIC}
const vec2 PHOTO = vec2(1448.0, 1086.0);

vec2 onPhoto(int i, vec3 p) { return (uVanish[i] + 1000.0 * vec2(p.x, -p.y) / max(-p.z, 0.01)) / PHOTO; }

/** Ảnh nhìn từ xa thì phải lấy bậc nhỏ hơn cho khỏi rối. */
float level(float spread, float t, float deep) { return max(log2(1000.0 * spread * t / max(deep, 0.05)) - 0.35, 0.0); }
/** Tường, sàn, trần. Chỗ nào tấm ảnh không chụp tới thì dùng phần gần chân đã lấp sẵn, không có nữa thì soi gương phần kề bên. */
vec3 shell(int i, vec3 o, vec3 d, float spread, out float t) {
  vec3 far = vec3(d.x > 0.0 ? uHigh[i].x : uLow[i].x, d.y > 0.0 ? uHigh[i].y : uLow[i].y, uLow[i].z), hit = (far - o) / d;
  t = min(hit.z, min(hit.x, hit.y));
  vec3 p = o + d * t;
  vec2 reach = 1000.0 * abs(p.xy) / vec2(p.x > 0.0 ? PHOTO.x - uVanish[i].x : uVanish[i].x, p.y < 0.0 ? PHOTO.y - uVanish[i].y : uVanish[i].y);
  float least = max(reach.x, reach.y) * 1.004, deep = -p.z, beyond = clamp((least - deep) / max(least, 0.01), 0.0, 1.0);
  if (deep < least) p.z = -min(2.0 * least - deep, -uLow[i].z);
  vec2 uv = onPhoto(i, p);
  vec3 c = textureLod(uPhotos, vec3(uv, i), level(spread, t, -p.z)).rgb, bare = textureLod(uEmpty, vec3(uv, i), 0.0).rgb;
  c = mix(c, bare, textureLod(uThings, vec3(uv, i), 0.0).b);
  bool ground = d.y < 0.0 && t == hit.y, brick = i == 3 && d.x < 0.0 && t == hit.x;
  if (i > 0 && (ground || brick) && deep < least + 0.2) {
    vec3 at = ground ? vec3((p.x - uLow[i].x) / (uHigh[i].x - uLow[i].x), (4.4 - deep) / 3.4, i - 1) : vec3((3.4 - deep) / 2.9, (uHigh[i].y - p.y) / 2.82, 3.0);
    at.y = 1.0 - abs(1.0 - at.y);
    vec3 close = textureLod(uNear, at, max(log2(spread * t * 170.0 / mix(1.0, abs(d.y), 0.5)), 0.0)).rgb;
    if (at.y > -0.02 && at.x > -0.02) {
      c = mix(close, c, smoothstep(least - 0.02, least + 0.16, deep));
      beyond = 0.0;
    }
  }
  return undevelop(c) * (1.0 - 0.45 * beyond);
}
/** Bàn ghế, đèn: mỗi món là một tấm đứng hoặc một mặt bàn, chỉ hiện phần ảnh thuộc về nó. */
vec3 furniture(int i, vec3 o, vec3 d, float spread, float t, vec3 c) {
  for (int k = 0; k < 6; k++) {
    vec2 item = uItem[i * 6 + k];
    if (item.x < 0.5) break;
    float at = item.y > 0.0 ? (-item.y - o.z) / d.z : (item.y - o.y) / min(d.y, -1e-4);
    if (at < 0.02 || at > t) continue;
    vec3 p = o + d * at;
    vec2 uv = onPhoto(i, p);
    if (i == 0 && k == 0) {
      vec2 on = (uv * PHOTO - vec2(205.0, 692.0)) / vec2(464.0, 176.0);
      vec4 sofa = textureLod(uSofa, on, 0.0);
      if (all(greaterThan(on, vec2(0.0))) && all(lessThan(on, vec2(1.0)))) c = mix(c, undevelop(sofa.rgb), sofa.a);
      continue;
    }
    if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) continue;
    vec4 tag = textureLod(uThings, vec3(uv, i), 0.0);
    float id = texelFetch(uThings, ivec3(uv * PHOTO * 0.5, i), 0).r * 255.0 / 40.0;
    if (abs(id - item.x) < 0.3) c = mix(c, undevelop(textureLod(uPhotos, vec3(uv, i), level(spread, at, -p.z)).rgb), smoothstep(0.08, 0.92, tag.g));
  }
  return c;
}
vec3 room(int i, vec3 eye, vec3 d, float spread) {
  vec3 o = eye - uStand[i];
  float t;
  vec3 c = shell(i, o, d, spread, t);
  return furniture(i, o, d, spread, t, c) * uLight[i];
}

/** Khoảng cách từ một điểm trên mặt cắt tới ô phòng, âm là nằm trong ô. */
float gap(int i, vec2 q) {
  vec2 a = uStand[i].xy + uLow[i].xy, b = uStand[i].xy + uHigh[i], away = max(a - q, q - b);
  return max(away.x, away.y);
}
vec2 dice(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
/** Sỏi đá trong lòng bê tông vừa cắt: mỗi ô một viên méo mó, màu mỗi viên mỗi khác. */
vec3 gravel(vec2 q, float size, vec3 mortar, float soft) {
  vec2 cell = floor(q / size), at = fract(q / size);
  vec3 c = mortar;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 id = cell + vec2(x, y), r = dice(id), away = at - vec2(x, y) - 0.25 - 0.5 * r;
    float turn = r.x * 6.28, angle = atan(away.y, away.x), big = 0.16 + 0.26 * r.y;
    away = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * away * vec2(1.0, 1.0 + 0.7 * r.x);
    float edge = length(away) - big * (1.0 + 0.12 * sin(angle * 3.0 + turn) + 0.07 * sin(angle * 7.0 - turn * 2.0));
    vec3 stone = mix(vec3(0.16, 0.155, 0.15), mix(vec3(0.40, 0.36, 0.31), vec3(0.26, 0.20, 0.16), r.x), step(0.4, r.y)) * (0.75 + 0.5 * r.x);
    c = mix(stone, c, smoothstep(-soft / size, soft / size, edge));
  }
  return c;
}
/** Mặt cắt của toà nhà: sàn nhiều lớp giữa hai tầng, tường gạch giữa hai phòng. */
vec3 section(vec2 q, float spread) {
  vec4 rough = texture(uNoise, q * 0.9), fine = texture(uNoise, q * 4.3);
  float floorTop = uStand[2].y + uLow[2].y, roof = uStand[1].y + uHigh[1].y, soft = spread * 0.7 + 0.0008, wall = uStand[2].x + uHigh[2].x;
  // Gạch lấy từ chính bức tường trong ảnh văn phòng.
  vec3 c = undevelop(textureLod(uNear, vec3(0.42 + (q.x - wall) / 2.9, 0.62 - (q.y - 4.2) / 2.82, 3.0), max(log2(spread * 350.0), 0.0)).rgb) * 3.2;
  c = mix(vec3(0.40, 0.38, 0.35) * (0.85 + 0.3 * fine.g), c, smoothstep(0.014 - soft, 0.014 + soft, q.x - wall));
  if (q.y < floorTop && q.y > roof) {
    float h = q.y - roof;
    vec3 mortar = vec3(0.29, 0.275, 0.25) * (0.7 + 0.45 * rough.r + 0.3 * fine.g);
    c = gravel(q + 3.7, 0.021, gravel(q, 0.047, mortar, soft), soft);
    c *= 1.0 - 0.6 * smoothstep(0.70, 0.76, texture(uNoise, q.yx * 13.7).b);
    // Hai hàng cốt thép.
    vec2 bar = vec2(mod(q.x, 0.155) - 0.0775, abs(h - 0.255) - 0.082);
    float steel = length(bar);
    c = mix(mix(vec3(0.05, 0.04, 0.035), vec3(0.34, 0.31, 0.28), smoothstep(0.0075, 0.002, length(bar - vec2(-0.002, 0.002)))), c, smoothstep(0.0085 - soft, 0.0085 + soft, steel));
    // Trần thạch cao đen, khoảng hở phía trên có thanh treo.
    float hollow = smoothstep(0.026 - soft, 0.026 + soft, h) * smoothstep(0.135 + soft, 0.135 - soft, h), rail = abs(h - 0.052) - 0.013;
    c = mix(c, vec3(0.012), hollow);
    c = mix(c, vec3(0.20, 0.205, 0.21), hollow * smoothstep(0.0035 + soft, 0.0035 - soft, abs(rail)));
    c = mix(c, vec3(0.16), hollow * smoothstep(0.003 + soft, 0.003 - soft, abs(mod(q.x + 0.3, 0.62) - 0.31)) * step(0.052, h));
    c = mix(vec3(0.045), c, smoothstep(0.026 - soft, 0.026 + soft, h));
    // Vữa cán nền rồi tới gỗ.
    c = mix(c, vec3(0.46, 0.44, 0.40) * (0.75 + 0.35 * fine.g), smoothstep(0.385 - soft, 0.385 + soft, h));
    c = mix(c, vec3(0.42, 0.24, 0.115) * (0.55 + 0.8 * texture(uNoise, q * vec2(0.6, 11.0)).g), smoothstep(0.430 - soft, 0.430 + soft, h));
    c *= 1.0 - 0.6 * smoothstep(0.004 + soft, 0.0, abs(h - 0.430));
  }
  // Ánh sáng trong phòng gần nhất tràn ra mép.
  int near = 1;
  for (int i = 2; i < 4; i++) if (gap(i, q) < gap(near, q)) near = i;
  vec2 a = uStand[near].xy + uLow[near].xy, b = uStand[near].xy + uHigh[near], hold = clamp(q, a + 0.12, b - 0.12) - uStand[near].xy;
  vec3 spill = undevelop(textureLod(uPhotos, vec3(clamp(onPhoto(near, vec3(hold, -4.2)), 0.02, 0.98), near), 6.5).rgb) * uLight[near];
  float away = max(gap(near, q), 0.0);
  return c * (vec3(0.135, 0.130, 0.125) + (spill * 1.4 + 0.16) * exp(-away * 8.0)) + spill * 0.08 * exp(-away * 60.0);
}

vec3 look(vec3 d, float spread) {
  if (uEye.z > ${FACADE.toFixed(2)}) {
    // Còn ngoài sân: nhìn qua cửa kính thấy căn phòng thật phía sau.
    float t;
    vec3 c = shell(0, uEye, d, spread, t), p = uEye + d * t;
    if (p.z < ${FACADE.toFixed(2)} + 0.01 && p.x > -3.18 && p.x < 0.72 && p.y > -1.49 && p.y < 0.79) {
      float soft = spread * t * 0.8, bar = 1.0;
      for (int k = 0; k < 5; k++) bar = min(bar, abs(p.x - (k == 0 ? -3.17 : k == 1 ? -2.62 : k == 2 ? -1.894 : k == 3 ? -0.349 : 0.70)) - 0.031);
      bar = min(bar, min(0.79 - p.y - 0.045, p.y + 1.49 - 0.07));
      vec3 inside = room(1, uEye, d, spread), ghost = undevelop(textureLod(uPhotos, vec3(1.0 - onPhoto(0, p).x, onPhoto(0, p).y * 0.7, 0), 4.0).rgb);
      c = mix(vec3(0.012, 0.011, 0.010), inside * 0.96 + ghost * 0.018, smoothstep(-soft, soft, bar));
    }
    return furniture(0, uEye, d, spread, t, c) * uLight[0];
  }
  float cut = (${FRONT.toFixed(2)} - uEye.z) / d.z;
  vec2 q = cut > 0.0 ? uEye.xy + d.xy * cut : uEye.xy;
  for (int i = 1; i < 4; i++) if (gap(i, q) < 0.0) return room(i, uEye, d, spread);
  return section(q, spread * max(cut, 0.0));
}

void main() {
  vec2 pixel = fwidth(vUv), s = vUv * 2.0 - 1.0;
  float spread = pixel.y * 2.0 * uLens.y;
  vec3 c = vec3(0.0);
  // Hai mẫu chéo cho mép tường và đồ vật khỏi răng cưa.
  for (int k = 0; k < 2; k++) {
    vec2 j = (k == 0 ? vec2(-0.25, 0.25) : vec2(0.25, -0.25)) * pixel * 2.0;
    vec3 one = look(normalize(vec3((s + j) * uLens + uAim, -1.0)), spread);
    c += one / (1.0 + max(one.r, max(one.g, one.b)));
  }
  c *= 0.5;
  c /= max(1.0 - max(c.r, max(c.g, c.b)), 0.02);
  float shade = uTall > 0.5 ? smoothstep(uShade.x, uShade.x - 0.26, vUv.y) : smoothstep(uShade.x, uShade.x - 0.46, vUv.x + uShade.z * smoothstep(0.35, 1.0, vUv.y));
  vec2 v = vUv - 0.5;
  c *= (1.0 - uShade.y * shade) * (1.0 - 0.45 * dot(v, v));
  color = vec4(develop(c) + grain(gl_FragCoord.xy + fract(uTime) * 53.0) * 0.012, 1.0);
}`;

/** Chồng nhiều ảnh cùng cỡ thành một texture nhiều lớp, không lật dọc: v = 0 là mép trên của ảnh. */
function layers(gl: WebGL2RenderingContext, pages: readonly TexImageSource[], width: number, height: number, mips: boolean): WebGLTexture {
  const made = gl.createTexture();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D_ARRAY, made);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, mips ? Math.floor(Math.log2(Math.max(width, height))) + 1 : 1, gl.RGBA8, width, height, pages.length);
  pages.forEach((page, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, width, height, 1, gl.RGBA, gl.UNSIGNED_BYTE, page));
  if (mips) gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return made;
}
/** Cắt tờ 2 × 2 thành bốn trang. */
function quarters(image: HTMLImageElement): HTMLCanvasElement[] {
  const w = image.naturalWidth / 2, h = image.naturalHeight / 2;
  return [0, 1, 2, 3].map((i) => {
    const page = document.createElement("canvas");
    page.width = w;
    page.height = h;
    page.getContext("2d")?.drawImage(image, (i % 2) * w, Math.floor(i / 2) * h, w, h, 0, 0, w, h);
    return page;
  });
}

const WalkScene: Make<WalkData> = async (canvas, data) => {
  const gl = open(canvas, { antialias: false }), walk = build(gl, FULL, SCENE), full = sheet(gl);
  const [empty, things, near, sofa, ...photos] = await Promise.all([data.empty, data.things, data.near, data.sofa, ...data.photos].map(picture));
  const shots = layers(gl, photos, PHOTO[0], PHOTO[1], true), bare = layers(gl, quarters(empty), PHOTO[0] / 2, PHOTO[1] / 2, false), tags = layers(gl, quarters(things), PHOTO[0] / 2, PHOTO[1] / 2, false);
  const feet = layers(gl, quarters(near), near.naturalWidth / 2, near.naturalHeight / 2, true), noise = texture(gl, clouds(), { repeat: true }), seat = texture(gl, sofa, { mips: false, flip: false });
  let width = 1, height = 1;

  walk.use();
  ROOMS.forEach((room, i) => {
    gl.uniform3f(walk.at(`uStand[${i}]`), ...room.eye);
    gl.uniform3f(walk.at(`uLow[${i}]`), ...room.low);
    gl.uniform2f(walk.at(`uHigh[${i}]`), ...room.high);
    gl.uniform2f(walk.at(`uVanish[${i}]`), ...room.vanish);
    for (let k = 0; k < 6; k += 1) gl.uniform2f(walk.at(`uItem[${i * 6 + k}]`), ...(room.things[k] ?? [0, 0]));
  });

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt, enter }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, [enterAt, riseAt, crossAt] = [MOVES.enter, MOVES.rise, MOVES.cross];
      const go = ease(p, enterAt), rise = ease(p, riseAt), cross = ease(p, crossAt), [yard, cafe, loft, office] = ROOMS;
      const path = (a: number, b: number, c: number, d: number) => mix(mix(mix(a, b, go), c, rise), d, cross);
      // Đứng lại ở phòng nào thì máy vẫn trôi chậm tới trước một chút.
      const drift = 0.35 * seg(p, [0, enterAt[0]]) * (1 - go) + 0.3 * (seg(p, [enterAt[1] - 0.03, riseAt[0] + 0.04]) * (1 - rise) + seg(p, [riseAt[1] - 0.04, crossAt[0] + 0.04]) * (1 - cross) + seg(p, [crossAt[1] - 0.04, 1]));
      const eye = [
        path(yard.eye[0], cafe.eye[0], loft.eye[0], office.eye[0]) + tilt.x * 0.13 + Math.sin(time * 0.31) * 0.016,
        path(yard.eye[1], cafe.eye[1], loft.eye[1], office.eye[1]) - tilt.y * 0.05 + Math.sin(time * 0.43) * 0.010 - (1 - enter) * 0.25,
        path(yard.eye[2], cafe.eye[2], loft.eye[2], office.eye[2]) - drift,
      ] as const;
      // Khung hình: ảnh phủ kín màn ngang; màn dọc thì ảnh nằm phần trên, chữ phần dưới.
      const high = tall ? 1.086 / 2 / 0.63 : (Math.min(PHOTO[1], PHOTO[0] / aspect) / 1000 / 2) * 0.965;
      const aim = (room: Room) => tall
        ? [(room.frame[2] - room.vanish[0]) / 1000, (room.vanish[1] - PHOTO[1] / 2) / 1000 - 0.37 * high] as const
        : [(room.frame[0] - room.vanish[0]) / 1000, (room.vanish[1] - room.frame[1]) / 1000] as const;
      const aims = ROOMS.map(aim), at = (k: 0 | 1) => path(aims[0][k], aims[1][k], aims[2][k], aims[3][k]);
      gl.disable(gl.DEPTH_TEST);
      walk.use();
      bind(gl, walk, "uPhotos", 0, shots, gl.TEXTURE_2D_ARRAY);
      bind(gl, walk, "uEmpty", 1, bare, gl.TEXTURE_2D_ARRAY);
      bind(gl, walk, "uThings", 2, tags, gl.TEXTURE_2D_ARRAY);
      bind(gl, walk, "uNear", 3, feet, gl.TEXTURE_2D_ARRAY);
      bind(gl, walk, "uNoise", 4, noise);
      bind(gl, walk, "uSofa", 5, seat);
      gl.uniform3f(walk.at("uEye"), ...eye);
      gl.uniform2f(walk.at("uLens"), high * aspect, high);
      gl.uniform2f(walk.at("uAim"), at(0), at(1));
      const head = 1 - ease(p, [0.09, 0.16]);
      gl.uniform3f(walk.at("uShade"), tall ? mix(0.48, 0.52, head) : mix(0.5, 0.72, head), tall ? 0.988 : mix(0.86, 0.93, head), tall ? 0 : mix(0.42, 0.0, head));
      // Tới phòng nào đèn phòng đó mới sáng hẳn.
      [1, mix(0.8, 1, go), mix(0.42, 1, ease(p, [riseAt[0] + 0.06, riseAt[1]])), mix(0.42, 1, ease(p, [crossAt[0] + 0.05, crossAt[1]]))].forEach((light, i) => gl.uniform1f(walk.at(`uLight[${i}]`), light));
      gl.uniform1f(walk.at("uTime"), time);
      gl.uniform1f(walk.at("uTall"), Number(tall));
      full.draw();
      return true;
    },
    dispose() {},
  };
};

export default WalkScene;
