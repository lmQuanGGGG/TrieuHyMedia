import { clamp01, mix, smooth, track } from "../ease";
import { FILMIC, open } from "../gl";
import type { Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { camera, views, type Call } from "../views";
import { HEAD, STOPS } from "./beats";

// Đi một vòng Hỷ Garden, dựng bằng Blender theo đúng bốn tấm ảnh chụp thật: từ sân vườn, qua mặt kính vào góc cà phê, dọc bàn dài,
// qua cửa gỗ sang văn phòng, rồi nâng thẳng lên xuyên sàn tới tầng trên. Một cú máy, không cắt.

export type GardenData = Record<string, never>;

/** Chỗ dựng từng tấm hình, theo thang 0..1 của đường máy. */
const KEYS = [0, 0.09, 0.17, 0.23, 0.28, 0.33, 0.39, 0.46, 0.52, 0.57, 0.62, 0.67, 0.74, 0.79, 0.86, 1] as const;
/** Góc mở ngang và tỉ lệ của hai bộ hình. */
const LENS = { d: { half: Math.tan((38 * Math.PI) / 180), shape: 1.6, wide: 2240 }, m: { half: Math.tan((25 * Math.PI) / 180), shape: 9 / 16, wide: 1080 } } as const;
type Rig = keyof typeof LENS;

const OWN = `
${FILMIC}
uniform vec2 uFrame;
uniform float uLow, uQuiet, uFloor;
vec3 finish(vec3 c[LAYERS], vec3 at, vec3 normal, int kind) {
  vec3 light = c[0];
  // Chỗ để chữ tối thêm một chút, như góc đó nằm ngoài vùng đèn.
  vec2 on = gl_FragCoord.xy / uFrame;
  float far = mix(smoothstep(0.26, 1.04, length(on * vec2(1.1, 0.92))), smoothstep(0.04, 0.56, on.y), uLow);
  light *= mix(1.0, mix(0.1, 1.0, far), uQuiet);
  // Mép trên cũng dịu xuống để hàng chữ đầu trang đọc được trên dàn đèn.
  light *= mix(1.0, 0.16, smoothstep(0.78, 0.98, on.y) * uQuiet);
  // Lúc xuyên qua sàn thì chỉ còn bóng tối trong lòng sàn.
  light *= 1.0 - uFloor;
  return develop(light) + grain(gl_FragCoord.xy) * 0.012;
}`;

const Garden: Make<GardenData> = async (canvas) => {
  const gl = open(canvas), small = window.matchMedia("(max-width: 760px), (hover: none)").matches;
  let rig: Rig = window.innerWidth / Math.max(1, window.innerHeight) < 0.8 ? "m" : "d";
  const room = await views(gl, { folder: "/fx/garden/v3", light: "nhe", size: LENS[rig].wide, fillSize: 1280, set: rig, main: small ? 4 : 5, fill: small ? 4 : 5, borrow: rig === "m" && window.innerWidth / window.innerHeight > 0.62, start: rig === "m" ? [-0.32, -13.4, 1.75] : [-0.3, -12.2, 1.75], own: OWN, each: "undevelop(c)" });
  room.warm(small ? 5 : undefined);

  const rails = Object.fromEntries(Object.entries(room.sheet.path ?? {}).map(([name, stops]) => {
    const line = (from: "eye" | "look", axis: number) => track(stops.map((stop) => [stop.p, stop[from][axis]] as const));
    const eye = [0, 1, 2].map((axis) => line("eye", axis)), look = [0, 1, 2].map((axis) => line("look", axis));
    return [name, (p: number) => ({ eye: eye.map((read) => read(p)) as unknown as Vec3, look: look.map((read) => read(p)) as unknown as Vec3 })];
  }));
  const [yard, coffee, office, upstairs] = STOPS;
  /** Tay cuộn tới đâu thì máy ở đâu: tới mỗi chỗ dừng thì chậm hẳn lại, chỉ còn nhích nhẹ. */
  const walk = track([
    [0, 0], [HEAD * 0.7, 0.014],
    [yard[0], 0.162], [yard[1] - 0.01, 0.178],
    [0.335, 0.285],
    [coffee[0], 0.383], [coffee[1] - 0.01, 0.4],
    [0.6, 0.565],
    [office[0], 0.662], [office[1] - 0.01, 0.676],
    [upstairs[0], 0.853], [1, 1],
  ]);
  /** Những tấm quanh chỗ máy đang đứng, tấm sắp tới được ưu tiên hơn tấm đã qua. */
  const around = (at: number): Call[] => {
    let i = 0;
    while (i < KEYS.length - 2 && at >= KEYS[i + 1]) i += 1;
    const order = at - KEYS[i] < KEYS[i + 1] - at ? [i, i + 1, i - 1, i + 2, i + 3] : [i + 1, i, i + 2, i - 1, i + 3];
    return order.filter((n) => n >= 0 && n < KEYS.length).map((n) => ({ name: `${rig}-${String(n).padStart(2, "0")}`, gain: 1, weight: 1 }));
  };

  let aspect = 1.6, width = 1, height = 1;
  return {
    resize(w, h, target) {
      gl.viewport(0, 0, target.width, target.height);
      aspect = w / h;
      width = target.width;
      height = target.height;
      const now: Rig = aspect < 0.8 ? "m" : "d";
      if (now !== rig) {
        rig = now;
        room.use(rig, rails[rig](0).eye, LENS[rig].wide);
      }
    },
    draw({ p, tilt }: Frame) {
      const at = walk(p), { eye, look } = rails[rig](at), { half, shape } = LENS[rig], upright = rig === "m";
      // Khung hẹp hơn hình đã dựng thì giữ bề cao, rộng hơn thì giữ bề ngang, để không lộ ra ngoài hình.
      const tall = 2 * Math.atan((aspect > shape ? half / aspect : half / shape) * 0.985);
      const stand: Vec3 = [eye[0] + tilt.x * 0.05, eye[1], eye[2] - tilt.y * 0.03];
      const opening = smooth(clamp01(1 - (p - HEAD * 0.6) / 0.05));
      const reading = Math.max(opening, ...STOPS.map(([from, to]) => smooth(clamp01((p - from + 0.02) / 0.03)) * smooth(clamp01((to + 0.015 - p) / 0.03))));
      gl.clearColor(0.004, 0.005, 0.006, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      room.draw({
        matrix: camera(stand, look, tall, aspect),
        eye: stand,
        calls: around(at),
        set: (program) => {
          gl.uniform2f(program.at("uFrame"), width, height);
          gl.uniform1f(program.at("uLow"), upright ? 1 : opening);
          gl.uniform1f(program.at("uQuiet"), mix(0.12, 0.8, reading) + opening * 0.14);
          gl.uniform1f(program.at("uFloor"), smooth(clamp01((stand[2] - 3) / 0.13)) * (1 - smooth(clamp01((stand[2] - 3.31) / 0.12))));
        },
      });
      return room.busy;
    },
    dispose() {
      room.dispose();
    },
  };
};

export default Garden;
