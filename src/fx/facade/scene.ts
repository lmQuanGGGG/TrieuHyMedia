import { ease, mix, seg, track } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, sheet, texture } from "../gl";
import { cross, minus, unit, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { NIGHT } from "./beats";

// Khu nhà đêm: mỗi ô cửa là một tập phim. Toà nhà là lưới ban công bê tông sâu, dò tia ngay trong shader mảnh nên không cần lưới tam giác nào.
// Phim trong mỗi ô hắt màu của chính nó lên trần, sàn và vách ban công. Rèm kéo xuống nghĩa là tập đó chưa mở.

export type FacadeData = {
  /** Khung phim của ô cận cảnh, dọc 1:2. */
  film: string;
  /** Phần của khung phim đem chiếu lên cửa: [trái, trên, phải, dưới], 0 là mép trái và mép trên. */
  crop: readonly [number, number, number, number];
  /** Bảng 4 × 3 cảnh phim cho các ô còn lại. */
  tiles: string;
  /** Ô trong bảng trùng với phim của ô cận cảnh, thay bằng ô cuối cùng để không lặp. */
  skip: number;
};

const SCENE = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec2 vUv;
uniform sampler2D uFilm, uNoise;
uniform sampler2DArray uTiles, uThings;
uniform vec3 uEye, uRight, uUp, uAhead;
uniform vec4 uCrop;
uniform vec3 uShade;
uniform vec2 uSize;
uniform float uTime, uFree, uAll, uLift, uTall, uSkip;
out vec4 color;
${FILMIC}
const vec2 CELL = vec2(3.2, 3.3), WINDOW = vec2(1.76, 2.62);
const float FIN = 0.24, SLAB = 0.36, DEEP = 1.45;
const vec2 LAST = vec2(7.0, 0.0);   // ô mở rèm sau cùng

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

// Phim trong ô cửa: đổi cảnh dứt khoát như phim thật, mỗi ô một nhịp riêng.
vec3 film(vec2 cell, vec2 uv, float lod) {
  float flicker = 0.93 + 0.07 * sin(uTime * 7.0 + hash(cell) * 40.0) * sin(uTime * 3.1 + hash(cell + 3.0) * 20.0);
  if (cell == vec2(0.0)) {
    float push = 1.0 - 0.05 * (0.5 + 0.5 * sin(uTime * 0.21));
    uv = (uv - 0.5) * push + 0.5;
    return undevelop(textureLod(uFilm, vec2(mix(uCrop.x, uCrop.z, uv.x), 1.0 - mix(uCrop.y, uCrop.w, 1.0 - uv.y)), lod + 0.9).rgb) * (0.96 + 0.04 * flicker);
  }
  float h = hash(cell + 7.7), beat = uTime / (3.4 + h * 4.0) + h;
  float pick = mod(cell.x * 5.0 + cell.y * 3.0 + floor(beat) * 7.0 + 110.0, 11.0), push = 1.0 - 0.07 * fract(beat);
  if (pick == uSkip) pick = 11.0;
  return undevelop(textureLod(uTiles, vec3((uv - 0.5) * push + 0.5, pick), lod).rgb) * flicker;
}
// Tập này đang mở tới đâu: 1 là rèm lên hết.
float opened(vec2 cell) {
  float far = length(cell * vec2(1.0, 1.25)), h = hash(cell + 1.3);
  if (abs(cell.x) < 2.5 && abs(cell.y) < 1.5) return cell == vec2(0.0) ? 1.0 : smoothstep(0.0, 1.0, (uFree * 4.4 - far - h * 0.9) * 2.2);
  if (cell == LAST) return uLift;
  if (cell == LAST - vec2(1.0, 0.0) || cell == LAST - vec2(0.0, 1.0)) return 0.0;   // hai nhà bên ngủ sớm, chừa chỗ tối cho chữ
  return smoothstep(0.0, 1.0, (uAll * 13.0 - far + 1.6 - h * 1.8) * 1.2) * (h > 0.76 ? 0.30 + (h - 0.76) * 2.2 : 1.0);
}
vec3 plaster(vec2 at, float scale) {
  float big = texture(uNoise, at * 0.045 * scale).r, mid = texture(uNoise, at * 0.21 * scale).g, fine = texture(uNoise, at * 0.9 * scale).b;
  float stain = smoothstep(0.35, 0.8, texture(uNoise, vec2(at.x * 0.31, at.y * 0.035)).a);
  return vec3(0.33, 0.345, 0.35) * (0.62 + 0.42 * big + 0.26 * mid + 0.16 * fine) * (1.0 - 0.34 * stain);
}

vec3 look(vec3 eye, vec3 ray, float spread) {
  float far = -eye.z / ray.z;
  if (ray.z > -0.02) return vec3(0.0);
  vec3 p = eye + ray * far;
  vec2 shifted = p.xy + vec2(FIN + (CELL.x - FIN) * 0.5, SLAB + WINDOW.y * 0.5), cell = floor(shifted / CELL), in2 = shifted - cell * CELL;
  float height = p.y;
  // Trời tối còn chút xanh từ trên, đèn đường ấm hắt từ dưới lên.
  vec3 dusk = vec3(0.066, 0.108, 0.158), street = vec3(0.27, 0.145, 0.060) * exp(-max(height + 7.5, 0.0) * 0.16);
  float on = opened(cell), lod = max(0.0, log2(spread * far * 175.0));

  // Mặt trước: mép sàn và vách ngăn.
  if (in2.x < FIN || in2.y < SLAB) {
    vec3 stone = plaster(p.xy, 1.0);
    vec2 edge = vec2(min(in2.x, FIN - in2.x), min(in2.y, SLAB - in2.y));
    float rim = in2.y < SLAB ? edge.y : edge.x, bevel = 1.0 - smoothstep(0.0, 0.03 + spread * far, rim);
    vec3 c = stone * (dusk * 1.35 + street * 0.8) * (1.0 + 0.55 * bevel * (in2.y < SLAB && in2.y > SLAB * 0.5 ? 1.0 : -0.5));
    // Mép sàn bắt chút sáng của ô ngay trên và ngay dưới nó.
    vec2 up = in2.y < SLAB ? cell : cell, down = cell - vec2(0.0, 1.0);
    c += stone * film(up, vec2(0.5, 0.1), 7.0) * opened(up) * 0.22 * smoothstep(SLAB, 0.0, SLAB - in2.y) * step(FIN, in2.x);
    c += stone * film(down, vec2(0.5, 0.9), 7.0) * opened(down) * 0.30 * smoothstep(SLAB, 0.0, in2.y) * step(FIN, in2.x);
    return c;
  }

  vec3 box = vec3(CELL.x - FIN, CELL.y - SLAB, DEEP), o = vec3(in2 - vec2(FIN, SLAB), 0.0);
  float tx = ray.x > 0.0 ? (box.x - o.x) / ray.x : -o.x / min(ray.x, -1e-5), ty = ray.y > 0.0 ? (box.y - o.y) / ray.y : -o.y / min(ray.y, -1e-5), tz = -box.z / ray.z;
  float t = min(tz, min(tx, ty));
  vec3 q = o + ray * t;
  vec2 corner = vec2((box.x - WINDOW.x) * 0.5, 0.0), w = (q.xy - corner) / WINDOW;
  vec3 mean = film(cell, vec2(0.5), 7.0) * 0.6 + film(cell, vec2(0.5, clamp(w.y, 0.1, 0.9)), 5.6) * 0.4;
  float blind = 1.0 - on;
  vec3 glow = pow(mean, vec3(0.86)) * 1.25 * mix(1.0, 0.035, smoothstep(0.0, 1.0, blind)), c;
  float inner = exp(-q.z * -0.62);

  if (t == tz) {
    vec2 inside = step(vec2(0.0), w) * step(w, vec2(1.0));
    if (inside.x * inside.y > 0.5) {
      // Khung nhôm rồi tới cửa kính; hình nằm lùi sau kính một quãng nên xê dịch theo góc nhìn.
      vec2 border = min(w, 1.0 - w) * WINDOW;
      float bar = min(border.x, border.y);
      if (bar < 0.045) c = vec3(0.020, 0.022, 0.024) + mean * on * 0.10;
      else {
        vec2 back = w + ray.xy / -ray.z * 0.16 / WINDOW, lit = back;
        vec2 hem = min(back, 1.0 - back);
        c = min(hem.x, hem.y) > 0.0 ? film(cell, clamp(lit, 0.004, 0.996), lod) * (0.80 + 0.62 * smoothstep(0.0, 0.16, min(hem.x, hem.y))) : mean * 0.30;
        // Rèm vải: xếp nếp dọc, kéo từ trên xuống.
        float low = on * 1.04 - 0.02;
        if (w.y > low) {
          float pleat = 0.5 + 0.5 * sin(w.x * 62.0 + sin(w.y * 3.0 + hash(cell) * 9.0) * 0.7), hush = clamp(1.0 - spread * far * 22.0, 0.0, 1.0);
          vec3 cloth = vec3(0.56, 0.54, 0.49) * mix(0.72, 0.55 + 0.45 * pleat, hush);
          c = cloth * (dusk * 0.85 + street * 0.42) + cloth * mean * (0.050 + 0.10 * smoothstep(0.16, 0.0, w.y - low) * step(0.01, on));
          c *= 1.0 - 0.6 * smoothstep(0.02, 0.0, w.y - low);
        }
        c += dusk * 0.10 * (0.3 + pow(1.0 - clamp(-ray.z, 0.0, 1.0), 3.0));
      }
    } else {
      vec3 stone = plaster(q.xy + cell * CELL, 1.3) * 0.8;
      vec2 off = max(max(-w, w - 1.0), 0.0) * WINDOW;
      float near = exp(-length(off) * 2.4);
      c = stone * (dusk * 0.30 + street * 0.22 * smoothstep(1.2, 0.0, q.y) + glow * near * 0.62);
    }
  } else {
    // Trần, sàn, vách: nhận sáng từ ô cửa như một đèn mặt.
    vec3 n = t == tx ? vec3(-sign(ray.x), 0.0, 0.0) : vec3(0.0, -sign(ray.y), 0.0);
    vec3 lamp = vec3(clamp(q.x, corner.x, corner.x + WINDOW.x), clamp(q.y, 0.2, WINDOW.y - 0.1), -box.z), to = lamp - q, mid = vec3(corner + WINDOW * 0.5, -box.z) - q;
    float d2 = dot(to, to), m2 = dot(mid, mid);
    float fall = max(dot(n, normalize(to + n * 0.12)), 0.0) * max(-normalize(to - vec3(0, 0, 0.10)).z, 0.0) / (0.55 + d2) * 0.9 + max(dot(n, mid), 0.0) * max(-mid.z, 0.0) / (m2 * m2 + 0.6) * 1.5;
    vec2 skin = t == tx ? vec2(q.z + cell.x * 3.1, q.y + cell.y * CELL.y) : vec2(q.x + cell.x * CELL.x, q.z + cell.y * 2.3);
    vec3 stone = plaster(skin, 1.2);
    vec3 there = film(cell, vec2(clamp(w.x, 0.05, 0.95), clamp(w.y, 0.08, 0.92)), 5.4);
    vec3 warm = mix(glow, there * mix(1.0, 0.035, blind), 0.5);
    float sky = n.y > 0.5 ? 0.9 : n.y < -0.5 ? 0.16 : 0.42, low = n.y < -0.5 ? 1.5 : n.y > 0.5 ? 0.0 : 0.6;
    c = stone * (dusk * sky * inner + street * low * inner + warm * fall * 3.1);
    if (n.y > 0.5) {
      // Sàn mài bóng soi lại ô cửa.
      vec3 r = reflect(ray, n);
      float tr = (-box.z - q.z) / min(r.z, -1e-4);
      vec2 m = ((q + r * tr).xy - corner) / WINDOW, soft = smoothstep(vec2(-0.12), vec2(0.10), m) * smoothstep(vec2(1.12), vec2(0.90), m);
      c += film(cell, clamp(m, 0.02, 0.98), max(lod, 3.2)) * mix(1.0, 0.03, blind) * soft.x * soft.y * (0.05 + 0.5 * pow(1.0 - clamp(-ray.y, 0.0, 1.0), 4.0));
    }
    // Góc khuất giữa hai mặt tối dần.
    vec3 gap = min(q - vec3(0, 0, -box.z), vec3(box.xy, 0.0) - q);
    float nook = n.x != 0.0 ? min(gap.y, gap.z) : min(gap.x, gap.z);
    c *= 0.55 + 0.45 * smoothstep(0.0, 0.5, nook);
  }

  // Cây cảnh và áo phơi đứng giữa ban công: bóng đen có viền sáng theo màu phim.
  float kind = hash(cell + 11.1);
  if (kind > 0.34 && cell != vec2(0.0)) {
    float tp = (-0.62 - o.z) / ray.z;
    if (tp < t) {
      vec3 s = o + ray * tp;
      float which = floor((kind - 0.34) / 0.66 * 3.999), side = hash(cell + 5.0) > 0.5 ? 1.0 : 0.0;
      vec2 u = vec2(side > 0.5 ? box.x - s.x : s.x, s.y) / (which == 3.0 ? vec2(2.5, 2.5) : vec2(1.45, 2.05));
      if (which == 3.0) u.y = (s.y - (box.y - 2.5)) / 2.5;
      if (all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0)))) {
        vec4 thing = textureLod(uThings, vec3(u, which), max(0.0, log2(spread * far * 210.0)));
        vec3 body = thing.rgb * (dusk * 0.7 + street * 0.35 + mean * mix(1.0, 0.03, blind) * 0.05);
        c = mix(c, body + mean * mix(1.0, 0.03, blind) * 0.35 * thing.a * (1.0 - thing.a), thing.a);
      }
    }
  }
  // Lan can: tay vịn và chấn song mảnh ở mép ngoài.
  {
    float tr = (-0.07 - o.z) / ray.z;
    vec3 s = o + ray * tr;
    float wide = spread * far * 0.5, top = 0.98;
    if (tr < t && s.y < top + 0.02 && s.x > 0.0 && s.x < box.x) {
      float x = abs(fract(s.x / 0.125) - 0.5) * 0.125, bars = 1.0 - smoothstep(0.010 - wide, 0.010 + wide, x);
      bars = mix(bars, 0.16, clamp(wide * 26.0, 0.0, 1.0));
      float rail = max(smoothstep(0.030 + wide, 0.030 - wide, abs(s.y - top)), smoothstep(0.018 + wide, 0.018 - wide, abs(s.y - 0.1)));
      float steel = max(bars * step(s.y, top), rail);
      vec3 paint = vec3(0.030, 0.036, 0.040) * (dusk * 7.0 + street * 3.0) + dusk * 0.18 * rail;
      c = mix(c, paint, clamp(steel, 0.0, 1.0));
    }
  }
  return c;
}

