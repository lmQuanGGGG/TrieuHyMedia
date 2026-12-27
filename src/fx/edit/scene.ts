import { clamp01, ease, mix, smooth, track } from "../ease";
import { bind, FILMIC, open } from "../gl";
import { onScreen, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { camera, views, type Shot } from "../views";
import { COME, COUNT, lesson, PUSH } from "./beats";
import { film, type FilmWords } from "./film";

// Phòng dựng phim ban đêm, dựng bằng Blender: tường gạch, bàn gỗ, màn hình lớn. Máy đi từ cuối phòng tới bàn, xê dịch quanh bàn theo mười lăm
// buổi học, rồi đi hẳn vào màn hình. Mỗi tấm hình có hai lớp sáng: đèn trong phòng, và ánh màn hình trắng. Lớp thứ hai nhân với màu của khung phim
// đang chiếu, nên phim đổi cảnh tới đâu thì mặt bàn, tường gạch đổi màu tới đó.

export type EditData = FilmWords & {
  /** Báo cho trang biết đang ở buổi thứ mấy (0 tới 15), để chạy vạch tiến độ. */
  play?: (at: number) => void;
};

/** Màn hình trên bàn: góc trái trên và cỡ, mét. */
const SCREEN = { left: -0.28, right: 0.72, top: 1.48125, bottom: 0.91875, y: 0.72 };
const CENTRE: Vec3 = [(SCREEN.left + SCREEN.right) / 2, SCREEN.y, (SCREEN.top + SCREEN.bottom) / 2];
const CORNERS: readonly Vec3[] = [[SCREEN.left, SCREEN.y, SCREEN.top], [SCREEN.right, SCREEN.y, SCREEN.top], [SCREEN.right, SCREEN.y, SCREEN.bottom], [SCREEN.left, SCREEN.y, SCREEN.bottom]];

const OWN = `
${FILMIC}
uniform sampler2D uFilm, uLast;
uniform vec2 uExposed, uFrame;
uniform float uRoom, uGlow, uDirect, uUpright;
vec3 finish(vec3 c[LAYERS], vec3 at, vec3 normal, int kind) {
  vec3 room = undevelop(c[0]) / uExposed.x, light;
  if (kind == 1) {
    vec2 uv = vec2((at.x - ${SCREEN.left.toFixed(4)}) / ${(SCREEN.right - SCREEN.left).toFixed(4)}, (at.z - ${SCREEN.bottom.toFixed(5)}) / ${(SCREEN.top - SCREEN.bottom).toFixed(5)});
    vec3 seen = mix(texture(uFilm, uv).rgb, texture(uLast, vec2(uv.x, 1.0 - uv.y)).rgb, uDirect);
    // Lớp phòng trên mặt kính đen là ánh đèn phản chiếu rất nhẹ, cộng vào thì màn hình ra chất kính.
    light = undevelop(seen) + room * 0.5 * uRoom;
  } else {
    // Màu hắt ra phòng: trung bình cả khung phim, chỗ nào gần nửa trái thì nghiêng về màu nửa trái.
    float side = clamp((at.x - ${SCREEN.left.toFixed(2)}) * 0.7 + 0.15, 0.2, 0.8);
    vec3 film1 = mix(pow(textureLod(uFilm, vec2(0.5), 12.0).rgb, vec3(2.2)), pow(textureLod(uFilm, vec2(side, 0.4), 8.0).rgb, vec3(2.2)), 0.45);
    // Chỗ không hình nào thấy thì màu là mượn tạm: bỏ lớp ánh màn hình đi, không thì mép tường loé trắng.
    light = room * uRoom + undevelop(c[1]) / uExposed.y * film1 * uGlow * (1.0 - lent);
  }
  // Phía để chữ thì đèn trong phòng yếu dần, như ánh đèn không vươn tới. Giấy trắng ở đó còn bị nén thêm, không thì chữ trắng nằm trên giấy khó đọc.
  vec2 on = gl_FragCoord.xy / uFrame;
  float dim = mix(smoothstep(0.27, 0.54, on.x), smoothstep(0.36, 0.64, on.y), uUpright) * smoothstep(-0.10, 0.20, on.y);
  vec3 calm = light * 0.13;
  calm /= 1.0 + 11.0 * dot(calm, vec3(0.2126, 0.7152, 0.0722));
  if (kind != 1) light = mix(calm, light, mix(dim, 1.0, uDirect));
  return develop(light) + grain(gl_FragCoord.xy) * 0.012;
}`;

/** Đường máy qua các mốc đã dựng hình: mỗi trục một đường cong, không vọt lố. */
function rail(shots: readonly Shot[], at: readonly number[]) {
  const line = (from: "eye" | "look", axis: number) => track(shots.map((shot, i) => [at[i], shot[from][axis]] as const));
  const eye = [0, 1, 2].map((axis) => line("eye", axis)), look = [0, 1, 2].map((axis) => line("look", axis));
  return (p: number) => ({ eye: eye.map((read) => read(p)) as unknown as Vec3, look: look.map((read) => read(p)) as unknown as Vec3 });
}

const EditScene: Make<EditData> = async (canvas, data) => {
  const gl = open(canvas), small = window.matchMedia("(max-width: 760px), (hover: none)").matches;
  // Bề ngang tệp của từng bộ hình. Máy tính nhận bản nét; máy nhỏ xoay ngang thì thu lại cho nhẹ bộ nhớ.
  const reel = await film(gl, data, small), wide = { d: small ? 1600 : 2240, m: 1080 };
  // Khung ngang và khung dọc là hai bộ hình riêng, đường máy cũng riêng: khung dọc đứng cao hơn, chúi xuống bàn để chừa nửa dưới cho chữ.
  let set: "d" | "m" = window.innerWidth < window.innerHeight * 0.8 ? "m" : "d";
  const room = await views(gl, { folder: "/fx/edit/v3", light: "nhe", size: wide[set], fillSize: 1280, set, layers: 2, main: small ? 3 : 5, fill: 4, borrow: set === "m", start: set === "m" ? [0.15, -3.6, 1.6] : [-1.9, -3.3, 1.62], own: OWN });
  const shots = (name: string) => room.sheet.shots.filter((shot) => shot.set === name);
  const rails = { d: rail(shots("d"), [0, 0.08, 0.14, 0.2, 0.32, 0.42, 0.52, 0.62, 0.72, 0.82, 0.91, 1]), m: rail(shots("m"), [0, 0.1, 0.2, 0.45, 0.65, 0.85, 1]) };
  const exposed = shots("d")[0].exposure ?? [1, 1], knob = room.sheet.nodes.findIndex(({ name }) => name === "num"), pivot = room.sheet.nodes[knob]?.matrix;
  room.warm(small ? 2 : undefined);
  let aspect = 1.6, width = 1, height = 1, last = 0;

  /** Chỗ máy đứng (thang của đường máy) lúc cuộn tới `p`: đứng yên trong một buổi, sang buổi sau thì xê dịch. */
  const place = (p: number) => {
    if (p < lesson(0)) return 0.2 * ease(p, COME);
    const i = Math.min(COUNT - 1, Math.floor(((p - lesson(0)) / (lesson(1) - lesson(0))))), t = clamp01((p - lesson(i)) / (lesson(1) - lesson(0)));
    const stop = (n: number) => 0.2 + ((set === "m" ? 0.65 : 0.62) * Math.min(COUNT - 1, n)) / (COUNT - 1);
    return mix(stop(i), stop(i + 1), smooth(clamp01((t - 0.72) / 0.28)) * 0.86 + t * 0.14);
  };
  /** Phim đang ở buổi nào. Mở cảnh là bản đã xong, máy tới bàn thì tua ngược về buổi đầu. */
  const moment = (p: number) => {
    if (p < lesson(0)) return 11.985 * (1 - ease(p, [0.02, 0.098]));
    return Math.min(COUNT - 0.001, (p - lesson(0)) / (lesson(1) - lesson(0)));
  };

  return {
    resize(w, h, target) {
      gl.viewport(0, 0, target.width, target.height);
      aspect = w / h;
      width = target.width;
      height = target.height;
      const next = aspect < 0.8 ? "m" : "d";
      if (next === set) return;
      set = next;
      room.use(set, rails[set](place(last)).eye, wide[set]);
    },
    draw({ p, time, tilt }: Frame) {
      last = p;
      // Màn dọc thì máy không vào hẳn màn hình: hình nằm ngang giữ nguyên ở nửa trên, chữ ở nửa dưới.
      const at = moment(p), upright = set === "m", ending = ease(p, PUSH), push = upright ? 0 : ending, base = rails[set](mix(place(Math.min(p, PUSH[0])), mix(0.89, 1, clamp01((aspect - 0.5) / 0.2)), upright ? ending : 0));
      // Góc mở: màn ngang rộng thì giữ bề ngang, hẹp thì giữ bề cao; màn dọc giữ trong khung hình đã dựng.
      const flat = Math.tan((60 * Math.PI) / 360), side = Math.tan((49 * Math.PI) / 360);
      let opening = 2 * Math.atan(upright ? Math.min(side / 0.5625, side / aspect) : aspect > 1.6 ? flat / aspect : flat / 1.6);
      // Cuối cùng máy đứng thẳng trước màn hình, gần tới mức hình phủ kín khung.
      const reach = Math.tan(opening / 2), close = 0.988 * Math.min((SCREEN.top - SCREEN.bottom) / 2 / reach, (SCREEN.right - SCREEN.left) / 2 / (reach * aspect));
      const sway = 1 - push, near = place(Math.min(p, PUSH[0])), work = smooth(clamp01((near - 0.06) / 0.12)) * sway;
      const stand: Vec3 = [mix(base.eye[0], CENTRE[0], push) + tilt.x * 0.045 * sway, mix(base.eye[1], CENTRE[1] - close, push), mix(base.eye[2], CENTRE[2], push) - tilt.y * 0.02 * sway];
      const look: Vec3 = [mix(base.look[0], CENTRE[0], push), mix(base.look[1], CENTRE[1], push), mix(base.look[2], CENTRE[2], push)];
      const span = (matrix: Mat4) => {
        const across = CORNERS.map((corner) => onScreen(matrix, corner)[0]);
        return [Math.min(...across), Math.max(...across)] as const;
      };
      // Màn ngang: cột chữ chiếm 37% bên trái, màn hình phải nằm trọn phần còn lại; màn dọc thì màn hình nằm trọn bề ngang.
      // To quá thì lùi máy, lệch thì dời tâm ống kính.
      const [from, to] = span(camera(stand, look, opening, aspect)), wider = mix(1, Math.max(1, (to - from) / (upright ? 0.95 : 0.575)), work), back = upright ? 1 : wider;
      // Màn dọc thì đứng yên đúng chỗ đã dựng hình, chỉ mở rộng góc nhìn: lùi ra là lộ mảng tường sau màn hình mà hình không chụp tới.
      if (upright) opening = 2 * Math.atan(Math.tan(opening / 2) * wider);
      const eye: Vec3 = [CENTRE[0] + (stand[0] - CENTRE[0]) * back, CENTRE[1] + (stand[1] - CENTRE[1]) * back, CENTRE[2] + (stand[2] - CENTRE[2]) * back];
      let matrix = camera(eye, look, opening, aspect);
      const [left, right] = span(matrix), slide = (upright ? 0.5 - (left + right) / 2 : Math.min(0.965 - right, Math.max(0, 0.392 - left))) * work;
      // Mở cảnh thì đẩy căn phòng sang phải nhường chỗ cho tên khoá học.
      const aside = upright ? 0 : 0.3 * (1 - ease(p, COME));
      // Màn dọc: mở cảnh thì nâng căn phòng lên cho chữ; vào bài thì mép trên màn hình nằm ngay dưới thanh đầu trang. Mọi điện thoại nâng như nhau (máy tính bảng thưa chữ
      // nên gần như không nâng), để một tấm ảnh chờ khớp được mọi cỡ máy.
      const above = upright ? Math.min(...CORNERS.map((corner) => onScreen(matrix, corner)[1])) : 0;
      const lift = upright ? mix(mix(0.05, 0.44, clamp01((0.7 - aspect) / 0.06)), 2 * (above - 0.1), work) : 0;
      if (slide || aside || lift) matrix = camera(eye, look, opening, aspect, [aside + 2 * slide, lift]);

      reel.draw(at, time);
      gl.clearColor(0.01, 0.01, 0.01, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      // Đèn phòng hạ dần: sáng vừa lúc học, tối lại lúc chiếu bản cuối, tắt khi máy vào màn hình.
      const lamps = mix(1.15, 0.9, ease(p, COME)) * (1 - 0.55 * ease(at, [13, 13.5])) * (1 + 0.5 * ease(at, [14.15, 14.4])) * (1 - push) * (upright ? 1 - 0.45 * ending : 1);
      // Núm xoay trên bàn quay theo phim: tua ngược lúc máy tới bàn, rồi mỗi buổi nhích một nấc.
      const turn = -at * 1.35, [px, py] = pivot ? [pivot[12], pivot[13]] : [0, 0], c = Math.cos(turn), s = Math.sin(turn);
      const spin: Mat4 = new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, px - c * px + s * py, py - s * px - c * py, 0, 1]);
      room.draw({
        matrix,
        eye,
        move: (_, index) => (index === knob ? spin : undefined),
        round: knob,
        set: (program) => {
          bind(gl, program, "uFilm", 4, reel.texture);
          bind(gl, program, "uLast", 5, reel.last);
          gl.uniform2f(program.at("uExposed"), exposed[0], exposed[1]);
          gl.uniform2f(program.at("uFrame"), width, height);
          gl.uniform1f(program.at("uRoom"), lamps);
          gl.uniform1f(program.at("uGlow"), 2.4);
          gl.uniform1f(program.at("uDirect"), smooth(clamp01((push - 0.55) / 0.4)));
          gl.uniform1f(program.at("uUpright"), upright ? 1 : 0);
        },
      });
      data.play?.(p < lesson(0) ? 0 : at);
      return true;
    },
    dispose() {
      room.dispose();
    },
  };
};

export default EditScene;