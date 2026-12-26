import { clamp01, mix, smooth, track } from "../ease";
import { bind, FILMIC, open, picture, texture } from "../gl";
import type { Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { camera, views, type Call } from "../views";
import { arrive, COUNT, leave, OFF, TEAM, turn } from "./beats";

// Phim trường trước giờ quay, dựng bằng Blender. Mỗi góc phòng có một ngọn đèn riêng, và mỗi tấm hình được dựng tách riêng từng ngọn, nên trang
// bật tắt được từng ngọn mà ánh sáng hắt lên tường, lên sàn vẫn đúng. Đèn bật theo thời gian như dây tóc nóng dần, không theo tay cuộn.

export type SetData = {
  /** Hình trên màn hình bàn dựng và màn hình nhỏ gắn máy quay. */
  desk: string;
  finder: string;
  /** Báo cho trang những ngọn nào đang sáng, để hàng công tắc sáng theo. */
  lit?: (lamps: readonly boolean[]) => void;
};

/** Hai màn hình trong phòng: góc trên trái, cạnh trên, cạnh trái (mét) và ngọn đèn cùng nhóm. */
const DESK = { corner: [3.26943, 2.8312, 1.18872], right: [0.47224, -0.24061, 0], down: [-0.01187, -0.0233, -0.29886] } as const;
const FINDER = { corner: [0.75113, -1.48501, 1.53919], right: [0.14498, -0.05483, 0], down: [-0.00261, -0.00689, -0.08669] } as const;
const vec = (v: readonly number[]) => `vec3(${v.map((n) => n.toFixed(5)).join(", ")})`;
const across = ({ corner, right, down }: typeof DESK | typeof FINDER) => `vec2(dot(at - ${vec(corner)}, ${vec(right)}) / dot(${vec(right)}, ${vec(right)}), dot(at - ${vec(corner)}, ${vec(down)}) / dot(${vec(down)}, ${vec(down)}))`;

const OWN = `
${FILMIC}
uniform sampler2D uDesk, uFinder;
uniform vec2 uScreens, uFrame;
uniform float uUpright, uQuiet;
vec3 finish(vec3 c[LAYERS], vec3 at, vec3 normal, int kind) {
  vec3 light = c[0];
  if (kind == 1) {
    bool desk = at.x > 2.0;
    vec2 uv = desk ? ${across(DESK)} : ${across(FINDER)};
    vec3 seen = desk ? texture(uDesk, uv).rgb : texture(uFinder, uv).rgb;
    float on = desk ? uScreens.x : uScreens.y;
    light = light * (1.0 - on) + undevelop(seen) * on;
  }
  // Phía để chữ tối thêm một chút, như chỗ đó đứng ngoài vùng đèn.
  vec2 on = gl_FragCoord.xy / uFrame;
  float dim = mix(smoothstep(0.20, 0.92, length(on * vec2(1.35, 1.0))), smoothstep(0.10, 0.55, on.y), uUpright);
  light *= mix(1.0, mix(0.22, 1.0, dim), uQuiet);
  // Chụp đèn sáng quá mà nằm sau chữ thì ghìm lại, còn là một đốm ấm.
  light /= 1.0 + light * (1.0 - dim) * 2.2 * uQuiet;
  return develop(light) + grain(gl_FragCoord.xy) * 0.012;
}`;

/** Số ngọn đang sáng của một tệp: "a" là chưa ngọn nào ở góc mở cảnh, "s3" là ba ngọn đầu. */
const letter = (name: string) => name.slice(name.lastIndexOf("-") + 1);

const SetScene: Make<SetData> = async (canvas, data) => {
  const gl = open(canvas), small = window.matchMedia("(max-width: 760px), (hover: none)").matches;
  let set = canvas.clientWidth / Math.max(1, canvas.clientHeight) < 0.8 ? "m" : "d";
  // Máy tính nhận bản nét; máy nhỏ xoay ngang thì thu lại cho nhẹ bộ nhớ.
  const wide = { d: small ? 1600 : 2240, m: 1080 } as Record<string, number>;
  const [desk, finder] = (await Promise.all([picture(data.desk), picture(data.finder)])).map((image) => texture(gl, image, { mips: true, flip: false }));
  const room = await views(gl, { folder: "/fx/set/v3", size: wide[set], set, main: small ? 5 : 6, fill: 1, start: set === "m" ? [0.35, -7.2, 1.62] : [0.5, -6.6, 1.62], own: OWN, each: "undevelop(c)" });
  const files = new Set(room.sheet.shots.map(({ file }) => file[0]));
  room.warm(small ? 9 : undefined);

  // ---- đường máy: chỗ đứng theo thang 0..1 của phần dựng, và tay cuộn đang ở đâu trên thang đó
  const rails = Object.fromEntries(Object.entries(room.sheet.path ?? {}).map(([name, stops]) => {
    const line = (from: "eye" | "look", axis: number) => track(stops.map((stop) => [stop.p, stop[from][axis]] as const));
    const eye = [0, 1, 2].map((axis) => line("eye", axis)), look = [0, 1, 2].map((axis) => line("look", axis));
    return [name, (p: number) => ({ eye: eye.map((read) => read(p)) as unknown as Vec3, look: look.map((read) => read(p)) as unknown as Vec3 })];
  }));
  const STOPS = [0.2, 0.37, 0.54, 0.7, 0.86];
  const walk = track([
    [0, 0], [OFF[0] + 0.004, 0], [TEAM[1], 0.105],
    ...STOPS.flatMap((stop, i) => [[arrive(i), stop - 0.0035], [turn(i), stop], [leave(i) - 0.006, stop + 0.011]] as const),
    [0.968, 0.997], [1, 1],
  ]);

  const lamps = Array.from({ length: COUNT }, () => 1);
  let aspect = 1.6, width = 1, height = 1, first = true, told = "";

  /** Mở cảnh: các tấm chụp cùng một chỗ, khác nhau ở số ngọn đang sáng; chuyển từ tấm này sang tấm kia là tắt thêm ngọn. */
  const opening = (): Call[] => {
    const has = [1, 2, 3, 4].filter((n) => files.has(`${set}-00-s${n}`)), levels = [0, ...has, COUNT];
    // Độ sáng của từng nhóm ngọn giữa hai mức liền nhau; nhóm sau không bao giờ sáng hơn nhóm trước.
    const group: number[] = [1];
    for (let j = 1; j < levels.length; j += 1) group.push(Math.min(group[j - 1], ...lamps.slice(levels[j - 1], levels[j])));
    const share = levels.map((_, j) => group[j] - (group[j + 1] ?? 0)), full = share[levels.length - 1];
    return [
      { name: `${set}-00-a`, gain: share[0] + full, weight: share[0] + full },
      { name: `${set}-00-b`, gain: full, weight: 0 },
      ...has.map((n, j) => ({ name: `${set}-00-s${n}`, gain: share[j + 1], weight: share[j + 1] })).reverse(),
    ];
  };
  /** Đang đi giữa hai mốc: dùng công thức của đoạn đó; đèn của góc sắp tới hoặc vừa qua là một lớp cộng thêm. */
  const between = (p: number): Call[] => {
    const parts = room.sheet.segments?.[set] ?? [], index = Math.max(0, parts.findIndex((part) => p < part.p[1])), part = p >= 1 ? parts[parts.length - 1] : parts[index];
    const calls: Call[] = part.use.map((name) => {
      if (letter(name) !== "b") return { name, gain: 1, weight: 1 };
      const lamp = STOPS.findIndex((_, i) => name.startsWith(`${set}-${String(2 * i + 2).padStart(2, "0")}`));
      return { name, gain: lamp < 0 ? 1 : lamps[lamp], weight: 0 };
    });
    const ahead = STOPS.findIndex((stop) => stop === part.p[1]), extra = `${set}-${String(2 * ahead + 2).padStart(2, "0")}-b`;
    if (ahead >= 0 && !part.use.includes(extra)) calls.splice(2, 0, { name: extra, gain: lamps[ahead], weight: 0 });
    return calls;
  };

  return {
    resize(w, h, target) {
      gl.viewport(0, 0, target.width, target.height);
      aspect = w / h;
      width = target.width;
      height = target.height;
      const now = aspect < 0.8 ? "m" : "d";
      if (now !== set) {
        set = now;
        room.use(set, rails[set](walk(0)).eye, wide[set]);
      }
    },
    draw({ p, dt, tilt }: Frame) {
      let settling = false;
      const want = lamps.map((_, i) => p < OFF[i] || p >= turn(i));
      lamps.forEach((now, i) => {
        const to = Number(want[i]), next = first ? to : mix(now, to, 1 - Math.exp(-dt * (to ? 13 : 9)));
        lamps[i] = Math.abs(next - to) < 0.004 ? to : next;
        settling ||= lamps[i] !== to;
      });
      first = false;
      const state = want.join();
      if (state !== told) {
        told = state;
        data.lit?.(want);
      }

      const at = walk(p), upright = set === "m", { eye, look } = rails[set](at);
      // Khung hẹp hơn hình đã dựng thì giữ bề cao, rộng hơn thì giữ bề ngang, để không lộ ra ngoài hình.
      const half = Math.tan((((upright ? 48 : 66) / 2) * Math.PI) / 180), shape = upright ? 9 / 16 : 1.6;
      const tall = 2 * Math.atan((aspect > shape ? half / aspect : half / shape) * 0.985);
      const stand: Vec3 = [eye[0] + tilt.x * 0.05, eye[1], eye[2] - tilt.y * 0.025];
      gl.clearColor(0.004, 0.005, 0.006, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      room.draw({
        matrix: camera(stand, look, tall, aspect),
        eye: stand,
        calls: p < TEAM[0] ? opening() : between(at),
        set: (program) => {
          bind(gl, program, "uDesk", 4, desk);
          bind(gl, program, "uFinder", 5, finder);
          gl.uniform2f(program.at("uScreens"), lamps[4], lamps[1]);
          gl.uniform2f(program.at("uFrame"), width, height);
          gl.uniform1f(program.at("uUpright"), upright ? 1 : 0);
          gl.uniform1f(program.at("uQuiet"), smooth(clamp01(1 - (p - 0.9) / 0.05)) * 0.7 + 0.3);
        },
      });
      return settling || room.busy;
    },
    dispose() {
      room.dispose();
    },
  };
};

export default SetScene;
