import { bind, build, FILMIC, FULL, picture, sheet, texture } from "../gl";

// Thứ đang chiếu trên màn hình của phòng dựng: một cảnh quay lớn dần qua mười lăm buổi học. Trang kịch bản, nét chì, người có màu,
// bối cảnh có màu, máy chạy, cắt dựng, tiếng, đổi kiểu vẽ, chỉnh màu, bản sửa, bản cuối, rồi ảnh tốt nghiệp thật của lớp.
// Vẽ vào một tấm hình riêng, vừa để dán lên màn hình vừa để lấy màu trung bình hắt ra căn phòng.

export type FilmWords = {
  /** Từng dòng của trang kịch bản; dòng đầu là tên cảnh. */
  script: readonly string[];
  /** Dòng chữ cuối phim. */
  credit: string;
};

const FOLDER = "/fx/deck";
/** Trang kịch bản: bề ngang trên bề cao, và số dòng. */
const PAGE = [1400, 1000] as const, ROWS = 11;

const FILM = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uShot, uLayers, uToon, uFirst, uLast, uPage, uMarks, uCredit;
uniform float uAt, uTime, uTyped;
out vec4 color;
${FILMIC}
const vec3 PAPER = vec3(0.925, 0.918, 0.888), CLAY = vec3(0.776, 0.341, 0.169), SAGE = vec3(0.667, 0.718, 0.604), DESK = vec3(0.082, 0.09, 0.088);
const float TOP = 0.6666667;

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float soft(vec2 p) { return noise(p) * 0.55 + noise(p * 2.3 + 7.1) * 0.3 + noise(p * 5.1 + 3.7) * 0.15; }
float span(float t, float a, float b) { return smoothstep(a, b, t); }
/** Trong khung chữ nhật, mép mịn chừng một điểm ảnh. */
float inside(vec2 at, vec2 lo, vec2 hi, float soft1) {
  vec2 d = min(at - lo, hi - at);
  return smoothstep(-soft1, soft1, min(d.x, d.y));
}

// ---- các lớp của cảnh quay, gốc toạ độ ở góc trên trái
float sketch(vec2 uv, float lod) { return textureLod(uLayers, vec2(uv.x, clamp(uv.y, 0.002, 0.998) * TOP), lod).r; }
float people(vec2 uv) { uv = clamp(uv, 0.004, 0.996); return textureLod(uLayers, vec2(uv.x * 0.5, TOP + uv.y / 3.0), 0.0).r; }
float depth(vec2 uv) { uv = clamp(uv, 0.004, 0.996); return textureLod(uLayers, vec2(0.5 + uv.x * 0.5, TOP + uv.y / 3.0), 1.0).r; }
/** Máy quay khẽ đi trong cảnh: chỗ gần xê dịch nhiều, chỗ xa gần như đứng yên. */
vec2 drift(vec2 uv, float much, float push) {
  vec2 by = vec2(sin(uTime * 0.42), 0.35 * sin(uTime * 0.31 + 1.0)) * 0.017 * much, at = uv;
  for (int i = 0; i < 3; i++) {
    float d = depth(at);
    at = (uv - vec2(0.5, 0.52)) / (1.0 + push * (0.45 + d)) + vec2(0.5, 0.52) - by * (d - 0.25);
  }
  return clamp(at, 0.001, 0.999);
}
vec3 shot(vec2 uv, float much, float push, float lod) {
  vec3 c = textureLod(uShot, drift(uv, much, push), lod).rgb;
  // Đèn dây ngoài vườn lung linh rất nhẹ khi cảnh đã chạy.
  float glow = smoothstep(0.62, 0.95, c.r) * smoothstep(0.55, 0.2, uv.y);
  return c * (1.0 + much * 0.10 * glow * sin(uTime * 2.1 + uv.x * 40.0));
}
/** Chỉnh màu xong: nắng đèn ấm, chỗ tối ngả xanh rêu, tương phản sâu. */
vec3 graded(vec3 c) {
  float y = dot(c, vec3(0.3, 0.59, 0.11));
  c = mix(c, c * c * (3.0 - 2.0 * c), 0.42);
  c += mix(vec3(-0.012, 0.010, 0.012), vec3(0.030, 0.008, -0.022), smoothstep(0.1, 0.7, y));
  return clamp(mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 1.12), 0.0, 1.0);
}
/** Hình vừa quay xong, chưa chỉnh: bạc, phẳng, ít màu. */
vec3 flat1(vec3 c) { return mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 0.42) * 0.60 + 0.20; }

