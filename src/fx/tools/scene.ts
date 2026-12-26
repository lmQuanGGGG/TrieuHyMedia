import { clamp01, mix, smooth } from "../ease";
import { bind, open, texture } from "../gl";
import type { Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { camera, views } from "../views";
import { BEATS, SHELF } from "./beats";

// Kệ đồ nghề: một tấm gỗ óc chó dài mười tám mét, tám món đồ của tám việc công ty làm, dựng bằng Blender. Máy quay trượt dọc kệ,
// dừng trước từng món. Nắng qua song cửa đã nằm sẵn trong hình; bóng cành lá ngoài cửa thì vẽ thêm lúc chạy để mảng nắng khẽ động.

export type ToolsData = {
  /** Màn dọc: khối chữ của nhịp thứ i bắt đầu ở đâu, tính theo phần bề cao khung hình. Kệ nằm ngay trên nó. */
  top: (i: number) => number;
};

/** Chỗ máy nhìn vào (x); màn ngang: bề cao khung hình ở mặt đồ vật; màn dọc: bề ngang; món đồ cao chừng nào. Đều là mét. */
type Stop = readonly [x: number, tall: number, wide: number, high: number];
const STOPS: readonly Stop[] = [
  [-0.18, 1.9, 1.5, 0.5],
  [0.435, 1.24, 1.0, 0.43],
  [2.435, 1.02, 0.8, 0.3],
  [4.45, 1.06, 0.84, 0.32],
  [6.53, 1.14, 0.86, 0.44],
  [8.43, 1.08, 1.0, 0.32],
  [10.39, 1.14, 0.92, 0.46],
  [12.4, 0.98, 0.72, 0.34],
  [14.42, 1.0, 0.76, 0.44],
  [16.12, 1.24, 1.05, 0.2],
];
/** Mặt đồ vật cách tường chừng này; mặt kệ cao chừng này; từ mặt kệ tới mép dưới của nó, nhìn từ chỗ máy đứng, dày chừng này. */
const FRONT = -0.2, BOARD = 0.95, THICK = 0.13;

const OWN = `
uniform sampler2D uLeaves;
uniform float uTime, uPlain;
vec3 finish(vec3 c[LAYERS], vec3 at, vec3 normal, int kind) {
  vec3 color1 = c[0];
  // Bóng cành lá đổ theo đúng hướng nắng, chỉ hiện trên những mảng tường đang có nắng.
  float sun = clamp((dot(color1, vec3(0.3, 0.59, 0.11)) - 0.815) / 0.125, 0.0, 1.0);
  if (sun > 0.0 && at.y > -0.02) {
    vec2 to = vec2(at.x * 0.731 - at.y * 0.682, at.z * 0.839 + (at.x * 0.682 + at.y * 0.731) * 0.545);
    float sway = sin(uTime * 0.55 + to.x * 0.7) * 0.018 + sin(uTime * 1.3 + to.x * 2.1) * 0.006;
    float leaves = textureLod(uLeaves, to * vec2(0.62, 0.74) + vec2(sway, sway * 0.6), 2.4).r;
    leaves = max(leaves, textureLod(uLeaves, to * vec2(0.86, 0.98) + vec2(0.37 - sway * 1.6, 0.21), 3.2).r * 0.7);
    // Chỗ song cửa đã che bớt nắng thì lá chỉ che thêm phần còn lại, nên hai bóng nhập vào nhau chứ không để hở viền sáng.
    const vec3 SHADE = vec3(0.87, 0.808, 0.75), SUN = vec3(0.98, 0.933, 0.87);
    color1 *= mix(SHADE, SUN, min(sun, 1.0 - leaves * 0.92)) / mix(SHADE, SUN, sun);
  }
  // Màn dọc: mảng tường dưới kệ là chỗ của chữ nên lặng dần thành một màu.
  color1 = mix(color1, vec3(0.871, 0.82, 0.769), smoothstep(0.878, 0.8, at.z) * uPlain);
  return color1 + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) * 0.008;
}`;

/** Vài cành lá thưa, vẽ một lần lên canvas rồi để card đồ hoạ làm nhoè. Lặp lại được theo cả hai chiều. */
function branches(): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), size = 512;
  canvas.width = canvas.height = size;
  const paint = canvas.getContext("2d");
  if (!paint) return canvas;
  paint.fillStyle = "#000";
  paint.fillRect(0, 0, size, size);
  paint.fillStyle = paint.strokeStyle = "#fff";
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const leaf = (x: number, y: number, turn: number, long: number) => {
    for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
      paint.save();
      paint.translate(x + dx, y + dy);
      paint.rotate(turn);
      paint.beginPath();
      paint.moveTo(0, 0);
      paint.quadraticCurveTo(long * 0.45, -long * 0.24, long, 0);
      paint.quadraticCurveTo(long * 0.45, long * 0.24, 0, 0);
      paint.fill();
      paint.restore();
    }
  };
  for (const [x0, y0, turn0, count] of [[40, 90, 0.5, 11], [300, 330, -0.35, 9]] as const) {
    let x = x0, y = y0, turn = turn0;
    for (let i = 0; i < count; i += 1) {
      leaf(x, y, turn + (i % 2 ? 0.9 : -0.8) + (random() - 0.5) * 0.5, 44 + random() * 26);
      x += Math.cos(turn) * 24;
      y += Math.sin(turn) * 24;
      turn += (random() - 0.45) * 0.2;
    }
  }
  return canvas;
}

