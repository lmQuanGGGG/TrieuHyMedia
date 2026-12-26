import { ease, mix, seg, smooth } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, plain, sheet, texture, type Program } from "../gl";
import { LEAF, leafMesh } from "../leaf";
import { branches } from "../leaves";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import type { Mat4, Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";
import { LEAVES, SLIDE, TURN } from "./beats";

// Cuốn sổ ảnh bìa vải nằm trên khăn bàn, trang giấy đen, ảnh gài góc. Cuộn tới đâu trang lật tới đó, giấy cong thật theo tay lật.
// Mặt bàn là y = 0, gáy sổ là x = 0; trang rộng W, cao H.

export type AlbumData = {
  /** Chữ thật in trên sổ: tựa ngoài bìa, chuyện kể ở trang đầu, câu kết và lời mời ở hai trang cuối. */
  words: () => readonly (HTMLElement | null)[];
  photos: readonly string[];
  captions: readonly string[];
};

const W = 0.76, H = 1.27, THIN = 0.0042, BOARD = 0.013;
const SUN: Sun = { toward: [-0.72, 1, -0.55], middle: [0, 0, 0], half: 1.45, deep: 4.4, wide: 0.07, color: [1.72, 1.52, 1.22], sky: [0.36, 0.40, 0.45], bounce: [0.20, 0.17, 0.14] };

const SHARED = `
${FILMIC}
uniform sampler2D uMist, uLeaves;
uniform float uTime;
// Bóng lá ngoài cửa sổ rơi chéo trên bàn, chỉ phủ một phần.
float leaves(vec3 at) {
  vec2 p = at.xz + at.y * vec2(0.72, 0.55), sway = vec2(sin(uTime * 0.5), cos(uTime * 0.37)) * 0.008;
  float where = smoothstep(0.42, 0.66, textureLod(uMist, p * 0.23 + 0.61, 2.0).g);
  return 1.0 - 0.62 * where * textureLod(uLeaves, p * 0.52 + sway, 2.4).r;
}
float woven(vec2 p) { return texture(uMist, p * vec2(1.2, 34.0)).r * 0.5 + texture(uMist, p * vec2(34.0, 1.2)).g * 0.5; }`;

const TABLE = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${SHARED}
${STUDIO}
void main() {
  vec3 ray = sight(vUv), at = uEye + ray * (-uEye.y / min(ray.y, -1e-4)), up = vec3(0.0, 1.0, 0.0);
  float weave = woven(at.xz), fold = texture(uMist, at.xz * 0.22 + 0.17).r;
  vec3 base = vec3(0.300, 0.345, 0.285) * (0.72 + 0.56 * weave) * (0.88 + 0.24 * fold);
  vec3 c = lit(base, normalize(up + vec3(texture(uMist, at.xz * 0.5).r - 0.5, 0.0, texture(uMist, at.xz * 0.5).g - 0.5) * 0.25), sunlight(at, up) * leaves(at));
  vec2 v = vUv - 0.5;
  color = vec4(develop(c * (1.0 - dot(v, v) * 0.7)) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const LEAF_V = `#version 300 es
precision highp float;
uniform mat4 uCamera, uModel;
uniform vec2 uSize;
uniform vec3 uBend;
uniform float uThick;
out vec3 vAt, vNormal;
out vec2 vOn;
flat out int vFace;
${LEAF}
void main() {
  vec3 n, p = leaf(aOn, aSide, aRim, uSize, uThick, uBend, n);
  vec4 at = uModel * vec4(p, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * n;
  vOn = aOn;
  vFace = int(aFace + 0.5);
  gl_Position = uCamera * at;
}`;
const LEAF_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vOn;
flat in int vFace;
out vec4 color;
uniform sampler2D uFront, uBack;
uniform vec3 uEye;
// Mỗi mặt: 0 giấy đen trơn, 1 trang có ảnh, 2 bìa vải, 3 giấy lót màu kem.
uniform ivec2 uSides;
${SHARED}
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  float sun = sunlight(vAt, n) * leaves(vAt);
  int side = vFace == 1 ? uSides.y : uSides.x;
  vec2 q = vOn * vec2(${W}, ${H});
  if (vFace == 2) side = uSides.x == 2 ? 2 : 0;
  if (side == 2) c = lit(vec3(0.205, 0.046, 0.019) * (0.70 + 0.60 * woven(q * 1.4)) * (1.0 - 0.22 * smoothstep(0.060, 0.052, abs(vOn.x * ${W} - 0.058) + 0.048)), n, sun);
  else if (side == 3) c = lit(vec3(0.72, 0.68, 0.58) * (0.96 + 0.08 * texture(uMist, q * 3.0).g), n, sun);
  else {
    float fibre = texture(uMist, q * vec2(5.0, 6.0)).r;
    vec3 ray2 = reflect(ray, n);
    c = lit(vec3(0.0235, 0.0245, 0.0240) * (0.75 + 0.5 * fibre), n, sun) + vec3(0.010, 0.011, 0.012) * smoothstep(0.2, 1.0, ray2.y);
    if (side == 1) {
      vec2 uv = vFace == 1 ? vec2(1.0 - vOn.x, 1.0 - vOn.y) : vec2(vOn.x, 1.0 - vOn.y);
      vec4 page = vFace == 1 ? texture(uBack, uv) : texture(uFront, uv);
      float light = clamp(dot(lit(vec3(1.0), n, sun), vec3(0.33)), 0.0, 2.2);
      // Trộn ở không gian tuyến tính làm chữ sáng trên nền tối bị đậm lên, nên bình phương độ đục cho nét về đúng cỡ.
      c = mix(c, undevelop(page.rgb / max(page.a, 0.001)) * mix(0.42, 1.06, smoothstep(0.25, 1.55, light)), page.a * page.a);
    }
  }
  // Khe gáy sâu nên tối.
  c *= 1.0 - 0.45 * exp(-vOn.x * ${W} * 26.0) * step(0.5, float(side != 2));
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

/** Một trang có ảnh: viền trắng mảnh, bốn miếng gài góc, chú thích viết dưới ảnh. Nền trong suốt, giấy đen do shader vẽ. */
function page(photo: HTMLImageElement, caption: string, sharp: number): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d"), k = sharp / W;
  canvas.width = Math.round(W * k);
  canvas.height = Math.round(H * k);
  if (!pen) return canvas;
  const wide = 0.60 * k, high = (wide * photo.naturalHeight) / photo.naturalWidth, x = (canvas.width - wide) / 2, y = 0.055 * k, rim = 0.007 * k;
  pen.fillStyle = "#f2efe6";
  pen.fillRect(x - rim, y - rim, wide + rim * 2, high + rim * 2);
  pen.drawImage(photo, x, y, wide, high);
  pen.fillStyle = "#c9b993";
  for (const [cx, cy, sx, sy] of [[x - rim, y - rim, 1, 1], [x + wide + rim, y - rim, -1, 1], [x - rim, y + high + rim, 1, -1], [x + wide + rim, y + high + rim, -1, -1]] as const) {
    pen.beginPath();
    pen.moveTo(cx - sx * 0.008 * k, cy - sy * 0.008 * k);
    pen.lineTo(cx + sx * 0.05 * k, cy - sy * 0.008 * k);
    pen.lineTo(cx - sx * 0.008 * k, cy + sy * 0.05 * k);
    pen.fill();
  }
  const size = 0.0305 * k, pieces = caption.includes(" ") ? caption.split(" ").map((word, i) => (i ? ` ${word}` : word)) : [...caption], lines = [""];
  pen.fillStyle = "#efeadf";
  pen.font = `520 ${size}px Archivo, sans-serif`;
  for (const piece of pieces) {
    if (lines[lines.length - 1] && pen.measureText(lines[lines.length - 1] + piece).width > wide) lines.push(piece.trimStart());
    else lines[lines.length - 1] += piece;
  }
  lines.slice(0, 3).forEach((line, i) => pen.fillText(line, x, y + high + 0.052 * k + i * size * 1.28));
  return canvas;
}

const AlbumScene: Make<AlbumData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700;
  await Promise.all([document.fonts.load("520 40px Archivo"), document.fonts.ready]).catch(() => undefined);
  const table = build(gl, FULL, TABLE), leaf = build(gl, LEAF_V, LEAF_F), leafCast = build(gl, LEAF_V, CAST), full = sheet(gl), paper = leafMesh(gl, 48, 2), lamp = studio(gl, small ? 1024 : 2048);
  const mist = texture(gl, clouds(), { repeat: true }), shade = texture(gl, branches(), { repeat: true }), blank = plain(gl, [0, 0, 0, 0]), pages = data.photos.map(() => plain(gl, [0, 0, 0, 0]));
  let dead = false;
  void Promise.all(data.photos.map((src, i) => picture(src).then((photo) => { if (!dead) texture(gl, page(photo, data.captions[i] ?? "", small ? 760 : 1180), { clear: true }, pages[i]); }).catch(() => undefined)));

  let width = 1, height = 1, tall = false;
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      tall = width / height < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt, time }: Frame) {
      const aspect = width / height, high = 0.42, all = tall ? Math.max(0.86 / aspect, 1.5) : Math.max(1.5, 1.9 / aspect), deep = all / 2 / Math.tan(high / 2), lean = mix(tall ? 0.44 : 0.6, tall ? 0.1 : 0.17, ease(p, [0.02, 0.17])) + (1 - enter) * 0.25;
      const turns = Array.from({ length: LEAVES }, (_, i) => seg(p, TURN(i))), opened = smooth(turns[0]);
      // Màn ngang: bìa đóng thì sổ nằm giữa khung, mở ra thì gáy về giữa. Màn dọc: theo từng trang.
      let x = tall ? W / 2 + 0.004 : mix(W / 2, 0, opened);
      if (tall) for (let i = 0; i < LEAVES; i += 1) x = mix(mix(x, -W / 2 - 0.004, smooth(turns[i])), W / 2 + 0.004, ease(p, SLIDE(i)));
      const look: Vec3 = [x, 0, tall ? 0.02 : 0], eye: Vec3 = [x + tilt.x * 0.1, deep * Math.cos(lean), look[2] + deep * Math.sin(lean) + tilt.y * 0.05], view = sight(eye, look, high, aspect, [0, tall ? 0 : -0.035]);

      const flat = (y: number): Mat4 => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, y, -H / 2, 1]);
      /** Góc và độ cong của tờ thứ i: mép ngoài luôn đi sau gáy một nhịp nên giấy uốn theo chiều lật. */
      const bend = (i: number): Vec3 => {
        const t = turns[i], angle = Math.PI * smooth(t);
        return i ? [angle, -Math.sin(Math.PI * t) * 2.1 * (1 - 0.35 * t), 0.02] : [angle, 0, 0];
      };
      const coverAt = () => mix(BOARD * 1.5 + LEAVES * THIN, BOARD / 2, opened);
      const stack = (i: number) => mix(BOARD + (LEAVES - i) * THIN, BOARD + i * THIN, smooth(turns[i]));
      const leavesOf = (program: Program, light: boolean) => {
        const show = (y: number, curve: Vec3, thick: number, sides: readonly [number, number], front?: WebGLTexture, back?: WebGLTexture, grow = 0) => {
          const model = flat(y);
          model[14] -= grow / 2;
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          gl.uniform2f(program.at("uSize"), W + grow / 2, H + grow);
          gl.uniform3f(program.at("uBend"), ...curve);
          gl.uniform1f(program.at("uThick"), thick);
          if (light) {
            gl.uniform2i(program.at("uSides"), ...sides);
            bind(gl, program, "uFront", 0, front ?? blank);
            bind(gl, program, "uBack", 1, back ?? blank);
          }
          paper.draw();
        };
        // Bìa sau nằm yên bên phải; bìa trước lật sang trái.
        show(BOARD / 2, [0, 0, 0], BOARD, [3, 2], undefined, undefined, 0.03);
        for (let i = LEAVES - 1; i >= 1; i -= 1) {
          const front = (i - 1) * 2, back = front + 1;
          show(stack(i), bend(i), THIN * 0.7, [front < pages.length ? 1 : 0, back < pages.length ? 1 : 3], pages[front], pages[back]);
        }
        show(coverAt(), bend(0), BOARD, [2, 3], undefined, undefined, 0.03);
      };
      gl.disable(gl.CULL_FACE);
      lamp.cast({ ...SUN, middle: [tall ? x * 0.5 : 0, 0, 0] }, (matrix) => {
        leafCast.use();
        gl.uniformMatrix4fv(leafCast.at("uCamera"), false, matrix);
        leavesOf(leafCast, false);
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        bind(gl, program, "uLeaves", 3, shade);
        gl.uniform1f(program.at("uTime"), time);
        lamp.light(program, 5);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      share(table);
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(leaf);
      leavesOf(leaf, true);

      const [cover, story, quote, next] = data.words(), px = Math.round((W / all) * height), rows = Math.round((H / all) * height), unit = W / px;
      const put = (element: HTMLElement | null | undefined, shown: number, corner: Vec3, right: Vec3) => {
        if (!element) return;
        if (shown <= 0.01) { element.style.visibility = "hidden"; return; }
        if (element.offsetWidth !== px) element.style.width = `${px}px`;
        if (element.offsetHeight !== rows) element.style.height = `${rows}px`;
        element.style.opacity = shown.toFixed(3);
        printOn(element, view.matrix, corner, right, [0, 0, unit], width, height);
      };
      // Tựa dính theo bìa, khuất khi bìa dựng đứng; chữ trong sổ hiện khi trang đã nằm yên và nhường chỗ khi tờ sau phủ lên.
      const a = Math.PI * opened, half = BOARD / 2 + 0.001, base = coverAt();
      put(cover, a < 1.35 ? 1 : 0, [-Math.sin(a) * half, base + Math.cos(a) * half, -H / 2], [Math.cos(a) * unit, Math.sin(a) * unit, 0]);
      put(story, seg(turns[0], [0.86, 1]) * (1 - seg(turns[1], [0.5, 0.62])), [-W, BOARD + 0.001, -H / 2], [unit, 0, 0]);
      put(quote, seg(turns[LEAVES - 1], [0.9, 1]), [-W, stack(LEAVES - 1) + THIN / 2, -H / 2], [unit, 0, 0]);
      put(next, seg(turns[LEAVES - 1], [0.5, 0.72]), [0, BOARD + 0.001, -H / 2], [unit, 0, 0]);
      return true;
    },
    dispose() {
      dead = true;
      for (const element of data.words()) element?.removeAttribute("style");
    },
  };
};

export default AlbumScene;