// ---- trang kịch bản
vec3 page(vec2 at, float typed, float ink) {
  // at: toạ độ trên trang, bề ngang 0..1, bề cao tính theo cùng đơn vị với ảnh trang.
  float row = floor(at.y * ${ROWS}.0), along = typed * ${ROWS}.0;
  float shown = step(row + 1.0, along) + (1.0 - step(row + 1.0, along)) * step(row, along) * step(at.x, fract(along) * 0.92 + 0.04);
  float letters = textureLod(uPage, clamp(at, 0.0, 1.0), 0.0).r * shown * inside(at, vec2(0.0), vec2(1.0), 0.001);
  vec3 c = PAPER * (0.985 + 0.03 * noise(at * vec2(900.0, 640.0)));
  // Con trỏ gõ ở cuối dòng đang viết.
  float caret = step(row, along) * step(along, row + 1.0) * step(abs(at.x - fract(along) * 0.92 - 0.045), 0.0035) * step(0.2, fract(at.y * ${ROWS}.0)) * step(fract(at.y * ${ROWS}.0), 0.86) * step(typed, uTyped - 0.002);
  c = mix(c, vec3(0.09, 0.11, 0.10), letters * 0.92 * ink);
  return mix(c, CLAY, caret * ink);
}
/** Nét vẽ tay: đỏ là độ đậm, lục là thứ tự nét chạy. half: 0 nửa trên, 1 nửa dưới của tấm nét. */
float drawn(vec2 uv, float half1, float t) {
  vec2 m = textureLod(uMarks, vec2(uv.x, (clamp(uv.y, 0.002, 0.998) + half1) * 0.5), 0.0).rg;
  return m.r * smoothstep(-0.004, 0.012, t - m.g / max(m.r, 0.02));
}
vec3 pencil(vec2 uv) { return PAPER * mix(0.13, 1.03, sketch(uv, 0.0)); }

