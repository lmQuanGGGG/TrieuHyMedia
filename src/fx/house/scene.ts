import { baked, type Item } from "../baked";
import { clamp01, ease, mix, seg, smooth, track } from "../ease";
import { frame } from "../frame";
import { bind, build, FILMIC, FULL, open, sheet } from "../gl";
import { gaze, lens, times, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";

// Cả nhà Hỷ Garden thu lại thành một mô hình đặt trên giấy. Khối và ánh sáng dựng bằng Blender (xem baked.ts), máy quay ở đây muốn đứng đâu cũng được.
// Sáng sớm nhìn toàn nhà, mái nhấc lên, máy sà vào quán, vào văn phòng, tầng trên hạ xuống chỗ cũ, chiều ra sân, đèn lên rồi lùi lại nhìn cả nhà về đêm.
// Giờ trong ngày chạy theo tay cuộn: nắng, bóng đổ, màu giấy và đèn trong nhà đều đổi theo.

/** Kính soi mờ màu trời, càng nhìn xiên càng rõ. Phần này đổi theo chỗ đứng nên không nướng sẵn được. */
const OWN = `
uniform vec3 uSky;
vec3 emit(vec2 uv, vec2 dx, vec2 dy) { return vec3(0.0); }
vec3 shine(vec3 at, vec3 ray, vec3 normal, vec3 base, float gloss) {
  if (uKind != 3) return vec3(0.0);
  float facing = clamp(abs(dot(ray, normal)), 0.0, 1.0);
  return uSky * (0.03 + 0.6 * pow(1.0 - facing, 5.0));
}`;

/** Lượt cuối: quầng quanh bóng đèn khi trời tối, mép trên và mép dưới mờ nhẹ như chụp mô hình, dìm chỗ đặt chữ. */
const LAST = `#version 300 es
precision highp float;
uniform sampler2D uFrame;
uniform vec2 uSize;
uniform float uGlow, uDusk, uModel;
uniform vec3 uWhite, uVeil, uNext;
uniform vec4 uShade;
uniform float uLeave;
in vec2 vUv;
out vec4 color;
${FILMIC}
vec3 around(float lod) {
  vec2 step = exp2(lod) / uSize * 0.75;
  return 0.25 * (textureLod(uFrame, vUv + step * vec2(1.0, 0.4), lod).rgb + textureLod(uFrame, vUv + step * vec2(-0.4, 1.0), lod).rgb + textureLod(uFrame, vUv - step * vec2(1.0, 0.4), lod).rgb + textureLod(uFrame, vUv - step * vec2(-0.4, 1.0), lod).rgb);
}
void main() {
  float off = uModel * smoothstep(0.26, 0.62, abs(vUv.y - 0.46));
  vec3 c = off > 0.05 ? around(off * 2.4) : texelFetch(uFrame, ivec2(gl_FragCoord.xy), 0).rgb;
  if (uGlow > 0.0) {
    vec3 near = max(around(3.4) - 0.16, 0.0), wide = max(around(5.2) - 0.09, 0.0);
    c += (near * 0.5 + wide * 0.75) * uGlow;
    // Đèn vàng chụp qua đường cong phim thì gắt; bớt màu một nấc cho ra ánh đèn ngoài hiên.
    c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 1.0 - 0.14 * uDusk);
  }
  c = pow(min(c * uWhite, 1.0), vec3(1.0 / 2.2));
  // Phủ nhẹ chỗ đặt chữ: ban ngày tan vào giấy, ở sân buổi tối thì dìm xuống. Hai số giữa là mép trên và mép phải của vùng phủ.
  float veil = uShade.x * smoothstep(uShade.y, uShade.y * 0.42, vUv.y) * mix(1.0, smoothstep(uShade.z, 0.0, vUv.x), uShade.w);
  c = mix(c, uVeil, veil);
  // Cuộn hết khu thì mép dưới tan dần vào nền khu kế tiếp.
  c = mix(c, uNext, uLeave * smoothstep(0.5, 0.0, vUv.y));
  color = vec4(c + grain(gl_FragCoord.xy) * 0.012, 1.0);
}`;

/** Đường máy: mỗi hàng là tiến độ, chỗ đứng (x, y, z), điểm nhìn (x, y, z), góc mở dọc (độ), dời hình ngang, dời hình dọc. */
type Key = readonly [p: number, ex: number, ey: number, ez: number, lx: number, ly: number, lz: number, tall: number, sx: number, sy: number];
const path = (keys: readonly Key[]) => {
  const lines = keys[0].slice(1).map((_, k) => track(keys.map((key) => [key[0], key[k + 1]] as const)));
  return (p: number) => lines.map((line) => line(p));
};
const WIDE = path([
  [0, -15.8, -21.8, 15, 0.1, -0.6, 1.2, 43, 0.38, -0.02],
  [0.09, -15, -21, 14.4, 0, -0.5, 1.2, 43, 0.38, -0.02],
  [0.205, -12.6, 1.1, 8.9, -3, 1.6, 0.75, 40, 0.3, 0],
  [0.315, -11.7, 1.3, 8.4, -2.7, 1.65, 0.75, 40, 0.3, 0],
  [0.395, -4.3, 3.1, 10.6, 5.9, 3.5, 0.6, 39, 0.3, 0],
  [0.49, -3.7, 3.2, 10.2, 6, 3.6, 0.6, 39, 0.3, 0],
  [0.575, -3.4, 3.5, 12.6, 5.8, 3.7, 3.6, 39, 0.3, 0],
  [0.67, -2.8, 3.6, 12.1, 5.9, 3.75, 3.6, 39, 0.3, 0],
  [0.745, -10.5, -15, 12.6, 0.2, -1.6, 1.2, 40, 0.14, 0],
  [0.8, -4.2, -15.4, 4.6, -0.8, -5, 1.4, 44, 0, 0],
  [0.85, -0.7, -11, 1.75, -0.55, -4, 1.66, 50, 0, 0],
  [0.905, -0.5, -10.45, 1.7, -0.5, -3.5, 1.7, 50, 0, 0],
  [0.925, -1.9, -14.2, 2.7, -0.5, -3.4, 1.7, 48, 0.08, 0],
  [0.975, -14.7, -20.8, 14.2, 0, -0.5, 1.2, 42, 0.36, 0],
  [1, -15.2, -21.3, 14.6, 0, -0.5, 1.2, 42, 0.36, 0],
]);
const TALL = path([
  [0, -20.5, -28, 21, 0.4, -0.6, 1.2, 58, 0, 0.38],
  [0.09, -19.6, -27, 20.2, 0.3, -0.5, 1.2, 58, 0, 0.38],
  [0.205, -13.6, 1.5, 11.4, -3.2, 1.6, 0.6, 58, 0, 0.16],
  [0.315, -12.8, 1.55, 10.8, -3, 1.65, 0.6, 58, 0, 0.16],
  [0.395, -6.4, 3.3, 13.4, 5.6, 3.5, 0.6, 57, 0, 0.26],
  [0.49, -5.8, 3.35, 13, 5.7, 3.6, 0.6, 57, 0, 0.26],
  [0.575, -5.2, 3.6, 15.4, 5.6, 3.7, 3.6, 57, 0, 0.26],
  [0.67, -4.6, 3.65, 14.9, 5.7, 3.75, 3.6, 57, 0, 0.26],
  [0.745, -13.5, -20, 16, 0.2, -1.6, 1.2, 56, 0, 0.2],
  [0.8, -4.6, -16.2, 5, -0.4, -5, 1.4, 58, 0, 0.16],
  [0.85, -0.2, -11.2, 1.75, -0.05, -4, 1.75, 62, 0, 0.16],
  [0.905, -0.1, -10.7, 1.7, 0, -3.5, 1.8, 62, 0, 0.16],
  [0.925, -1.6, -14.4, 2.7, -0.2, -3.4, 1.7, 60, 0, 0.2],
  [0.975, -19.4, -26.6, 20, 0.3, -0.5, 1.2, 56, 0, 0.34],
  [1, -19.8, -27.2, 20.4, 0.3, -0.5, 1.2, 56, 0, 0.34],
]);
/** Giờ trong ngày theo tiến độ. */
const HOUR = track([[0, 7], [0.09, 7.4], [0.2, 9], [0.32, 10], [0.4, 11.6], [0.49, 13], [0.57, 15], [0.67, 15.9], [0.75, 17.1], [0.8, 17.8], [0.85, 18.7], [1, 20.5]]);
const EXPOSURE = track([[0, 1.62], [0.7, 1.62], [0.78, 1.42], [0.85, 0.98], [0.9, 0.98], [0.97, 1.12], [1, 1.12]]);

/** Màu giấy của trang (--paper), màu dìm sau chữ lúc tối, và nền của khu kế tiếp (.room). */
const PAPER: Vec3 = [0.957, 0.957, 0.937], DIM: Vec3 = [0.03, 0.045, 0.06], NEXT: Vec3 = [0.043, 0.027, 0.02];

/** Nhấc lên hay đậy xuống: đi cao dần rồi khuất hẳn khỏi khung hình. */
const LIFT = 26;
const lifted = (item: Item, p: number): { shift?: Vec3; hide?: boolean } | undefined => {
  if (!item.nhomRoi) return undefined;
  const rise = (from: number, to: number) => seg(p, [from, to]) ** 2.2, land = (from: number, to: number) => (1 - seg(p, [from, to])) ** 2.6;
  if (item.nhomRoi === "mai-cafe") {
    // Đậy lại bằng cách trượt từ phía sau máy tới, vì máy đang ở ngay trên quán.
    if (p > 0.4) {
      const away = land(0.497, 0.57);
      return { shift: [-24 * away, 0, 0.02 * Math.min(1, away * 40)], hide: away === 1 };
    }
    const up = rise(0.085, 0.165);
    return { shift: [0, 0, LIFT * up], hide: up === 1 };
  }
  const roof = item.nhomRoi === "mai-tren", up = p < 0.4 ? rise(roof ? 0.095 : 0.11, roof ? 0.17 : 0.185) : roof ? land(0.672, 0.742) : land(0.492, 0.572);
  return { shift: [0, 0, LIFT * up], hide: up === 1 };
};

const HouseScene: Make<undefined> = async (canvas) => {
  const gl = open(canvas, { antialias: false }), house = await baked(gl, "/fx/house/v2", OWN, { small: Math.min(window.innerWidth, window.innerHeight) < 600, soft: true });
  const room = frame(gl), last = build(gl, FULL, LAST), full = sheet(gl), { nhom: groups, gio: hours = [], nenMau: paper = [0.9, 0.88, 0.82] } = house.sheet;
  let width = 1, height = 1;

  /** Độ sáng từng nhóm đèn lúc `hour` giờ. */
  const lightAt = (hour: number) => {
    let i = 0;
    while (i < hours.length - 2 && hour > hours[i + 1].h) i += 1;
    const [a, b] = [hours[i], hours[i + 1]], t = clamp01((hour - a.h) / (b.h - a.h));
    return Object.fromEntries(groups.map(({ ten }) => {
      const power = mix(a.he[ten] ?? 0, b.he[ten] ?? 0, t);
      // Trời đêm trong bản dựng xanh gắt, hạ xuống cho gần màu tối của trang; đèn sân bớt đỏ cho gỗ khỏi ngả cam.
      return [ten, (ten === "dem" ? [power * 0.8, power * 0.78, power * 0.6] : ten === "den-vuon" ? [power * 0.94, power * 1.05, power * 0.98] : [power, power, power]) as Vec3];
    }));
  };
  /** Đường cong phim, giống `develop` trong shader, để nền trống liền màu với mặt đất. */
  const film = (value: number) => clamp01((value * (2.51 * value + 0.03)) / (value * (2.43 * value + 0.59) + 0.14));

  return {
    resize(w, h) {
      width = w;
      height = h;
    },
    draw({ p, enter, leave, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, hour = HOUR(p), light = lightAt(hour), exposure = EXPOSURE(p);
      const [ex, ey, ez, lx, ly, lz, open, sx, sy] = (tall ? TALL : WIDE)(p);
      // Khung ngang hẹp thì mở góc rộng thêm để vẫn thấy trọn nhà; khung đứng mà bè (máy tính bảng) thì lại gần hơn.
      const angle = (2 * Math.atan(Math.tan((open * Math.PI) / 360) * (tall ? Math.min(1, Math.max(0.82, 0.5 / aspect)) : Math.max(1, 1.5 / aspect))) * 180) / Math.PI;
      const down = seg(p, [0.79, 0.86]) * (1 - seg(p, [0.9, 0.95])), loose = mix(0.55, 0.06, down);
      // Khu còn đang cuộn vào thì máy ở xa hơn một chút rồi mới tới chỗ.
      const far = (1 - smooth(enter)) * 0.16;
      const eye: Vec3 = [ex + (ex - lx) * far + tilt.x * loose, ey + (ey - ly) * far, ez + (ez - lz) * far - tilt.y * loose * 0.6];
      const camera = times(lens((angle * Math.PI) / 180, aspect, 0.1, 110, [sx, sy]), gaze(eye, [lx, ly, lz], [0, 0, 1]));
      const back = [0, 1, 2].map((k) => film(exposure * paper[k] * groups.reduce((sum, { ten, nen = [0, 0, 0] }) => sum + light[ten][k] * nen[k], 0)));
      const night = ease(hour, [17, 18.8]), day = 1 - ease(hour, [15.6, 17]);
      // Bản đứng: chữ nằm dưới, chỗ đó thường có nhà nên phủ giấy. Bản ngang: bên trái vốn đã trống, chỉ ở sân mới cần dìm.
      const paperVeil = tall ? ease(p, [0.15, 0.2]) * (1 - ease(p, [0.69, 0.75])) : 0;

      room.begin(canvas.width, canvas.height);
      gl.clearColor(back[0], back[1], back[2], 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      house.draw({
        matrix: camera,
        eye,
        light,
        exposure,
        move: (item) => lifted(item, p),
        set: (program) => gl.uniform3f(program.at("uSky"), mix(0.9, 0.03, night), mix(0.95, 0.05, night), mix(1, 0.09, night)),
      });
      const made = room.end();

      gl.viewport(0, 0, canvas.width, canvas.height);
      last.use();
      bind(gl, last, "uFrame", 0, made);
      gl.uniform2f(last.at("uSize"), canvas.width, canvas.height);
      gl.uniform1f(last.at("uGlow"), night * 0.34);
      gl.uniform1f(last.at("uDusk"), night);
      gl.uniform1f(last.at("uModel"), 1 - smooth(down));
      gl.uniform3f(last.at("uWhite"), ...(back.map((value, k) => mix(1, PAPER[k] ** 2.2 / Math.max(0.2, value), day)) as unknown as Vec3));
      gl.uniform3f(last.at("uVeil"), ...(paperVeil > 0 ? PAPER : DIM));
      gl.uniform3f(last.at("uNext"), ...NEXT);
      gl.uniform4f(last.at("uShade"), Math.max(paperVeil * 0.96, down * 0.86), tall ? 0.45 : 0.52, 0.72, tall ? 0 : 1);
      gl.uniform1f(last.at("uLeave"), smooth(clamp01(leave * 2.4)));
      full.draw();
    },
    dispose() {},
  };
};

export default HouseScene;
