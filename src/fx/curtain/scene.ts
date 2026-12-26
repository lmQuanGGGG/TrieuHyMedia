import { ease, mix, seg, track } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, sheet, texture } from "../gl";
import type { Frame, Make } from "../stage";
import { READ, screenAt } from "./beats";

// Rạp chiếu: màn hình ngang đang chiếu cận cảnh, rồi hai tấm màn nhung khép lại từ hai bên, để hở đúng một khung dọc.
// Phim chiếu đè lên cả nếp vải như trong rạp thật; ánh màn hình hắt ra mép màn và xuống sàn gỗ. Khép xong thì phim vuốt lên từng màn hình của ứng dụng.
// Cả cảnh là một lượt shader: mỗi điểm ảnh bắn một tia, gặp sàn, màn nhung hay màn chiếu thì tô.

export type CurtainData = {
  /** Phim đang chiếu lúc mở màn, bản sạch không nút bấm. Các khung đều dọc, tỉ lệ 1:2. */
  film: string;
  /** Các màn hình ứng dụng, vuốt lên lần lượt. Tấm đầu là chính `film` nhưng có đủ nút. */
  screens: readonly string[];
  /** Tâm của cận cảnh trên `film`, tính từ trên xuống (0..1). */
  hold: number;
};

const SHOT = 0.5;