// ---- bàn dựng: khung xem ở trên, dải thời gian ở dưới
vec3 cut(int k, vec2 uv, float lod) {
  vec3 v = k == 0 ? vec3(0.5, 0.5, 1.0) : k == 1 ? vec3(0.32, 0.66, 0.58) : k == 2 ? vec3(0.71, 0.5, 0.58) : vec3(0.42, 0.29, 0.58);
  return textureLod(uShot, v.xy + (uv - 0.5) * v.z, lod + log2(v.z)).rgb;
}
const float CUTS[5] = float[5](0.0, 0.30, 0.52, 0.77, 1.0);
int clipAt(float x) { return x < CUTS[1] ? 0 : x < CUTS[2] ? 1 : x < CUTS[3] ? 2 : 3; }
/** Một thước phim trên dải: dải màu mỏng ở đầu, bên dưới là mấy khung hình nhỏ. at: 0..1 trong thước phim. */
vec3 strip(int k, vec2 at, float wide) {
  vec3 mark = k == 0 ? vec3(0.17, 0.36, 0.31) : k == 1 ? CLAY : k == 2 ? SAGE : vec3(0.20, 0.33, 0.47);
  float n = max(1.0, floor(wide * 9.5 + 0.5));
  vec2 cell = vec2(fract(at.x * n), (at.y - 0.16) / 0.84);
  vec3 c = cut(k, clamp(vec2(cell.x, cell.y), 0.0, 1.0), 3.2) * 0.86;
  c *= 0.75 + 0.25 * smoothstep(0.0, 0.03, min(cell.x, 1.0 - cell.x));
  return at.y < 0.16 ? mark : c;
}
/** Sóng tiếng: thoại nói rồi nghỉ, nhạc đều nhịp, tiếng động thưa. */
float sound(int track1, float x) {
  float bar = floor(x * 150.0) / 150.0, r = hash(vec2(bar * 977.0, float(track1) * 3.7));
  if (track1 == 0) return (0.10 + 0.9 * r) * smoothstep(0.34, 0.60, noise(vec2(bar * 13.0, 2.0)));
  if (track1 == 1) return 0.30 + 0.42 * abs(sin(bar * 46.0)) * (0.55 + 0.45 * noise(vec2(bar * 5.0, 9.0))) + 0.14 * r;
  return 0.10 + 0.08 * r + 0.8 * r * smoothstep(0.72, 0.80, noise(vec2(bar * 21.0, 17.0)));
}
vec3 desk(vec2 uv, float open1, float clips, float tracks, float play) {
  // open1: khung xem thu lên nhường chỗ cho dải; tracks: ba đường tiếng trồi lên.
  float base = mix(0.655, 0.500, tracks), half1 = mix(0.5, base * 0.5, open1), low = mix(0.0, 0.034, open1);
  vec2 lo = vec2(0.5 - half1 + low * 0.5, low), hi = vec2(0.5 + half1 - low * 0.5, low + (half1 * 2.0 - low));
  vec2 v = (uv - lo) / (hi - lo);
  vec3 c = DESK;
  int now = clipAt(play);
  vec3 seen = now == 0 ? shot(clamp(v, 0.0, 1.0), 1.0, 0.0, 0.0) : cut(now, clamp(v, 0.0, 1.0), 0.0);
  c = mix(c, mix(shot(clamp(v, 0.0, 1.0), 1.0, 0.0, 0.0), seen, step(0.5, open1)), inside(uv, lo, hi, 0.0008));
  if (open1 < 0.02) return c;

  // vạch thời gian
  float top = hi.y + 0.045, x = (uv.x - 0.035) / 0.93;
  float tick = step(abs(fract(x * 60.0) - 0.5), 0.035) * step(uv.y, top + (mod(floor(x * 60.0), 5.0) < 0.5 ? 0.0 : -0.008)) * step(top - 0.018, uv.y);
  c = mix(c, vec3(0.42, 0.45, 0.43), tick * inside(vec2(x, 0.5), vec2(0.0), vec2(1.0), 0.0005) * open1);
  // hàng hình: bốn thước phim rơi vào chỗ, lần lượt
  float row = top + 0.018, tall = mix(0.180, 0.125, tracks);
  for (int k = 0; k < 4; k++) {
    float land = span(clips, float(k) * 0.2, float(k) * 0.2 + 0.4), drop = (1.0 - land) * 0.10;
    vec2 a = vec2(CUTS[k] + 0.0022, row - drop), b = vec2(CUTS[k + 1] - 0.0022, row + tall - drop);
    c = mix(c, strip(k, (vec2(x, uv.y) - a) / (b - a), CUTS[k + 1] - CUTS[k]), inside(vec2(x, uv.y), a, b, 0.0006) * land);
  }
  // ba đường tiếng
  for (int j = 0; j < 3; j++) {
    float grow = span(tracks, 0.15 + float(j) * 0.18, 0.5 + float(j) * 0.18), h = 0.074, from = row + tall + 0.014 + float(j) * (h + 0.011);
    vec2 a = vec2(0.0022, from), b = vec2(0.9978, from + h);
    float on = inside(vec2(x, uv.y), a, b, 0.0006) * grow;
    vec3 tint = j == 0 ? vec3(0.32, 0.46, 0.40) : j == 1 ? vec3(0.55, 0.27, 0.16) : vec3(0.24, 0.32, 0.40), line = j == 0 ? SAGE : j == 1 ? vec3(0.93, 0.62, 0.43) : vec3(0.62, 0.71, 0.80);
    vec3 lane = tint * 0.42;
    float wave = step(abs(uv.y - from - h * 0.5), h * 0.45 * sound(j, x)) * step(0.28, fract(x * 150.0)) * step(x, grow * 1.02);
    c = mix(c, mix(lane, line, wave), on);
  }
  // đầu phát
  float head = step(abs(x - play), 0.0012) * step(top - 0.018, uv.y) + step(abs(x - play), 0.0065 * smoothstep(top + 0.012, top - 0.02, uv.y)) * step(top - 0.024, uv.y) * step(uv.y, top + 0.004);
  return mix(c, vec3(0.96, 0.95, 0.92), min(1.0, head) * open1 * span(clips, 0.6, 0.9));
}
/** Phim ngắn đang phát: bốn cỡ cảnh nối nhau, vạch tiến độ mảnh ở dưới. */
vec3 playing(vec2 uv, float play, float bar) {
  int now = clipAt(play);
  float local = (play - CUTS[now]) / (CUTS[now + 1] - CUTS[now]), zoom = 1.0 - 0.045 * local;
  vec3 c = now == 0 ? shot(uv, 1.0, 0.08 * local, 0.0) : cut(now, (uv - 0.5) * zoom + 0.5, 0.0);
  float line = inside(uv, vec2(0.03, 0.952), vec2(0.97, 0.958), 0.0006);
  c = mix(c, vec3(0.55), line * bar * 0.55);
  return mix(c, vec3(0.96, 0.95, 0.92), inside(uv, vec2(0.03, 0.950), vec2(0.03 + 0.94 * play, 0.960), 0.0006) * bar);
}
/** Máy đo màu trên bàn chỉnh màu: ba cột đỏ, lục, lam, tính từ chính hình đang xem. */
vec3 parade(vec2 at, float grade1) {
  float third = floor(at.x * 3.0), x = fract(at.x * 3.0), sum = 0.0;
  for (int j = 0; j < 26; j++) {
    vec3 c = textureLod(uShot, vec2(x, (float(j) + 0.5) / 26.0), 2.5).rgb;
    c = mix(flat1(c), graded(c), step(x, grade1));
    float v = third < 0.5 ? c.r : third < 1.5 ? c.g : c.b;
    sum += exp(-pow((v - (1.0 - at.y)) * 46.0, 2.0));
  }
  vec3 tint = third < 0.5 ? vec3(0.95, 0.42, 0.32) : third < 1.5 ? vec3(0.46, 0.80, 0.55) : vec3(0.42, 0.62, 0.95);
  return vec3(0.035, 0.040, 0.040) + tint * min(1.0, sum * 0.42) * step(0.02, x) * step(x, 0.98);
}
vec3 real(sampler2D from, vec2 uv, float zoom) { return textureLod(from, (uv - 0.5) / zoom + 0.5, 0.0).rgb; }

