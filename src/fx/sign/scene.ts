import { clamp01, ease, mix } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, sheet, texture } from "../gl";
import type { Frame, Make } from "../stage";

// Bật đèn trên ảnh thật. Tấm biển gỗ chia thành nhiều ô, mỗi ô một dải đèn; cuộn tới đâu đèn sáng tới đó.
// Ảnh gốc là lúc đèn đã sáng. Phần ấm và sáng của ảnh chính là ánh đèn, nên tắt đèn = rút phần đó ra; quầng sáng quanh biển được cộng thêm theo số ô đang sáng.

/** Một hình chữ nhật trên ảnh: trái, trên, phải, dưới (0..1, gốc trên trái). */
export type Box = readonly [number, number, number, number];
export type SignData = {
  photo: string;
  /** Khung ngoài của tấm biển. */
  board: Box;
  /** Các ô đèn, theo thứ tự bật; nhiều nhất MOST ô. */
  cells: readonly Box[];
};

const MOST = 12;
/** Ô đầu bật ở nhịp nào, và từ ô đầu tới ô cuối dài bao nhiêu. */
const FIRST = 0.14, SPREAD = 0.416;

const WALL = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uPhoto;
uniform vec4 uCells[${MOST}], uBoard;
uniform float uOn[${MOST}], uTotal, uTime;
uniform int uMany;
uniform vec2 uScale, uMove;
out vec4 color;
${FILMIC}
float box(vec2 p, vec4 b) { vec2 c = (b.xy + b.zw) * 0.5, h = (b.zw - b.xy) * 0.5, d = abs(p - c) - h; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
void main() {
  vec2 at = (vec2(vUv.x, 1.0 - vUv.y) - uMove) / uScale, inside = clamp(at, 0.001, 0.999);
  vec3 y = texture(uPhoto, vec2(inside.x, 1.0 - inside.y)).rgb, c = undevelop(y);
  float lum = dot(y, vec3(0.3, 0.59, 0.11)), warm = clamp((y.r - y.b) / (y.r + 0.02) * 2.1 - 0.28, 0.0, 1.0);
  // Ô chứa điểm này đang sáng tới đâu; ngoài biển thì tính theo tổng số ô.
  float on = uTotal, best = 1e3;
  for (int i = 0; i < uMany; i++) {
    float d = box(at, uCells[i]);
    if (d < best) { best = d; on = mix(uOn[i], uTotal, smoothstep(0.004, 0.03, d)); }
  }
  // Tắt đèn: rút màu ấm, hạ sáng ở đúng chỗ đèn chiếu; gỗ và tường chỉ còn ánh trời xanh nhạt lọt vào.
  float lamp = warm * smoothstep(0.10, 0.55, lum);
  vec3 cold = vec3(dot(c, vec3(0.3, 0.59, 0.11))) * mix(1.0, 0.13, lamp) * vec3(0.80, 0.94, 1.06), off = cold * 0.20;
  float edge = max(box(at, uBoard), 0.0);
  vec3 wall = mix(off, c * 0.86, clamp(on, 0.0, 1.25));
  // Quầng ấm hắt ra tường quanh biển.
  wall += c * vec3(1.0, 0.62, 0.30) * exp(-edge * 11.0) * smoothstep(0.0, 0.02, edge) * uTotal * 1.1;
  wall *= mix(1.0, 0.24 + 0.76 * exp(-edge * edge * 26.0), smoothstep(0.0, 0.04, edge) * 0.8);
  // Hết ảnh thì chìm vào bóng tối, không để lộ mép.
  vec2 rim = smoothstep(vec2(0.0), vec2(0.16, 0.12), at) * smoothstep(vec2(1.0), vec2(0.86, 0.88), at);
  if (uScale.x >= 1.0) rim.x = 1.0;
  if (uScale.y >= 1.0) rim.y = 1.0;
  wall = mix(vec3(0.0042, 0.0085, 0.0068), wall, rim.x * rim.y);
  color = vec4(develop(wall) + grain(gl_FragCoord.xy + fract(uTime) * 57.0) * 0.016, 1.0);
}`;

const SignScene: Make<SignData> = async (canvas, data) => {
  const gl = open(canvas, { antialias: false }), wall = build(gl, FULL, WALL), full = sheet(gl), image = await picture(data.photo), photo = texture(gl, image), own = image.naturalWidth / image.naturalHeight;
  const cells = data.cells.slice(0, MOST), [left, top, right, bottom] = data.board, starts = cells.map((_, i) => FIRST + (i * SPREAD) / Math.max(1, cells.length - 1));
  let width = 1, height = 1;
  /** Đèn vừa bật thì chớp hai nhịp rồi mới sáng hẳn. */
  const spark = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t < 0.18 ? 0.55 : t < 0.32 ? 0.08 : t < 0.46 ? 0.85 : t < 0.56 ? 0.35 : mix(0.8, 1, (t - 0.56) / 0.44));

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, push = 1 + 0.05 * ease(p, [0, 1]);
      // Biển nằm bên phải khung ngang, hoặc nửa trên khung dọc.
      const share = (tall ? 1.3 : aspect > 1.2 ? 0.86 : 0.98) * push, scale = [share, (share * aspect) / own] as const, centre = [(left + right) / 2, (top + bottom) / 2];
      const target = tall ? [0.5, 0.31] : [aspect > 1.2 ? 0.665 : 0.6, 0.5];
      const lamps = starts.map((from) => spark((p - from) / 0.05)), total = lamps.reduce((sum, value) => sum + value, 0) / lamps.length;
      const hum = 1 + 0.008 * Math.sin(time * 7.3) * Math.sin(time * 3.1);
      wall.use();
      bind(gl, wall, "uPhoto", 0, photo);
      gl.uniform1i(wall.at("uMany"), cells.length);
      gl.uniform4fv(wall.at("uCells"), new Float32Array(cells.flat()));
      gl.uniform4f(wall.at("uBoard"), left, top, right, bottom);
      gl.uniform1fv(wall.at("uOn"), new Float32Array(lamps.map((value) => clamp01(value) * hum)));
      gl.uniform1f(wall.at("uTotal"), total * hum);
      gl.uniform1f(wall.at("uTime"), time);
      gl.uniform2f(wall.at("uScale"), ...scale);
      gl.uniform2f(wall.at("uMove"), target[0] - centre[0] * scale[0] - tilt.x * 0.004, target[1] - centre[1] * scale[1] - tilt.y * 0.004);
      full.draw();
      return true;
    },
    dispose() {},
  };
};

export default SignScene;