const ToolsScene: Make<ToolsData> = async (canvas, { top }) => {
  const gl = open(canvas), small = window.matchMedia("(max-width: 760px), (hover: none)").matches;
  const eyeAt = (x: number): Vec3 => [x, -2.3, 1.42];
  const room = await views(gl, { folder: "/fx/tools/v1", size: 1024, set: "d", main: small ? 3 : 5, fill: 1, start: eyeAt(STOPS[0][0]), own: OWN });
  const leaves = texture(gl, branches(), { repeat: true });
  void room.warm();
  let aspect = 1.6, high = 900;
  /** Màn dọc: mỗi chỗ dừng một cặp [bề cao khung hình, vạch mặt kệ], sao cho món đồ nằm gọn giữa menu và khối chữ. */
  let upright: readonly (readonly [tall: number, board: number])[] = [];

  return {
    resize(width, height, target) {
      gl.viewport(0, 0, target.width, target.height);
      aspect = width / height;
      high = height;
      upright = STOPS.map(([, , wide, item], i) => {
        const line = Math.min(0.62, top(i) - 12 / high), tall = Math.max(wide / aspect, (item + THICK) / Math.max(0.12, line - 70 / high));
        return [tall, Math.min(0.5, line - THICK / tall)] as const;
      });
    },
    draw({ p, time, tilt }: Frame) {
      const at = clamp01(p) * (BEATS - 1), i = Math.min(BEATS - 2, Math.floor(at)), t = at - i;
      // Đứng lại trước mỗi món chừng một phần ba quãng, rồi trượt sang món sau; lúc đứng vẫn nhích rất chậm cho khung hình sống.
      const slide = smooth(clamp01((t - 0.2) / 0.6)), creep = (t - slide) * 0.07;
      const a = STOPS[i], b = STOPS[i + 1], portrait = aspect < 0.8;
      const x = mix(a[0], b[0], slide) + creep * (b[0] - a[0]) * 0.5;
      // Giữa hai món máy lùi ra một chút, tới nơi thì áp vào.
      const pull = 1 + 0.16 * Math.sin(Math.PI * slide) + 0.03 * Math.cos(Math.PI * t) ** 2 * -1;
      let tall = mix(a[1], b[1], slide) * pull;
      if (portrait) tall = mix(upright[i][0], upright[i + 1][0], slide) * pull;
      else tall = Math.min(tall, (i === 0 ? mix(3.4, 2.2, slide) : 2.2) / aspect);
      const board = portrait ? mix(upright[i][1], upright[i + 1][1], slide) : SHELF, side = portrait ? 0 : i === 0 ? mix(0.36, 0.38, slide) : 0.38;
      const deep = 2.3 + FRONT, eye: Vec3 = [Math.min(15.8, x - (portrait ? 0 : 0.12)) - tilt.x * 0.07, -2.3, 1.42 + tilt.y * 0.03];
      const look: Vec3 = [eye[0] + (x - eye[0]) * 0.5, 0, eye[2]], opening = 2 * Math.atan(tall / 2 / deep);
      // Dời tâm ống kính cho món đồ nằm đúng chỗ trống cạnh khối chữ và mặt kệ nằm đúng vạch.
      const half = tall / 2, across = (x - eye[0] - ((look[0] - eye[0]) * deep) / 2.3) / (half * aspect), up = (BOARD - eye[2]) / half;
      const matrix = camera(eye, look, opening, aspect, [side - across, 1 - 2 * board - up]);
      gl.clearColor(0.87, 0.81, 0.75, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      room.draw({
        matrix,
        eye,
        set: (program) => {
          bind(gl, program, "uLeaves", 4, leaves);
          gl.uniform1f(program.at("uTime"), time);
          gl.uniform1f(program.at("uPlain"), portrait ? 1 : 0);
        },
      });
      return room.busy || !small;
    },
    dispose() {
      room.dispose();
    },
  };
};

export default ToolsScene;