const ROOM = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uFilm, uFull, uScreen, uNext;
uniform vec2 uSize, uView, uShift;
uniform vec3 uEye;
uniform float uGap, uDrag, uSpan, uZoom, uHold, uUi, uTurn, uTime, uPower, uFar;
out vec4 color;
${FILMIC}
float hash(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
const float CLOTH = 0.14, FLOOR = -0.10;

// Hình đang chiếu tại một điểm trên mặt phẳng màn, màu ánh sáng.
vec3 film(vec2 p, float lod) {
  float wide = uZoom, tall = wide * 2.0;
  vec2 uv = vec2(p.x / wide + 0.5, (p.y - 0.5) / tall + mix(1.0 - uHold, 0.5, smoothstep(2.2, 0.5, wide)));
  vec2 edge = smoothstep(vec2(0.0), vec2(0.004), uv) * smoothstep(vec2(1.0), vec2(0.996), uv);
  vec3 c = mix(textureLod(uFilm, uv, lod).rgb, textureLod(uFull, uv, lod).rgb, uUi);
  if (uTurn > 0.0) {
    float y = uv.y - uTurn;
    c = y > 0.0 ? textureLod(uScreen, vec2(uv.x, y), lod).rgb : textureLod(uNext, vec2(uv.x, y + 1.0), lod).rgb;
    c *= smoothstep(0.0, 0.004, abs(y));
  }
  return undevelop(c) * edge.x * edge.y;
}

// Nếp vải: u là toạ độ dọc tấm vải, nên khi kéo màn thì nếp giãn ra hoặc dồn lại chứ không trượt.
float folds(float u, float y) {
  u += 0.55 * noise(vec2(u * 0.6, 3.0)) + 0.22 * noise(vec2(u * 0.9, y * 0.9)) + 0.02 * sin(uTime * 0.5 + u);
  float a = 0.5 - 0.5 * cos(u * 6.2831853), b = noise(vec2(u * 1.7, y * 0.6 + 7.0));
  return a * (0.66 + 0.5 * b) + 0.13 * sin(u * 12.5663706 + 1.4 + b * 3.0) * (1.0 - 0.6 * y);
}
float inner(float side, float y) {
  float low = 1.0 - y;
  return uGap + uDrag * low * low * 0.5 + 0.006 * sin(y * 7.0 + side * 2.0) + 0.004 * sin(y * 17.0);
}

vec3 cloth(vec3 p, float side, float gap, vec3 view, float lod) {
  float along = (p.x * side - gap) / uSpan, u = along * 10.0 + side * 40.0, e = 0.012;
  float tight = clamp(1.55 - uSpan * 0.55, 0.45, 1.5);
  float h = folds(u, p.y), hu = folds(u + e, p.y) - h, hy = folds(u, p.y + 0.02) - h;
  float deep = 0.062 * tight;
  vec3 n = normalize(vec3(-side * hu / e * 10.0 / uSpan * deep, -hy / 0.02 * deep * 0.8, 1.0));
  float shade = mix(0.10, 1.0, smoothstep(-0.05, 0.62, h)), nap = 0.84 + 0.32 * noise(vec2(p.x * 520.0, p.y * 170.0)) * noise(vec2(p.x * 40.0, p.y * 9.0));
  float graze = pow(1.0 - clamp(dot(n, view), 0.0, 1.0), 1.25);
  vec3 dye = vec3(0.012, 0.034, 0.070), sheen = vec3(0.13, 0.24, 0.40);
  // Phim chiếu thẳng từ phía khán giả nên in luôn lên vải.
  vec3 lit = film(p.xy + n.xy * 0.02, max(lod, 1.4)) * max(n.z, 0.0) * 1.1;
  vec3 c = lit * (dye * 2.2 + 0.012 + sheen * graze * 1.7) * uPower;
  // Ánh màn hình hắt ra: sáng nhất ở mép, chỉ bắt vào sườn nếp quay về phía khe.
  float off = max(p.x * side - gap, 0.0);
  vec3 spill = film(vec2(side * gap * 0.3, clamp(p.y, 0.1, 0.9)), 6.0) * (0.35 + 0.65 * clamp(-n.x * side * 1.6 + 0.35, 0.0, 1.0));
  c += spill * (dye * 5.0 + sheen * (0.25 + graze * 1.6)) * exp(-off * 5.0) * 2.4 * uPower;
  // Đèn chân sân khấu, ấm, từ dưới hắt lên và yếu dần.
  float pool = 0.66 + 0.34 * cos(p.x * 7.4 + 0.6), rise = p.y - FLOOR;
  vec3 warm = vec3(1.0, 0.66, 0.38) * pool / (1.0 + rise * rise * 11.0);
  c += warm * (dye * 1.6 + vec3(0.20, 0.21, 0.24) * (0.06 + graze)) * max(dot(n, normalize(vec3(0.35, -0.5, 0.7))), 0.0) * 1.7;
  c += (dye * 0.5 + sheen * graze * 0.20) * vec3(0.6, 0.8, 1.0) * max(dot(n, normalize(vec3(-0.5, 0.4, 0.7))), 0.0);
  c *= shade * nap;
  // Gấu màn: đường may và dải gấp ở chân.
  float hem = p.y - (FLOOR + 0.012);
  c *= 1.0 - 0.45 * smoothstep(0.004, 0.0, abs(hem - 0.050)) - 0.25 * smoothstep(0.014, 0.0, hem);
  c *= smoothstep(0.0, 0.02, off) * 0.55 + 0.45;
  return c;
}

// Mọi thứ phía trên sàn, nhìn theo một tia.
vec3 stage(vec3 from, vec3 way, float lod) {
  float t = (CLOTH - from.z) / way.z;
  vec3 p = from + way * t;
  float side = sign(p.x), gap = inner(side, p.y);
  if (p.y > FLOOR + 0.012 && abs(p.x) > gap) return cloth(p, side, gap, normalize(-way), lod);
  p = from + way * (-from.z / way.z);
  vec3 c = vec3(0.0);
  if (p.y > 0.0 && p.y < 1.0) {
    c = film(p.xy, lod) * uPower;
    // Mép màn đổ bóng mảnh lên màn chiếu.
    c *= 0.55 + 0.45 * smoothstep(0.0, 0.035, gap - abs(p.x));
  } else if (p.y > FLOOR) {
    c = film(vec2(p.x, 0.12), 6.0) * 0.06 * uPower * smoothstep(FLOOR - 0.02, 0.0, p.y);
  }
  return c;
}

vec3 boards(vec3 p, vec3 way) {
  float line = p.x * 5.5, id = floor(line), f = fract(line);
  float end = p.z * 0.55 + hash(vec2(id, 2.0)) * 5.0, joint = fract(end);
  float grainy = noise(vec2(p.x * 160.0 + id * 9.0, p.z * 5.0)) * 0.6 + noise(vec2(p.x * 52.0, p.z * 2.2 + id)) * 0.4;
  vec3 wood = mix(vec3(0.018, 0.011, 0.008), vec3(0.062, 0.036, 0.024), grainy) * (0.7 + 0.6 * hash(vec2(id, floor(end))));
  float seam = smoothstep(0.0, 0.03, f) * smoothstep(1.0, 0.97, f) * smoothstep(0.0, 0.006, joint);
  // Sàn đánh bóng: soi khung hình, nhoè dần khi ra xa màn.
  float far = max(p.z - CLOTH, 0.0), glance = 0.10 + 0.75 * pow(1.0 - clamp(-normalize(way).y, 0.0, 1.0), 3.0);
  vec3 mirror = vec3(0.0);
  float spin = hash(gl_FragCoord.xy);
  for (int i = 0; i < 5; i++) {
    float k = (float(i) + spin) / 5.0 - 0.5;
    vec3 bounce = vec3(way.x + (grainy - 0.5) * 0.05, -way.y * (1.0 + k * 0.5 * (0.2 + far)), way.z);
    mirror += stage(vec3(p.x + k * 0.02 * far, FLOOR + 0.0005, p.z), bounce, 1.5 + far * 2.4);
  }
  mirror /= 5.0;
  vec3 glow = film(vec2(clamp(p.x, -uGap * 0.6, uGap * 0.6), 0.3), 6.5) * exp(-far * 2.2) * exp(-max(abs(p.x) - uGap, 0.0) * 3.0) * uPower;
  vec3 c = wood * (glow * 1.6 + vec3(1.0, 0.72, 0.46) * 0.42 * exp(-far * 3.2) * (0.7 + 0.3 * cos(p.x * 7.4 + 0.6)) + 0.05) + mirror * glance * (0.6 + 0.4 * grainy);
  return c * seam;
}

void main() {
  vec2 at = (vUv * 2.0 - 1.0) * uView + uShift;
  vec3 way = vec3(at.x, at.y, -uEye.z), c;
  float down = way.y < 0.0 ? (FLOOR - uEye.y) / way.y : 1e5, near = (CLOTH - uEye.z) / way.z;
  vec3 low = uEye + way * down;
  // Sàn trước màn thì gặp trước; sau màn chỉ thấy qua khe hở.
  bool gapped = abs(uEye.x + way.x * near) < inner(sign(uEye.x + way.x * near), 0.0);
  if (down < near || (gapped && low.z > 0.0 && down < 1.0)) c = boards(low, way);
  else c = stage(uEye, way, 0.0);
  vec2 v = vUv - 0.5;
  c *= 1.0 - 0.85 * dot(v, v);
  c *= 1.0 - uFar * 0.9 * smoothstep(0.64, 0.40, vUv.y); // máy dọc: nửa dưới tối đi cho chữ
  color = vec4(develop(c) + grain(gl_FragCoord.xy + fract(uTime) * 60.0) * 0.014, 1.0);
}`;

const CurtainScene: Make<CurtainData> = async (canvas, data) => {
  const gl = open(canvas, { antialias: false }), room = build(gl, FULL, ROOM), full = sheet(gl);
  const film = texture(gl, await picture(data.film));
  const screens = data.screens.map(() => film);
  let width = 1, height = 1, dead = false;
  void (async () => {
    for (let i = 0; i < data.screens.length; i += 1) {
      const image = await picture(data.screens[i]).catch(() => undefined);
      if (dead || !image || gl.isContextLost()) return;
      screens[i] = texture(gl, image);
    }
  })();

  /** Khe hở giữa hai màn, theo tiến độ. Đơn vị: nửa bề ngang, màn chiếu cao 1. */
  const closing = (open: number) => track([[0, open], [0.09, open], [0.34, Math.min(0.33, open * 0.82)], [0.46, SHOT / 2 - 0.011], [1, SHOT / 2 - 0.011]]);

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, count = data.screens.length;
      // Khung nhìn: máy ngang cho màn chiếu cao 76% khung, máy dọc 58% để còn chỗ cho chữ bên dưới.
      const high = tall ? 1 / 0.6 : 1 / 0.74, view = [(high * aspect) / 2, high / 2] as const;
      const open = Math.max(view[0] * 1.16, 0.42), gap = closing(open), now = gap(p), drag = (gap(Math.max(0, p - 0.035)) - now) * 0.8;
      const first = tall ? Math.min(2.39, view[0] * 2 * 1.5) : Math.max(2.39, view[0] * 2 * 1.02);
      const zoom = track([[0, first], [0.12, first * 0.985], [0.44, SHOT], [1, SHOT]])(p);
      // Khép xong thì máy lia để khung dọc nằm lệch phải, nhường chỗ cho chữ.
      const aside = tall ? 0 : ease(p, [0.2, 0.5]) * Math.min(0.62, view[0] * 0.42);
      const eye: [number, number, number] = [tilt.x * 0.05, 0.42 - tilt.y * 0.03, 2.7 - ease(p, [0.3, 1]) * 0.12];
      const reach = eye[2] / 2.7, read = ease(p, READ);
      let turn = 0, at = 0;
      for (let i = 1; i < count; i += 1) {
        const from = screenAt(i, count) - 0.05, t = ease(p, [from, from + 0.07]);
        if (t > 0) {
          at = i - 1;
          turn = t;
        }
      }
      const settled = turn >= 1 ? at + 1 : at;
      room.use();
      bind(gl, room, "uFilm", 0, film);
      bind(gl, room, "uFull", 1, settled > 0 ? screens[settled] : screens[0]);
      bind(gl, room, "uScreen", 2, screens[at]);
      bind(gl, room, "uNext", 3, screens[Math.min(count - 1, at + 1)]);
      gl.uniform2f(room.at("uSize"), canvas.width, canvas.height);
      gl.uniform2f(room.at("uView"), view[0] * reach, view[1] * reach);
      gl.uniform2f(room.at("uShift"), -aside - tilt.x * 0.05, (tall ? 0.5 - mix(0.09, 0.2, read) * high : 0.5 - 0.055 * high) - eye[1]);
      gl.uniform3f(room.at("uEye"), ...eye);
      gl.uniform1f(room.at("uGap"), now);
      gl.uniform1f(room.at("uDrag"), drag);
      gl.uniform1f(room.at("uSpan"), Math.max(0.5, open * 1.55 - now));
      gl.uniform1f(room.at("uZoom"), zoom);
      gl.uniform1f(room.at("uHold"), data.hold);
      gl.uniform1f(room.at("uUi"), settled > 0 ? 1 : ease(p, [0.44, 0.52]));
      gl.uniform1f(room.at("uTurn"), turn > 0 && turn < 1 ? turn : 0);
      gl.uniform1f(room.at("uTime"), time);
      gl.uniform1f(room.at("uPower"), 1.0 + 0.012 * Math.sin(time * 9) * seg(p, [0, 0.01]));
      gl.uniform1f(room.at("uFar"), tall ? read : 0);
      full.draw();
      return true;
    },
    dispose() {
      dead = true;
    },
  };
};

export default CurtainScene;