void main() {
  vec2 uv = vec2(vUv.x, 1.0 - vUv.y);
  int n = int(clamp(floor(uAt), 0.0, 14.0));
  // Nửa đầu mỗi buổi là lúc hình đổi, nửa sau đứng cho người xem đọc; w là cả buổi.
  float w = uAt - float(n), t = clamp(w / 0.56, 0.0, 1.0);
  float play = fract(uTime * 0.09), fibre = soft(uv * vec2(7.0, 4.0)) - 0.5;
  vec3 c;
  if (n == 0) c = real(uFirst, uv, 1.05 - 0.05 * t);
  else if (n == 1 || (n == 2 && w < 0.34)) {
    // Trang giấy trồi lên che tấm ảnh lớp, chữ gõ dần; sang buổi ba thì trang phóng ra kín màn hình.
    float rise = n == 1 ? span(t, 0.0, 0.26) : 1.0, grow = n == 2 ? span(w, 0.0, 0.30) : 0.0;
    float typed = n == 1 ? uTyped * span(t, 0.18, 1.0) : uTyped, wide = mix(0.80, 1.16, grow), top = mix(1.06, 0.10, rise) - grow * 0.24;
    vec2 at = vec2((uv.x - 0.5) / wide + 0.5, (uv.y - top) / (wide * ${(PAGE[1] / PAGE[0]).toFixed(5)} * 16.0 / 9.0));
    float on = inside(at, vec2(0.0), vec2(1.0, 3.0), 0.0012), shade = smoothstep(0.16, 0.0, max(max(-at.x, at.x - 1.0), -at.y * 0.8)) * 0.5;
    c = mix(real(uFirst, uv, 1.0), DESK, mix(rise * 0.94, 1.0, grow)) * (1.0 - shade * rise);
    c = mix(c, page((at - vec2(0.09, 0.09)) / vec2(0.84, 0.90), typed, 1.0 - span(w, 0.04, 0.22) * float(n == 2)), on);
    if (n == 2) c = mix(c, pencil(uv), span(w, 0.18, 0.33) * smoothstep(0.0, 0.16, span(w, 0.14, 0.34) * 1.25 - (uv.x * 0.72 + 0.28 * noise(vec2(uv.x * 9.0 + uv.y * 16.0, (uv.x - uv.y * 0.56) * 130.0)))));
  } else if (n == 2) {
    c = pencil(uv);
    c = mix(c, CLAY, drawn(uv, 0.0, span(w, 0.34, 0.62) * 1.02) * 0.94);
  } else if (n == 3) {
    // Người có màu trước, bối cảnh còn là nét chì.
    float who = people(uv), order = smoothstep(0.24, 0.72, uv.x) * 0.5 + (fibre + 0.5) * 0.42;
    float paint = smoothstep(0.0, 0.10, t * 1.12 - order);
    c = pencil(uv);
    c = mix(c, CLAY, drawn(uv, 0.0, 1.02) * 0.94 * (1.0 - span(t, 0.0, 0.2)));
    c = mix(c, textureLod(uShot, uv, 0.0).rgb * 1.10 + 0.02, smoothstep(0.35, 0.65, who) * paint);
    // Đường viền chọn quanh nhân vật, để giữ đúng một người qua mọi cảnh.
    float ring = 0.0;
    for (int i = 0; i < 8; i++) { float a = float(i) * 0.7854; ring = max(ring, people(uv + vec2(cos(a), sin(a) * 1.778) * 0.0042)); }
    ring = smoothstep(0.4, 0.6, ring) * (1.0 - smoothstep(0.4, 0.6, who));
    c = mix(c, CLAY, ring * paint * (1.0 - span(w, 0.94, 1.0)));
  } else if (n == 4) {
    // Bối cảnh lên màu từ xa tới gần, đèn trong cảnh sáng lên trước.
    float who = smoothstep(0.35, 0.65, people(uv)), order = depth(uv) * 0.74 + (fibre + 0.5) * 0.26;
    float paint = max(who, smoothstep(0.0, 0.13, t * 1.16 - order));
    vec3 lit1 = textureLod(uShot, uv, 0.0).rgb;
    c = mix(pencil(uv), lit1 * (1.0 + 0.35 * smoothstep(0.0, 0.4, t) * (1.0 - t) * 4.0 * smoothstep(0.6, 0.9, lit1.r)), paint);
  } else if (n == 5) c = shot(uv, span(t, 0.0, 0.5), 0.16 * smoothstep(0.0, 1.0, w), 0.0);
  else if (n == 6) {
    // Đặt khung dọc: ngoài khung tối đi, khung trượt tìm bố cục.
    float on = span(t, 0.0, 0.25) * (1.0 - span(w, 0.95, 1.0)), at = mix(0.30, 0.655, span(t, 0.25, 0.95)) + 0.006 * sin(uTime * 0.5);
    float half1 = 0.46 * 0.5625 * 0.5625;
    vec2 lo = vec2(at - half1, 0.04), hi = vec2(at + half1, 0.96), d = abs(uv - (lo + hi) * 0.5) - (hi - lo) * 0.5;
    c = shot(uv, 1.0, 0.16 * (1.0 - span(t, 0.0, 0.4)), 0.0);
    c = mix(c, c * 0.20, on * (1.0 - inside(uv, lo, hi, 0.0008)));
    vec2 px = vec2(0.0024, 0.0043), near = abs(d);
    float edge = max(step(near.x, px.x * 0.5) * step(d.y, 0.0), step(near.y, px.y * 0.5) * step(d.x, 0.0));
    float corner = max(step(near.x, px.x) * step(-0.09, d.y) * step(d.y, px.y), step(near.y, px.y) * step(-0.05, d.x) * step(d.x, px.x));
    c = mix(c, vec3(0.96, 0.95, 0.92), max(edge * 0.45, corner) * on);
  } else if (n == 7) c = desk(uv, span(t, 0.0, 0.42), span(t, 0.3, 1.0), 0.0, play);
  else if (n == 8) c = desk(uv, 1.0, 1.0, t, play);
  else if (n == 9) c = mix(desk(uv, 1.0 - span(t, 0.0, 0.42), 1.0, 1.0 - span(t, 0.0, 0.3), play), playing(uv, play, 1.0), span(t, 0.36, 0.46));
  else if (n == 10) {
    // Đổi kiểu vẽ: nét cọ quét ngang màn hình.
    float order = uv.x * 0.78 + uv.y * 0.12 + fibre * 0.16 + noise(vec2(uv.x * 3.0, uv.y * 60.0)) * 0.06, front = t * 1.14;
    float on = smoothstep(0.0, 0.012, front - order);
    vec3 drawn1 = textureLod(uToon, drift(uv, 1.0, 0.0), 0.0).rgb;
    c = mix(playing(uv, 0.12, 1.0 - span(t, 0.0, 0.2)), drawn1, on);
    c = mix(c, PAPER, smoothstep(0.030, 0.0, abs(front - order - 0.004)) * (1.0 - span(t, 0.92, 1.0)) * 0.5);
  } else if (n == 11) {
    vec2 at = drift(uv, 0.6, 0.0);
    vec3 raw = textureLod(uShot, at, 0.0).rgb;
    float edge = mix(-0.01, 0.64, span(t, 0.12, 1.0)) + 0.40 * span(w, 0.86, 1.0), scope = span(t, 0.05, 0.3) * (1.0 - span(w, 0.88, 0.98));
    c = mix(textureLod(uToon, at, 0.0).rgb, mix(flat1(raw), graded(raw), step(uv.x, edge)), span(t, 0.0, 0.12));
    c = mix(c, vec3(0.96, 0.95, 0.92), step(abs(uv.x - edge), 0.0011));
    vec2 lo = vec2(0.70, 0.70), hi = vec2(0.975, 0.955);
    if (scope > 0.0) c = mix(c, mix(vec3(0.24, 0.26, 0.25), parade(clamp((uv - lo) / (hi - lo), 0.0, 1.0), edge), inside(uv, lo + vec2(0.0012, 0.0021), hi - vec2(0.0012, 0.0021), 0.0004)), scope * inside(uv, lo, hi, 0.0006));
  } else if (n == 12) {
    // Bản xem lại: khoanh, mũi tên, dấu ưng bằng bút sáp trắng.
    c = graded(shot(uv, 0.6, 0.0, 0.0));
    c = mix(c, vec3(0.97, 0.955, 0.915), drawn(uv, 1.0, span(t, 0.05, 1.0) * 1.02) * 0.96 * (1.0 - span(w, 0.94, 1.0)));
  } else if (n == 13) {
    // Bản cuối: hai dải đen, dòng chữ cuối phim.
    float bars = 0.128 * span(t, 0.0, 0.4), words = span(t, 0.45, 0.9) * (1.0 - span(w, 0.93, 1.0));
    c = graded(shot(uv, 1.0, 0.13 * w, 0.0));
    vec2 at = (uv - vec2(0.5, 0.775)) / vec2(0.76, 0.76 * 0.25 * 16.0 / 9.0) + 0.5;
    float letters = textureLod(uCredit, clamp(at, 0.0, 1.0), 0.0).r * inside(at, vec2(0.0), vec2(1.0), 0.001);
    c *= 1.0 - words * 0.55 * smoothstep(0.42, 0.86, uv.y);
    c = mix(c, vec3(0.965, 0.955, 0.925), letters * words);
    c *= inside(uv, vec2(-1.0, bars), vec2(2.0, 1.0 - bars), 0.0008);
  } else {
    // Đèn tắt một nhịp, rồi ảnh tốt nghiệp thật.
    vec3 last = graded(shot(uv, 1.0, 0.13, 0.0)) * inside(uv, vec2(-1.0, 0.128), vec2(2.0, 0.872), 0.0008);
    c = last * (1.0 - span(w, 0.0, 0.10)) + real(uLast, uv, 1.03 - 0.03 * span(w, 0.14, 0.9)) * span(w, 0.16, 0.34);
  }
  color = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

const canvas = (width: number, height: number) => {
  const made = document.createElement("canvas");
  made.width = width;
  made.height = height;
  return made;
};
const pen = (from: HTMLCanvasElement) => from.getContext("2d") as CanvasRenderingContext2D;

/** Trang kịch bản, chữ trắng trên nền đen để shader tự nhuộm mực. */
function script(lines: readonly string[]) {
  const made = canvas(...PAGE), ink = pen(made), step = PAGE[1] / ROWS;
  ink.fillStyle = "#000";
  ink.fillRect(0, 0, ...PAGE);
  ink.fillStyle = "#fff";
  ink.textBaseline = "alphabetic";
  const face = (size: number, bold: boolean) => `${bold ? 700 : 400} ${size}px "Courier New", Courier, monospace`;
  // Cỡ chữ chung cho cả trang: dòng dài nhất vừa đủ bề ngang.
  let size = 56;
  const widest = () => Math.max(...lines.map((line, i) => { ink.font = face(size, i === 0); return ink.measureText(line).width; }));
  while (size > 30 && widest() > PAGE[0] - 60) size -= 1;
  lines.forEach((line, i) => {
    ink.font = face(size, i === 0);
    ink.fillText(line, 30, step * (i + 0.72));
  });
  return made;
}

type Point = readonly [x: number, y: number];
/** Hai bộ nét vẽ tay, xếp chồng: trên là ghi chú máy quay của tờ phân cảnh, dưới là bản sửa. Đỏ là độ đậm, lục là thứ tự. */
function marks() {
  const W = 1376, H = 768, made = canvas(W, H * 2), ink = pen(made);
  ink.fillStyle = "#000";
  ink.fillRect(0, 0, W, H * 2);
  ink.globalCompositeOperation = "lighten";
  ink.lineCap = "round";
  ink.lineJoin = "round";
  const stroke = (points: readonly Point[], down: number, from: number, to: number, thick: number) => {
    const n = points.length - 1;
    for (let i = 0; i < n; i += 1) {
      const order = from + ((to - from) * i) / n, press = 0.72 + 0.28 * Math.sin((Math.PI * (i + 0.6)) / (n + 0.2));
      ink.strokeStyle = `rgb(255 ${Math.round(order * 255)} 0)`;
      ink.lineWidth = thick * press;
      ink.beginPath();
      ink.moveTo(points[i][0], points[i][1] + down);
      ink.lineTo(points[i + 1][0], points[i + 1][1] + down);
      ink.stroke();
    }
  };
  const curve = (a: Point, b: Point, bend: Point, n = 26): Point[] => Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n, u = 1 - t;
    return [u * u * a[0] + 2 * u * t * bend[0] + t * t * b[0], u * u * a[1] + 2 * u * t * bend[1] + t * t * b[1]];
  });
  const arrow = (a: Point, b: Point, bend: Point, down: number, from: number, to: number, thick: number) => {
    const mid = from + (to - from) * 0.72, way = Math.atan2(b[1] - bend[1], b[0] - bend[0]), wing = (turn: number): Point => [b[0] - Math.cos(way + turn) * 44, b[1] - Math.sin(way + turn) * 44];
    stroke(curve(a, b, bend), down, from, mid, thick);
    stroke(curve(wing(0.5), b, wing(0.44), 8), down, mid, (mid + to) / 2, thick);
    stroke(curve(b, wing(-0.52), wing(-0.46), 8), down, (mid + to) / 2, to, thick);
  };
  const loop = (x: number, y: number, rx: number, ry: number, down: number, from: number, to: number, thick: number) =>
    stroke(Array.from({ length: 57 }, (_, i) => {
      const a = -2.2 + (i / 56) * 7.1, r = 1 + 0.035 * Math.sin(a * 1.7) + (i / 56) * 0.05;
      return [x + Math.cos(a) * rx * r, y + Math.sin(a) * ry * r] as const;
    }), down, from, to, thick);
  // phân cảnh: khung đích ở giữa bàn, bốn mũi tên đẩy máy vào
  stroke([[470, 292], [908, 286], [914, 538], [464, 542], [469, 290]].flatMap((p, i, all) => (i ? curve(all[i - 1] as unknown as Point, p as unknown as Point, [(all[i - 1][0] + p[0]) / 2 + 3, (all[i - 1][1] + p[1]) / 2 - 4], 10) : [])), 0, 0, 0.46, 8);
  arrow([112, 92], [420, 258], [250, 150], 0, 0.46, 0.6, 9);
  arrow([1262, 92], [958, 254], [1120, 150], 0, 0.6, 0.73, 9);
  arrow([1262, 700], [962, 566], [1120, 650], 0, 0.73, 0.86, 9);
  arrow([112, 700], [416, 570], [260, 650], 0, 0.86, 1, 9);
  // bản sửa: khoanh ngọn đèn, mũi tên kéo cái cốc, dấu ưng ở hai người bên phải
  loop(384, 214, 92, 96, H, 0, 0.36, 10);
  arrow([700, 640], [566, 604], [628, 668], H, 0.4, 0.62, 10);
  stroke([...curve([1010, 312], [1052, 372], [1026, 336], 10), ...curve([1052, 372], [1168, 226], [1096, 300], 18)], H, 0.68, 1, 13);
  return made;
}

