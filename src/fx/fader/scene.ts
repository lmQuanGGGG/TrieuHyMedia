import { mix } from "../ease";
import { bind, build, FILMIC, FULL, open, sheet, texture } from "../gl";
import { clouds } from "../noise";
import type { Frame, Make } from "../stage";

// Mặt bàn trộn nhìn thẳng từ trên xuống: tấm kim loại sơn mờ, bảy rãnh, bảy cần gạt. Chữ là HTML nằm trên mặt bàn, ở đây chỉ vẽ kim loại và cần.
// Đơn vị là điểm ảnh CSS, gốc ở giữa khu, z hướng về người xem. Cần gạt tính bằng khoảng cách tới khối, nên cạnh bo và bóng đều thật.

export const MANY = 7;

export type FaderData = {
  /** Bảy rãnh trên trang (phần tử dài đúng bằng quãng chạy của cần). */
  tracks: () => readonly (HTMLElement | null)[];
  /** Mức từng cần muốn tới, 0 (đầu rãnh) tới 1 (cuối rãnh). */
  want: (index: number, frame: Frame) => number;
};

const PLATE = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${FILMIC}
uniform sampler2D uMist;
uniform vec2 uSize, uEyeAt, uTilt;
uniform vec4 uTrack[${MANY}];
uniform float uUpright, uUnit;
const float FAR = 1500.0;
const vec3 SUN = vec3(-0.4650, 0.5813, 0.6675);

float box(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0) - r; }
// Cần gạt, toạ độ riêng: x ngang rãnh, y dọc rãnh, z cao. Lòng khoét cong cho đầu ngón tay, hai đầu có gân.
float cap(vec3 p) {
  float body = box(p - vec3(0.0, 0.0, 17.0), vec3(18.0, 32.0, 13.0), 5.0), dish = 60.0 - length(p.yz - vec2(0.0, 80.0));
  float rib = 0.55 * cos(p.y * 1.17) * smoothstep(6.0, 10.0, abs(p.y));
  float h = clamp(0.5 - 0.5 * (body - dish - rib) / 3.0, 0.0, 1.0);
  float d = mix(body, dish + rib, h) + 3.0 * h * (1.0 - h);
  return min(d, box(p - vec3(0.0, 0.0, 2.0), vec3(2.6, 9.0, 6.0), 1.0));
}
vec3 capNormal(vec3 p) {
  vec2 e = vec2(0.35, 0.0);
  return normalize(vec3(cap(p + e.xyy) - cap(p - e.xyy), cap(p + e.yxy) - cap(p - e.yxy), cap(p + e.yyx) - cap(p - e.yyx)));
}
vec2 turn(vec2 v) { return uUpright > 0.5 ? v : vec2(-v.y, v.x); }