void main() {
  vec2 pixel = 1.0 / uSize;
  vec3 sum = vec3(0.0);
  float spread = 2.0 * length(uUp) * pixel.y * 0.5;
  for (int i = 0; i < 4; i++) {
    vec2 j = vec2(i == 0 ? -0.125 : i == 1 ? 0.375 : i == 2 ? 0.125 : -0.375, i == 0 ? -0.375 : i == 1 ? -0.125 : i == 2 ? 0.375 : 0.125);
    vec2 s = (vUv + j * pixel) * 2.0 - 1.0;
    vec3 c = look(uEye, normalize(uAhead + uRight * s.x + uUp * s.y), spread);
    sum += c / (1.0 + max(c.r, max(c.g, c.b)));
  }
  sum *= 0.25;
  vec3 c = sum / max(1.0 - max(sum.r, max(sum.g, sum.b)), 0.02);
  vec2 v = vUv - 0.5;
  // Phía đặt chữ lùi vào bóng tối.
  float shade = uTall > 0.5 ? smoothstep(uShade.x, uShade.x - 0.34, vUv.y) : smoothstep(uShade.x, uShade.x - 0.42, vUv.x + uShade.z * smoothstep(0.3, 1.0, vUv.y));
  c *= (1.0 - uShade.y * shade) * (1.0 - 0.55 * dot(v, v));
  color = vec4(develop(c) + grain(gl_FragCoord.xy + fract(uTime) * 61.0) * 0.016, 1.0);
}`;

/** Cây lá và áo phơi, vẽ một lần lên canvas: 0 cây lá dài, 1 cây lá tròn, 2 chậu nhỏ, 3 dây phơi. */
function things(): HTMLCanvasElement[] {
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  return [0, 1, 2, 3].map((kind) => {
    const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
    canvas.width = 256;
    canvas.height = 384;
    if (!pen) return canvas;
    const leaf = (x: number, y: number, angle: number, long: number, wide: number, tone: string) => {
      pen.save();
      pen.translate(x, y);
      pen.rotate(angle);
      pen.fillStyle = tone;
      pen.beginPath();
      pen.moveTo(0, 0);
      pen.quadraticCurveTo(long * 0.45, -wide, long, wide * 0.25);
      pen.quadraticCurveTo(long * 0.45, wide, 0, 0);
      pen.fill();
      pen.restore();
    };
    const green = () => `hsl(${128 + random() * 34} ${16 + random() * 16}% ${15 + random() * 15}%)`;
    if (kind < 3) {
      const base = kind === 2 ? 330 : 300, middle = 96;
      pen.fillStyle = kind === 1 ? "#4d3a30" : "#3b3f40";
      pen.beginPath();
      pen.moveTo(middle - 34, base);
      pen.lineTo(middle + 34, base);
      pen.lineTo(middle + 25, 384);
      pen.lineTo(middle - 25, 384);
      pen.fill();
      if (kind === 0) for (let i = 0; i < 30; i += 1) {
        const a = -Math.PI / 2 + (random() - 0.5) * 2.5, long = 120 + random() * 150, steps = 14;
        const bend = (random() - 0.3) * 1.1 * Math.sign(Math.cos(a) || 1);
        let x = middle + (random() - 0.5) * 20, y = base, way = a;
        for (let s = 0; s < steps; s += 1) {
          x += (Math.cos(way) * long) / steps;
          y += (Math.sin(way) * long) / steps;
          way += bend / steps;
          leaf(x, y, way + 0.55, 30 + random() * 14, 5, green());
          leaf(x, y, way - 0.55, 30 + random() * 14, 5, green());
        }
      }
      if (kind === 1) for (let i = 0; i < 130; i += 1) {
        const a = random() * Math.PI * 2, r = Math.sqrt(random()) * 88;
        leaf(middle + Math.cos(a) * r * 0.92, 178 + Math.sin(a) * r * 1.25, random() * 6.3, 26 + random() * 20, 11, green());
      }
      if (kind === 1) {
        pen.fillStyle = "#2a2420";
        pen.fillRect(middle - 3, 210, 6, 92);
      }
      if (kind === 2) for (let i = 0; i < 46; i += 1) leaf(middle + (random() - 0.5) * 46, base + 4, -Math.PI / 2 + (random() - 0.5) * 2.3, 46 + random() * 60, 8, green());
    } else {
      // Dây phơi: ba cái áo và một chiếc khăn.
      pen.strokeStyle = "#565b5c";
      pen.lineWidth = 2;
      pen.beginPath();
      pen.moveTo(0, 60);
      pen.quadraticCurveTo(128, 74, 256, 60);
      pen.stroke();
      const shirt = (x: number, tone: string, size: number) => {
        pen.fillStyle = tone;
        pen.beginPath();
        pen.moveTo(x - 12 * size, 68);
        pen.lineTo(x - 33 * size, 80);
        pen.lineTo(x - 40 * size, 112 * size + 8);
        pen.lineTo(x - 27 * size, 116 * size + 8);
        pen.lineTo(x - 23 * size, 100);
        pen.lineTo(x - 24 * size, 168 * size);
        pen.lineTo(x + 24 * size, 166 * size);
        pen.lineTo(x + 23 * size, 100);
        pen.lineTo(x + 27 * size, 116 * size + 8);
        pen.lineTo(x + 40 * size, 112 * size + 8);
        pen.lineTo(x + 33 * size, 80);
        pen.lineTo(x + 12 * size, 68);
        pen.quadraticCurveTo(x, 80, x - 12 * size, 68);
        pen.fill();
      };
      shirt(50, "#8d8a80", 1);
      shirt(128, "#3f5a5e", 1.08);
      shirt(206, "#7d4a37", 0.95);
    }
    return canvas;
  });
}

function stack(gl: WebGL2RenderingContext, pages: TexImageSource[], width: number, height: number): WebGLTexture {
  const made = gl.createTexture();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D_ARRAY, made);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.floor(Math.log2(Math.max(width, height))) + 1, gl.RGBA8, width, height, pages.length);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  pages.forEach((page, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, width, height, 1, gl.RGBA, gl.UNSIGNED_BYTE, page));
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return made;
}

/** Nhiễu mịn lặp được, bốn kênh bốn mẫu khác nhau: vân bê tông, vết ố. */
function clouds(size = 256): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  canvas.width = canvas.height = size;
  if (!pen) return canvas;
  const image = pen.createImageData(size, size);
  let seed = 19;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let channel = 0; channel < 3; channel += 1) {
    const total = new Float32Array(size * size);
    for (let cells = 8, power = 0.5; cells <= 128; cells *= 2, power *= 0.55) {
      const grid = Float32Array.from({ length: cells * cells }, random), step = size / cells;
      for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
        const gx = x / step, gy = y / step, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
        const pick = (i: number, j: number) => grid[((iy + j) % cells) * cells + ((ix + i) % cells)];
        total[y * size + x] += power * mix(mix(pick(0, 0), pick(1, 0), sx), mix(pick(0, 1), pick(1, 1), sx), sy);
      }
    }
    for (let i = 0; i < total.length; i += 1) image.data[i * 4 + channel] = Math.min(255, Math.max(0, (total[i] / 1.05 - 0.22) * 1.8 * 255));
  }
  for (let i = 0; i < size * size; i += 1) image.data[i * 4 + 3] = 255;
  pen.putImageData(image, 0, 0);
  return canvas;
}

const FacadeScene: Make<FacadeData> = async (canvas, data) => {
  const gl = open(canvas, { antialias: false }), night = build(gl, FULL, SCENE), full = sheet(gl);
  const [film, atlas] = await Promise.all([picture(data.film), picture(data.tiles)]);
  const front = texture(gl, film), noise = texture(gl, clouds(), { repeat: true });
  const wide = atlas.naturalWidth / 4, high = atlas.naturalHeight / 3;
  const tiles = stack(gl, Array.from({ length: 12 }, (_, i) => {
    const page = document.createElement("canvas");
    page.width = wide;
    page.height = high;
    page.getContext("2d")?.drawImage(atlas, (i % 4) * wide, Math.floor(i / 4) * high, wide, high, 0, 0, wide, high);
    return page;
  }), wide, high);
  const props = stack(gl, things(), 256, 384);
  let width = 1, height = 1;

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt, enter }: Frame) {
      const aspect = width / height, tall = aspect < 0.8;
      const move = (points: readonly (readonly [number, number])[]) => track(points)(p);
      const start = 0.1, f1 = NIGHT.free[0] + 0.12, [a0, a1] = [NIGHT.all[0] - 0.04, NIGHT.all[1]], [n0, n1] = NIGHT.near;
      // Bốn chỗ đứng máy: sát ô cửa, lùi ra thấy 15 ô, lùi nữa thấy cả toà nhà, rồi tiến vào ô cuối.
      const path = (a: number, b: number, c: number, d: number) => move([[0, a], [start, a], [f1, b], [a0, b], [a1, c], [n0, c], [n1, d]]);
      const eye: [number, number, number] = tall
        ? [path(-0.6, -2.6, -6.5, 21.6), path(-0.6, -4.4, 2.2, -1.1), path(4.3, 27, 37, 5.4)]
        : [path(-1.75, -9.6, -15, 19.0), path(-0.42, -3.4, 3.0, -0.7), path(3.15, 17.5, 25, 4.3)];
      const look: Vec3 = tall
        ? [path(-0.26, 0, 0.6, 22.2), path(-0.72, -3.3, -2.6, -1.2), 0]
        : [path(-1.3, -4.9, -4.9, 20.7), path(0.02, -0.1, 0.4, 0.0), 0];
      eye[2] -= (1 - enter) * -0.5 + seg(p, [0, start]) * 0.25;
      eye[0] += tilt.x * mix(0.16, 0.8, ease(p, [start, f1]) - ease(p, NIGHT.near) * 0.8) + Math.sin(time * 0.2) * 0.02;
      eye[1] -= tilt.y * 0.1;
      const ahead = unit(minus(look, eye)), right = unit(cross(ahead, [0, 1, 0])), up = cross(right, ahead), span = Math.tan((tall ? 0.86 : 0.74) / 2);
      gl.disable(gl.DEPTH_TEST);
      night.use();
      bind(gl, night, "uFilm", 0, front);
      bind(gl, night, "uNoise", 1, noise);
      bind(gl, night, "uTiles", 2, tiles, gl.TEXTURE_2D_ARRAY);
      bind(gl, night, "uThings", 3, props, gl.TEXTURE_2D_ARRAY);
      gl.uniform3f(night.at("uEye"), ...eye);
      gl.uniform3f(night.at("uRight"), right[0] * span * aspect, right[1] * span * aspect, right[2] * span * aspect);
      gl.uniform3f(night.at("uUp"), up[0] * span, up[1] * span, up[2] * span);
      gl.uniform3f(night.at("uAhead"), ...ahead);
      gl.uniform2f(night.at("uSize"), canvas.width, canvas.height);
      gl.uniform4f(night.at("uCrop"), ...data.crop);
      const whole = ease(p, NIGHT.all) - ease(p, NIGHT.near);
      gl.uniform3f(night.at("uShade"), tall ? 0.6 : 0.62 + whole * 0.06, tall ? 0.985 : 0.74 + whole * 0.22, tall ? 0 : whole * 0.4);
      for (const [name, value] of [["uTime", time], ["uFree", ease(p, NIGHT.free)], ["uAll", seg(p, NIGHT.all)], ["uLift", ease(p, NIGHT.lift)], ["uTall", Number(tall)], ["uSkip", data.skip]] as const) gl.uniform1f(night.at(name), value);
      full.draw();
      return true;
    },
    dispose() {},
  };
};

export default FacadeScene;