function credit(words: string) {
  const made = canvas(1200, 300), ink = pen(made);
  ink.fillStyle = "#000";
  ink.fillRect(0, 0, 1200, 300);
  ink.fillStyle = "#fff";
  ink.textAlign = "center";
  ink.textBaseline = "middle";
  let size = 104;
  do {
    size -= 2;
    ink.font = `600 ${size}px Archivo, sans-serif`;
  } while (size > 40 && ink.measureText(words).width > 1160);
  ink.fillText(words, 600, 150);
  return made;
}

/** Tạo cuốn phim. `draw(at)` vẽ khung hình của buổi `at` (0 là đầu buổi một, 14,99 là hết buổi mười lăm) vào `texture`. */
export async function film(gl: WebGL2RenderingContext, words: FilmWords, small: boolean) {
  const wide = small ? 1024 : 1600, tall = Math.round((wide * 9) / 16);
  await document.fonts.load("600 100px Archivo").catch(() => undefined);
  const [shot, layers, toon, first, last] = await Promise.all(["canh", "lop", "ve", "buoi-1", "buoi-15"].map((name) => picture(`${FOLDER}/${name}.webp`)));
  const program = build(gl, FULL, FILM), cover = sheet(gl), up = { flip: false };
  const maps = [["uShot", shot], ["uLayers", layers], ["uToon", toon], ["uFirst", first], ["uLast", last], ["uPage", script(words.script)], ["uMarks", marks()], ["uCredit", credit(words.credit)]] as const;
  const made = maps.map(([name, source]) => [name, texture(gl, source, up)] as const);
  const texture1 = gl.createTexture(), target = gl.createFramebuffer();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, texture1);
  gl.texStorage2D(gl.TEXTURE_2D, 1 + Math.floor(Math.log2(wide)), gl.RGBA8, wide, tall);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, target);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture1, 0);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  // Chữ kịch bản chỉ tới dòng cuối có chữ, phần trống phía dưới không gõ.
  const typed = words.script.length / ROWS;
  return {
    texture: texture1,
    /** Ảnh tốt nghiệp nguyên cỡ, cho lúc màn hình phủ kín khung. */
    last: made[4][1],
    draw(at: number, time: number) {
      const before = gl.getParameter(gl.VIEWPORT) as Int32Array;
      gl.bindFramebuffer(gl.FRAMEBUFFER, target);
      gl.viewport(0, 0, wide, tall);
      gl.disable(gl.DEPTH_TEST);
      gl.disable(gl.BLEND);
      program.use();
      made.forEach(([name, map], unit) => bind(gl, program, name, unit, map));
      gl.uniform1f(program.at("uAt"), at);
      gl.uniform1f(program.at("uTime"), time);
      gl.uniform1f(program.at("uTyped"), typed);
      cover.draw();
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(before[0], before[1], before[2], before[3]);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, texture1);
      gl.generateMipmap(gl.TEXTURE_2D);
    },
  };
}