void main() {
  vec2 here = (vUv - 0.5) * uSize;
  // Rãnh gần nhất; bảy cần đứng xa nhau nên mỗi điểm ảnh chỉ cần hỏi một cần.
  int best = 0;
  float near = 1e9;
  for (int i = 0; i < ${MANY}; i++) {
    vec2 q = turn(here - uTrack[i].xy);
    float d = length(vec2(q.x, max(abs(q.y) - uTrack[i].z, 0.0)));
    if (d < near) { near = d; best = i; }
  }
  vec4 track = uTrack[best];
  vec2 on = turn(here - track.xy) / uUnit, knob = vec2(0.0, mix(-track.z, track.z, track.w) / uUnit);
  float half1 = track.z / uUnit;
  vec3 sun = vec3(turn(SUN.xy), SUN.z);

  // ---- mặt kim loại sơn mờ
  vec2 q = here * 0.0027, k = mat2(0.80, 0.60, -0.60, 0.80) * here * 0.0043 + 0.37;
  float grit = texture(uMist, q).r, fine = texture(uMist, k).g, broad = textureLod(uMist, q * 0.10 + 0.3, 2.0).r;
  vec3 n = normalize(vec3((vec2(grit, fine) - 0.5) * 0.16, 1.0));
  vec3 base = vec3(0.560, 0.565, 0.525) * (0.965 + 0.05 * grit + 0.03 * fine);
  float sheen = dot(here / uSize, vec2(-0.55, 0.62)) + 0.06 * uTilt.x;
  float light = max(dot(n, SUN), 0.0) * (1.10 + 0.55 * sheen + 0.10 * broad);
  float shade = 1.0, ink = 0.0;
  if (near < 90.0 * uUnit) {
    // Bóng cần gạt đổ lên mặt bàn: đi ngược về phía đèn, hụt càng sát thì càng tối.
    vec3 from = vec3(on - knob, 0.4);
    float t = 1.0;
    for (int i = 0; i < 22; i++) {
      float d = cap(from + sun * t);
      shade = min(shade, 0.5 + 0.5 * d / (0.10 * t + 0.8));
      t += clamp(d, 1.2, 7.0);
      if (shade < 0.0 || t > 62.0) break;
    }
    shade = smoothstep(0.0, 1.0, clamp(shade, 0.0, 1.0));
    float close = clamp(cap(vec3(on - knob, 7.0)) / 15.0, 0.0, 1.0);
    light *= mix(0.16, 1.0, shade);
    base *= mix(0.62, 1.0, close);
    // Rãnh khoét: lòng tối, mép dưới bắt sáng.
    vec2 r = vec2(on.x, max(abs(on.y) - half1 - 16.0, 0.0) * sign(on.y));
    float slot = length(r) - 4.2, w = fwidth(slot);
    vec2 rim = normalize(r + 1e-5);
    float ring = smoothstep(3.4, 0.6, abs(slot - 0.8)), facing = -dot(rim, normalize(sun.xy));
    light *= 1.0 + ring * facing * 0.55;
    // Vạch khắc ở bốn mức.
    float step1 = 2.0 * half1 / 3.0, row = abs(mod(on.y + half1 + step1 * 0.5, step1) - step1 * 0.5), side = abs(on.x);
    ink = smoothstep(1.3, 0.5, row) * smoothstep(11.5, 12.5, side) * smoothstep(26.5, 25.5, side) * step(abs(on.y), half1 + 6.0) * 0.78;
    float half2 = abs(mod(on.y + half1, step1) - step1 * 0.5);
    ink = max(ink, smoothstep(1.0, 0.4, half2) * smoothstep(11.5, 12.5, side) * smoothstep(18.5, 17.5, side) * step(abs(on.y), half1) * 0.45);
    base = mix(base, vec3(0.045, 0.052, 0.048), ink);
    float inside = smoothstep(w, -w, slot);
    base = mix(base, vec3(0.010), inside);
    light = mix(light, 0.5 + 0.5 * smoothstep(-3.0, 3.0, dot(r, -sun.xy)), inside);
  }
  vec3 c = base * (vec3(1.18, 1.12, 1.02) * light + vec3(0.235, 0.250, 0.265));

  // ---- cần gạt: tia nhìn từ mắt (đứng trước giữa màn hình) xuống mặt bàn
  if (near < 78.0 * uUnit) {
    vec3 eye = vec3(turn(uEyeAt - track.xy) / uUnit - knob, FAR / uUnit), foot = vec3(on - knob, 0.0), ray = normalize(foot - eye);
    float t = (31.5 - eye.z) / ray.z, end = -eye.z / ray.z;
    vec3 p = eye + ray * t;
    bool hit = false;
    float least = 1e9;
    for (int i = 0; i < 40; i++) {
      float d = cap(p);
      least = min(least, d);
      if (d < 0.05) { hit = true; break; }
      t += d * 0.86;
      if (t > end) break;
      p = eye + ray * t;
    }
    float edge = hit ? 1.0 : smoothstep(0.9, 0.0, least) * step(0.0, p.z);
    if (edge > 0.01) {
      vec3 m = capNormal(p), v = -ray, r = reflect(ray, m);
      float line = smoothstep(1.7, 0.9, abs(p.y)) * step(p.z, 26.0) * step(8.0, p.z), dif = max(dot(m, sun), 0.0), fres = pow(1.0 - max(dot(m, v), 0.0), 4.0);
      // Đèn hộp lớn phía trên trái, trần sáng nhạt, nhựa đen nhám.
      float soft = smoothstep(0.62, 0.98, dot(r, sun)), sky = smoothstep(-0.2, 1.0, r.z);
      vec3 body = mix(vec3(0.0145, 0.0155, 0.0150), vec3(0.62, 0.60, 0.53), line);
      vec3 s = body * (vec3(1.45, 1.36, 1.22) * dif + 0.42) + (0.020 + 0.16 * fres) * sky * vec3(0.90, 0.96, 1.0) + soft * 0.105 * vec3(1.0, 0.95, 0.86) * (1.0 - line * 0.7);
      s *= mix(0.45, 1.0, smoothstep(2.0, 20.0, p.z));
      c = mix(c, s, edge);
    }
  }
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const FaderScene: Make<FaderData> = async (canvas, data) => {
  const gl = open(canvas), plate = build(gl, FULL, PLATE), full = sheet(gl), mist = texture(gl, clouds(), { repeat: true });
  const at = new Float32Array(MANY), speed = new Float32Array(MANY), tracks = new Float32Array(MANY * 4);
  let width = 1, height = 1, first = true;

  return {
    resize(nextWidth, nextHeight, target) {
      gl.viewport(0, 0, target.width, target.height);
      width = nextWidth;
      height = nextHeight;
    },
    draw(frame: Frame) {
      const box = canvas.getBoundingClientRect(), lines = data.tracks();
      let moving = false, upright = 1;
      lines.forEach((element, i) => {
        if (!element) return;
        const line = element.getBoundingClientRect(), standing = line.height > line.width, want = data.want(i, frame);
        if (first) at[i] = want;
        // Lò xo tắt dần, tới nấc thì đứng.
        const steps = Math.max(1, Math.ceil(frame.dt / 0.008)), dt = frame.dt / steps;
        for (let s = 0; s < steps; s += 1) {
          speed[i] += ((want - at[i]) * 520 - speed[i] * 38) * dt;
          at[i] += speed[i] * dt;
        }
        if (Math.abs(want - at[i]) + Math.abs(speed[i]) * 0.02 > 0.0008) moving = true;
        else at[i] = want;
        tracks.set([line.left + line.width / 2 - box.left - box.width / 2, box.top + box.height / 2 - line.top - line.height / 2, (standing ? line.height : line.width) / 2, at[i]], i * 4);
        upright = standing ? 1 : 0;
      });
      first = false;
      plate.use();
      bind(gl, plate, "uMist", 0, mist);
      gl.uniform2f(plate.at("uSize"), width, height);
      gl.uniform2f(plate.at("uEyeAt"), 0, box.top + box.height / 2 - window.innerHeight / 2);
      gl.uniform2f(plate.at("uTilt"), frame.tilt.x, frame.tilt.y);
      gl.uniform4fv(plate.at("uTrack"), tracks);
      gl.uniform1f(plate.at("uUpright"), upright);
      gl.uniform1f(plate.at("uUnit"), mix(0.78, 1, Math.min(1, Math.max(0, (width - 390) / 900))));
      gl.disable(gl.DEPTH_TEST);
      full.draw();
      return moving;
    },
    dispose() {},
  };
};

export default FaderScene;
