import { baked } from "../baked";
import { ease, mix, seg, track } from "../ease";
import { bind, build, FULL, open, picture, sheet, texture, type Program } from "../gl";
import { gaze, lens, onScreen, times, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { DIM, screenAt } from "./beats";

// Phòng chiếu phim dọc của CocoDrama: ốp nan óc chó, rèm nhung xanh đêm, ghế đôi hai bên lối đi. Khối và ánh sáng dựng bằng Blender (xem baked.ts).
// Máy vào từ cuối phòng, đèn tường hạ xuống, màn hình sáng lên và hắt đúng màu của phim ra rèm, ghế, trần. Đi tới hàng ghế giữa thì dừng để đọc chữ,
// phim vuốt lên từng màn hình của ứng dụng, cả căn phòng đổi màu theo.

export type RoomData = {
  /** Khung phim lúc màn vừa sáng, bản sạch không nút bấm. Mọi hình đều dọc, tỉ lệ 1:2. */
  film: string;
  /** Các màn hình ứng dụng, vuốt lên lần lượt. Tấm đầu là chính `film` nhưng có đủ nút. */
  screens: readonly string[];
};

// Màn trong phòng dựng theo tỉ lệ 9:16, còn hình ứng dụng là 1:2, nên cả khung lẫn màn co ngang lại cho vừa.
const WIDE = 0.889, PANE = { half: 0.81 * WIDE, low: 0.34, high: 3.22, at: -0.06 } as const, ROWS = 24;
const LAMPS: readonly Vec3[] = [-1.8, -3.9, -6].flatMap((y) => [[-2.535, y, 2.012], [2.535, y, 2.012]] as const);

const OWN = `
uniform sampler2D uFilm, uNext;
uniform float uTurn, uOn, uGain, uLamp;
uniform vec3 uBulb[${LAMPS.length}];
vec3 film(vec2 uv, vec2 dx, vec2 dy) {
  float y = uv.y + uTurn;
  vec3 c = y < 1.0 ? textureGrad(uFilm, vec2(uv.x, y), dx, dy).rgb : textureGrad(uNext, vec2(uv.x, y - 1.0), dx, dy).rgb;
  return c * (uTurn > 0.0 ? smoothstep(0.0, 0.003, abs(y - 1.0)) : 1.0);
}
// Nét hơn mặc định một chút vì chữ trên màn nhỏ.
vec3 emit(vec2 uv, vec2 dx, vec2 dy) { return undevelop(film(uv, dx * 0.75, dy * 0.75)) * uOn * uGain + vec3(0.0025, 0.003, 0.0035); }
/** Gỗ đánh dầu và đồng thau soi mờ màn hình với đèn tường; vệt sáng này trượt theo bước đi nên phòng mới có cảm giác thật. */
vec3 shine(vec3 at, vec3 ray, vec3 normal, vec3 base, float gloss) {
  if (gloss < 0.15) return vec3(0.0);
  vec3 way = reflect(ray, normal), c = vec3(0.0);
  float metal = step(0.55, gloss), facing = clamp(dot(-ray, normal), 0.06, 1.0);
  vec3 tint = mix(vec3(0.035 + 0.3 * pow(1.0 - facing, 5.0)), base * 2.4, metal);
  if (way.y > 0.03) {
    float far = (${PANE.at.toFixed(2)} - at.y) / way.y, blur = mix(0.62, 0.10, gloss) * far + 0.02;
    vec3 hit = at + way * far;
    vec2 off = max(abs(hit.xz - vec2(0.0, ${((PANE.low + PANE.high) / 2).toFixed(2)})) - vec2(${PANE.half.toFixed(3)}, ${((PANE.high - PANE.low) / 2).toFixed(2)}), 0.0) / blur;
    vec2 uv = clamp(vec2(hit.x / ${(PANE.half * 2).toFixed(3)} + 0.5, (${PANE.high.toFixed(2)} - hit.z) / ${(PANE.high - PANE.low).toFixed(2)}), 0.03, 0.97);
    c += toLinear(textureLod(uFilm, uv, clamp(log2(blur * 500.0), 0.0, 9.0)).rgb) * exp(-dot(off, off)) * uOn * uGain * uGain * 1.2;
  }
  for (int i = 0; i < ${LAMPS.length}; i++) {
    vec3 to = uBulb[i] - at;
    float far2 = dot(to, to);
    c += vec3(1.0, 0.68, 0.38) * pow(max(dot(way, to) / sqrt(far2), 0.0), mix(18.0, 190.0, gloss)) * mix(0.5, 5.0, gloss) / (0.6 + far2) * uLamp;
  }
  return c * tint;
}`;

/** Quầng sáng quanh đèn và quanh màn hình, như ống kính thật gặp nguồn sáng trong phòng tối. */
const HALO = `#version 300 es
precision highp float;
in vec2 vUv;
uniform vec4 uSpot[${LAMPS.length}], uPane;
uniform vec3 uBand[3];
uniform float uAspect;
out vec4 color;
void main() {
  vec2 at = vec2(vUv.x * uAspect, vUv.y);
  vec3 c = vec3(0.0);
  for (int i = 0; i < ${LAMPS.length}; i++) {
    float d = length(at - vec2(uSpot[i].x * uAspect, uSpot[i].y)) / uSpot[i].z;
    c += vec3(1.0, 0.63, 0.30) * uSpot[i].w * (0.30 * exp(-d * d * 7.0) + 0.10 / (1.0 + d * d * 9.0));
  }
  vec2 off = max(max(uPane.xy - at, at - uPane.zw), 0.0);
  float d = length(off) / (uPane.w - uPane.y), y = clamp((at.y - uPane.y) / (uPane.w - uPane.y), 0.0, 1.0) * 3.0;
  vec3 near = mix(uBand[2], uBand[1], smoothstep(0.5, 1.5, y));
  near = mix(near, uBand[0], smoothstep(1.5, 2.5, y));
  c += near * step(0.0001, d) * (0.34 * exp(-d * 26.0) + 0.16 * exp(-d * 6.0));
  color = vec4(c, 1.0);
}`;

/** Màu trung bình của từng dải ngang trên một tấm hình, từ trên xuống, tính theo độ sáng thật. */
function glowOf(image: HTMLImageElement): Float32Array {
  const paper = document.createElement("canvas"), out = new Float32Array(ROWS * 3);
  paper.width = 6;
  paper.height = ROWS;
  const pen = paper.getContext("2d", { willReadFrequently: true });
  if (!pen) return out.fill(0.12);
  pen.imageSmoothingQuality = "high";
  pen.drawImage(image, 0, 0, 6, ROWS);
  const dots = pen.getImageData(0, 0, 6, ROWS).data;
  for (let i = 0; i < 6 * ROWS; i += 1) for (let k = 0; k < 3; k += 1) out[Math.floor(i / 6) * 3 + k] += (dots[i * 4 + k] / 255) ** 2.2 / 6;
  return out;
}

type Reel = { made: WebGLTexture; glow: Float32Array };

/** Đường máy: mỗi hàng là tiến độ, chỗ đứng (x, y, z), điểm nhìn (x, y, z), góc mở dọc (độ), dời hình ngang, dời hình dọc. */
const path = (keys: readonly (readonly [p: number, ...values: number[]])[]) => {
  const lines = keys[0].slice(1).map((_, k) => track(keys.map((key) => [key[0], key[k + 1]] as const)));
  return (p: number) => lines.map((line) => line(p));
};
const WALK = path([
  [0, 0.98, -7.0, 2.02, -0.42, 0, 1.42, 57, 0, 0],
  [0.08, 0.94, -6.94, 2.0, -0.4, 0, 1.42, 57, 0, 0],
  [0.27, 0.16, -5.9, 1.66, -0.1, 0, 1.6, 54, 0.1, 0],
  [0.46, 0, -4.62, 1.4, 0, 0, 1.6, 49, 0.36, 0.02],
  [1, 0, -4.4, 1.4, 0, 0, 1.62, 49, 0.36, 0.02],
]);
// Khung dọc hẹp nên mở đầu nhìn chéo sang dãy đèn tường, rồi mới quay về phía màn.
const WALK_TALL = path([
  [0, 1.15, -7.05, 1.86, -1.75, -1.2, 1.5, 68, 0, 0.1],
  [0.08, 1.1, -7.0, 1.85, -1.65, -1.1, 1.5, 68, 0, 0.1],
  [0.27, 0.12, -6.2, 1.7, 0, 0, 1.6, 66, 0, 0.16],
  [0.46, 0, -4.8, 1.55, 0, 0, 1.7, 61, 0, 0.42],
  [1, 0, -4.62, 1.55, 0, 0, 1.7, 61, 0, 0.42],
]);

const RoomScene: Make<RoomData> = async (canvas, data) => {
  const gl = open(canvas), first = await picture(data.film);
  const [room, halo] = [await baked(gl, "/fx/room/v1", OWN, { small: Math.min(window.innerWidth, window.innerHeight) < 600 }), build(gl, FULL, HALO)], full = sheet(gl);
  const load = (image: HTMLImageElement): Reel => ({ made: texture(gl, image, { flip: false }), glow: glowOf(image) });
  const film = load(first), screens: Reel[] = data.screens.map(() => film);
  let width = 1, height = 1, dead = false;
  void (async () => {
    for (let i = 0; i < data.screens.length; i += 1) {
      const image = await picture(data.screens[i]).catch(() => undefined);
      if (dead || !image || gl.isContextLost()) return;
      screens[i] = load(image);
    }
  })();

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, count = screens.length;
      const [ex, ey, ez, lx, ly, lz, wide, sx, sy] = (tall ? WALK_TALL : WALK)(p);
      const eye: Vec3 = [ex + tilt.x * 0.09, ey, ez - tilt.y * 0.05];
      const camera = times(lens((wide * Math.PI) / 180, aspect, 0.05, 30, [sx, sy]), gaze(eye, [lx, ly, lz], [0, 0, 1]));

      // Phim: bản sạch, thêm nút bấm, rồi vuốt lên từng màn hình.
      let turn = 0, at = 0;
      for (let i = 1; i < count; i += 1) {
        const from = screenAt(i, count) - 0.05, t = ease(p, [from, from + 0.07]);
        if (t > 0) [at, turn] = t >= 1 ? [i, 0] : [i - 1, t];
      }
      const now = p < 0.43 ? film : screens[at], next = screens[Math.min(count - 1, at + 1)];
      const lamps = mix(1, 0.022, ease(p, DIM)), on = ease(p, [mix(DIM[0], DIM[1], 0.42), DIM[1]]) * (1 + 0.012 * Math.sin(time * 7) * Math.sin(time * 2.3));
      const bands = [0, 1, 2].map((band) => {
        const sum: [number, number, number] = [0, 0, 0], tier = ROWS / 3;
        for (let k = 0; k < tier; k += 1) {
          const row = Math.floor(band * tier + k + turn * ROWS), from = row < ROWS ? now.glow : next.glow;
          for (let c = 0; c < 3; c += 1) sum[c] += from[(row % ROWS) * 3 + c] / tier;
        }
        return sum;
      });
      // Màn trắng thì mắt khép bớt lại: ánh hắt ra không tăng đều theo độ sáng của hình.
      const bright = bands.flat().reduce((sum, value) => sum + value, 0) / 9, power = (on * 17) / (1 + bright * 6);
      const [top, middle, bottom] = bands.map((band) => band.map((value) => value * power) as [number, number, number]);

      gl.clearColor(0, 0, 0, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      room.draw({
        matrix: camera,
        eye,
        exposure: mix(0.74, 3.2, ease(p, DIM)),
        light: { "den-tuong": [lamps, lamps, lamps], "man-tren": top, "man-giua": middle, "man-duoi": bottom },
        move: ({ ten }) => (ten === "khung-man" || ten === "man-hinh" ? { wide: WIDE } : undefined),
        set(program: Program) {
          bind(gl, program, "uFilm", 4, now.made);
          bind(gl, program, "uNext", 5, next.made);
          gl.uniform1f(program.at("uTurn"), turn);
          gl.uniform1f(program.at("uOn"), on);
          gl.uniform1f(program.at("uGain"), 1 - 0.45 * Math.min(1, bright));
          gl.uniform1f(program.at("uLamp"), lamps);
          gl.uniform3fv(program.at("uBulb[0]"), LAMPS.flat());
        },
      });

      halo.use();
      const corner = (x: number, z: number) => onScreen(camera, [x, PANE.at, z]), [a, b] = [corner(-PANE.half, PANE.low), corner(PANE.half, PANE.high)];
      gl.uniform4f(halo.at("uPane"), Math.min(a[0], b[0]) * aspect, 1 - a[1], Math.max(a[0], b[0]) * aspect, 1 - b[1]);
      gl.uniform4fv(halo.at("uSpot[0]"), LAMPS.flatMap((lamp) => {
        const [x, y, far] = onScreen(camera, lamp);
        return far > 0.2 ? [x, 1 - y, 0.95 / far, lamps * Math.min(1, far)] : [0, 0, 1, 0];
      }));
      gl.uniform3fv(halo.at("uBand[0]"), bands.flatMap((band) => band.map((value) => value * on)));
      gl.uniform1f(halo.at("uAspect"), aspect);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE_MINUS_DST_COLOR, gl.ONE);
      full.draw();
      gl.disable(gl.BLEND);
      return seg(p, DIM) > 0;
    },
    dispose() {
      dead = true;
    },
  };
};

export default RoomScene;
