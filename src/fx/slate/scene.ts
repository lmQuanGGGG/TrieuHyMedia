import { ease, mix, seg, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet, texture } from "../gl";
import { printOn } from "../print";
import { slab, type Slab } from "../slab";
import { gaze, lens, place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CLAP } from "./beats";

// Tấm bảng "cờ-lắp" giơ trước ống kính: gỗ sứt sơn, bản lề đồng, mặt bảng phấn đều lấy từ hình dựng Blender, ốp lên khối thật nên nghiêng được.
// Thông tin khoá học là chữ HTML thật in lên mặt bảng.
// Thanh gỗ gập xuống: khuôn hình giật nhẹ, chớp sáng, màu phẳng của máy quay chuyển thành màu đã lên, rồi nét kéo từ bảng sang người đang giảng.

export type SlateData = {
  photo: string;
  /** Thư mục các tấm cắt từ hình dựng: bảng (ngang và dọc), thanh trên, chốt bản lề. */
  folder: string;
  /** Điểm phải giữ trong khung khi cắt ảnh (0..1, gốc trên trái), riêng cho khung ngang và khung dọc. */
  hold: { wide: readonly [number, number]; tall: readonly [number, number] };
  /** Khối chữ in trên bảng. */
  face: () => HTMLElement | null;
};

// Kích thước tính bằng điểm ảnh của hình dựng: bảng rộng 1179,7 điểm. Mỗi mặt kèm chỗ của nó trong tấm cắt (trái, trên, rộng, cao).
const BOARD = 1179.73, STICK = 96.5, HINGE = [58.06 - 10.144, 97.12 + 0.2] as const, DISC = 32.2;
const THICK = { board: 19, stick: 37, pin: 12 } as const;
const CUT = {
  wide: { sheet: [1200, 763], face: [10.144, 97.12, BOARD, 663.6] },
  tall: { sheet: [1200, 1139], face: [10.144, 97.12, BOARD, 1039.6] },
  low: [6, 0.6, 1187.5, STICK], arm: [6, 2.5, 1187.5, STICK], pin: [36 - DISC, 36 - DISC, 2 * DISC, 2 * DISC],
} as const;

const VIEW = `
uniform sampler2D uPhoto;
uniform vec2 uSize, uCover, uHold;
uniform float uSoft, uGrade, uTime, uFlash, uZoom;
vec3 shot(vec2 at, float lod) {
  vec2 uv = uHold * (1.0 - uCover / uZoom) + at * uCover / uZoom;
  vec3 y = textureLod(uPhoto, uv, lod).rgb;
  // Trước tiếng gõ là màu phẳng nhạt như phim vừa quay, chưa lên màu.
  vec3 flat_ = mix(vec3(dot(y, vec3(0.3, 0.59, 0.11))), y, 0.42) * 0.56 + 0.20;
  return undevelop(mix(flat_ * vec3(0.97, 1.0, 0.99), y, uGrade));
}
float hash(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}`;

const BACK = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${FILMIC}
${VIEW}
void main() {
  vec3 c;
  if (uSoft < 0.0006) c = shot(vUv, 0.0);
  else {
    vec3 sum = vec3(0.0);
    float all = 0.0, turn = hash(gl_FragCoord.xy) * 6.2831853, lod = log2(max(1.0, uSoft * uSize.y / 9.0));
    for (int i = 0; i < 30; i++) {
      float a = float(i) * 2.399963 + turn, r = sqrt((float(i) + 0.5) / 30.0);
      vec3 s = shot(vUv + vec2(cos(a) * uSize.y / uSize.x, sin(a)) * r * uSoft, lod);
      float w = 0.35 + dot(s, vec3(0.6)) * 1.3; // đốm sáng nở to như qua khẩu mở
      sum += s * w;
      all += w;
    }
    c = sum / all;
  }
  vec2 v = vUv - 0.5;
  c *= 1.0 - 0.7 * dot(v, v);
  c = c * (1.0 + uFlash * 0.9) + uFlash * 0.35;
  color = vec4(develop(c) + grain(gl_FragCoord.xy + fract(uTime) * 71.0) * 0.016, 1.0);
}`;

const BODY_V = `#version 300 es
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uPlace;
out vec3 vAt, vNormal;
out vec2 vUv;
out float vFace;
flat out float vKind;
void main() {
  vec4 at = uPlace * vec4(aAt, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uPlace) * aNormal;
  vUv = aUv;
  vKind = aKind;
  vFace = aNormal.z;
  gl_Position = uCamera * at;
}`;
const BODY_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vUv;
in float vFace;
flat in float vKind;
uniform vec3 uEye;
uniform float uGap;
uniform sampler2D uBoard, uArm, uPin;
uniform vec4 uCut; // chỗ của mặt này trong tấm cắt: trái, dưới, rộng, cao
out vec4 color;
${FILMIC}
${VIEW}
// Ánh cửa sổ trong lớp phản chiếu trên mặt bóng: hai ô kính sáng bên trái, trần tối.
vec3 around(vec3 r) {
  float a = atan(r.x, r.z), e = r.y;
  float pane = smoothstep(0.05, 0.12, abs(fract(a * 1.9 + 0.1) - 0.5)) * smoothstep(-1.75, -1.55, a) * smoothstep(-0.35, -0.55, a) * smoothstep(-0.35, -0.2, e) * smoothstep(0.75, 0.6, e);
  float lamp = smoothstep(0.93, 0.97, dot(r, normalize(vec3(0.25, 0.75, 0.62))));
  return vec3(0.10, 0.11, 0.105) + vec3(0.92, 1.0, 1.0) * pane * 1.7 + vec3(1.0, 0.9, 0.74) * lamp * 1.8 + max(e, 0.0) * 0.12;
}
void main() {
  vec3 n = normalize(vNormal), view = normalize(uEye - vAt), key = normalize(vec3(-0.62, 0.55, 0.56));
  vec2 at = gl_FragCoord.xy / uSize;
  float lit = max(dot(n, key), 0.0), fresnel = 0.04 + 0.96 * pow(1.0 - max(dot(n, view), 0.0), 5.0);
  vec3 mirror = around(reflect(-view, n)), c;
  vec2 uv = uCut.xy + vUv * uCut.zw;
  vec4 skin = vKind < 1.5 ? texture(uBoard, uv) : vKind < 2.5 ? texture(uArm, uv) : texture(uPin, uv);
  float front = smoothstep(0.75, 0.95, vFace) * smoothstep(0.35, 0.8, skin.a);
  // Cạnh tấm bảng sơn đen, cạnh hai thanh để mộc.
  float fibre = noise(vUv * vec2(260.0, 7.0) + vKind * 9.0);
  vec3 side = vKind < 0.5 ? vec3(0.020, 0.020, 0.019) : vKind < 2.5 ? mix(vec3(0.20, 0.115, 0.06), vec3(0.42, 0.28, 0.155), fibre) : vec3(0.42, 0.29, 0.12);
  vec3 paint = undevelop(clamp(skin.rgb / max(skin.a, 0.2), 0.0, 0.98));
  float brass = smoothstep(0.10, 0.20, skin.r - skin.b) * front;
  c = mix(side * (0.25 + 1.3 * lit), paint * (0.30 + 1.25 * lit), front);
  c += mirror * (fresnel * 0.55 + 0.006 + brass * 0.16 * vec3(1.0, 0.74, 0.40));
  // Khe giữa hai thanh tối dần khi chúng sắp chạm nhau; thanh dưới đổ bóng xuống mép trên bảng.
  if (vKind > 0.5 && vKind < 2.5) c *= mix(1.0, 0.55 + 0.45 * smoothstep(0.0, 0.10, uGap), vKind > 1.5 ? smoothstep(0.35, -0.9, n.y) : smoothstep(-0.35, 0.9, n.y));
  c = c * (1.0 + uFlash * 0.7);
  color = vec4(develop(c) + grain(gl_FragCoord.xy + fract(uTime) * 71.0) * 0.012, 1.0);
}`;

const SlateScene: Make<SlateData> = async (canvas, data) => {
  const gl = open(canvas), back = build(gl, FULL, BACK), body = build(gl, BODY_V, BODY_F), full = sheet(gl);
  const upright = window.innerWidth / window.innerHeight < 0.8;
  const [image, sheetWide, sheetTall, arm, pin] = await Promise.all([data.photo, `${data.folder}/bang.webp`, `${data.folder}/bang-doc.webp`, `${data.folder}/thanh.webp`, `${data.folder}/chot.webp`].map((src, i) => (i === (upright ? 1 : 2) ? undefined : picture(src))));
  if (!image || !arm || !pin) throw new Error("Thiếu hình cờ-lắp");
  const photo = texture(gl, image), own = image.naturalWidth / image.naturalHeight, face = data.face(), skins = { arm: texture(gl, arm, { clear: true }), pin: texture(gl, pin, { clear: true }) };
  // Xoay máy giữa chừng thì tấm bảng của chiều kia mới được tải.
  const boards: { wide?: WebGLTexture; tall?: WebGLTexture } = { wide: sheetWide && texture(gl, sheetWide, { clear: true }), tall: sheetTall && texture(gl, sheetTall, { clear: true }) };
  const sharp = gl.getExtension("EXT_texture_filter_anisotropic");
  if (sharp) for (const made of [boards.wide, boards.tall, skins.arm]) if (made) {
    gl.bindTexture(gl.TEXTURE_2D, made);
    gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  }
  let width = 1, height = 1, shape = mesh(gl, new Float32Array(9), new Uint16Array(3), [3, 3, 2, 1]), parts: number[] = [], kind: "wide" | "tall" = "wide", k = 1.6 / BOARD, view = 1.95, hit = -9, before = 0;

  const assemble = () => {
    const made: Slab = { data: [], index: [] }, [, , bw, bh] = CUT[kind].face, [, , sw, sh] = CUT.low;
    parts = [0];
    const add = (wide: number, high: number, thick: number, round: number, edge: number, corner = 4) => {
      slab(made, wide * k, high * k, thick * k, round * k, edge * k, parts.length - 1, corner);
      parts.push(made.index.length);
    };
    add(bw, bh, THICK.board, 3, 2.5);
    add(sw, sh, THICK.stick, 2.5, 2.5);
    add(sw, sh, THICK.stick, 2.5, 2.5);
    add(2 * DISC, 2 * DISC, THICK.pin, DISC, 2, 12);
    shape = mesh(gl, new Float32Array(made.data), new Uint16Array(made.index), [3, 3, 2, 1]);
  };

  const rise = track([[0, -1.9], [0.15, 0], [CLAP + 0.02, 0], [CLAP + 0.13, -2.3]]), lean = track([[0, 0.55], [0.17, -0.035], [0.4, 0.03], [CLAP + 0.02, 0.0], [CLAP + 0.13, 0.5]]);
  const turn = track([[0, -0.9], [0.18, -0.2], [CLAP, 0.12], [CLAP + 0.13, 0.5]]), jaw = track([[0, 0.26], [0.2, 0.26], [0.4, 0.46], [0.425, 0.46]]);

  return {
    resize(w, h) {
      width = w;
      height = h;
      const aspect = w / h, tall = aspect < 0.8;
      kind = tall ? "tall" : "wide";
      k = (tall ? 1 : 1.6) / BOARD;
      view = tall ? 1.09 / aspect : Math.max(1.95, 1.78 / aspect);
      assemble();
      if (!boards[kind]) void picture(`${data.folder}/${tall ? "bang-doc" : "bang"}.webp`).then((made) => {
        boards[tall ? "tall" : "wide"] = texture(gl, made, { clear: true });
      }).catch(() => undefined);
      if (face) {
        // Chữ trên bảng tính theo bề rộng bảng, nên chỉ cần đặt cỡ chữ gốc một lần.
        const px = ((BOARD * k) / view) * h;
        face.style.width = `${px.toFixed(1)}px`;
        face.style.height = `${((px * CUT[kind].face[3]) / BOARD).toFixed(1)}px`;
        face.style.fontSize = `${(px / (tall ? 26 : 46)).toFixed(3)}px`;
      }
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8;
      if (before < CLAP && p >= CLAP && p < CLAP + 0.2) hit = time;
      before = p;
      const since = time - hit, shake = since < 0.7 ? Math.exp(-since * 9) : 0, flash = since < 0.3 ? Math.exp(-since * 16) : 0;
      const angle = p >= CLAP ? 0 : p > 0.425 ? 0.46 * (1 - seg(p, [0.425, CLAP]) ** 2) : jaw(p);
      const eye: Vec3 = [tilt.x * 0.14, tilt.y * -0.08, 4.2], tallness = 2 * Math.atan(view / 2 / 4.2);
      const camera = times(lens(tallness, aspect, 0.1, 20), gaze([eye[0], eye[1] + shake * 0.02 * Math.sin(since * 90), eye[2]], [0, shake * 0.03 * Math.cos(since * 70), 0]));
      const sway = Math.sin(time * 0.7) * 0.012, hand: Vec3 = [(tall ? turn(p) * -0.1 : 0.02 + turn(p) * -0.5) + sway, (tall ? -0.06 : -0.2) + rise(p) * (view / 1.95) + Math.sin(time * 0.9 + 1) * 0.008, 0];
      const board: Mat4 = place(hand, [0.05 + sway - shake * 0.05, turn(p) + tilt.x * 0.06, lean(p) + sway * 0.6 - shake * 0.012]);
      const gone = p > CLAP + 0.14;

      const cover: [number, number] = aspect > own ? [1, own / aspect] : [aspect / own, 1];
      const hold = tall ? data.hold.tall : data.hold.wide, soft = p < CLAP ? 0.05 : mix(0.026, 0, ease(p, [CLAP + 0.01, CLAP + 0.12]));
      for (const program of [back, body]) {
        program.use();
        bind(gl, program, "uPhoto", 0, photo);
        gl.uniform2f(program.at("uSize"), canvas.width, canvas.height);
        gl.uniform2f(program.at("uCover"), ...cover);
        gl.uniform2f(program.at("uHold"), hold[0], 1 - hold[1]);
        gl.uniform1f(program.at("uSoft"), soft);
        gl.uniform1f(program.at("uGrade"), p < CLAP ? 0 : 1);
        gl.uniform1f(program.at("uTime"), time);
        gl.uniform1f(program.at("uFlash"), flash);
        gl.uniform1f(program.at("uZoom"), tall ? mix(1.12, 1.04, seg(p, [CLAP, 1])) : mix(1.32, 1.2, seg(p, [CLAP, 1])));
      }
      back.use();
      gl.disable(gl.DEPTH_TEST);
      full.draw();
      if (gone) {
        if (face) face.style.visibility = "hidden";
        return true;
      }
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      body.use();
      gl.uniformMatrix4fv(body.at("uCamera"), false, camera);
      gl.uniform3f(body.at("uEye"), ...eye);
      gl.uniform1f(body.at("uGap"), angle);
      const skin = boards[kind] ?? boards.wide ?? boards.tall, w = BOARD * k, h = CUT[kind].face[3] * k, stick = STICK * k;
      bind(gl, body, "uBoard", 1, skin ?? null);
      bind(gl, body, "uArm", 2, skins.arm);
      bind(gl, body, "uPin", 3, skins.pin);
      const hinge: Vec3 = [-w / 2 + HINGE[0] * k, h / 2 + HINGE[1] * k, 5 * k], [sw, sh] = CUT[kind].sheet;
      const swing = times(times(place(hinge), place([0, 0, 0], [0, 0, angle])), place([w / 2 - HINGE[0] * k, stick / 2, k]));
      const cuts = [[...CUT[kind].face, sw, sh], [...CUT.low, sw, sh], [...CUT.arm, 1200, 99], [...CUT.pin, 72, 72]];
      [place([0, 0, 0]), place([0, h / 2 + stick / 2, 4 * k]), swing, place([hinge[0], hinge[1], 27 * k])].forEach((own, i) => {
        const [left, top, wide, high, sheetW, sheetH] = cuts[i];
        gl.uniform4f(body.at("uCut"), left / sheetW, 1 - (top + high) / sheetH, wide / sheetW, high / sheetH);
        gl.uniformMatrix4fv(body.at("uPlace"), false, times(board, own));
        shape.draw(parts[i], parts[i + 1] - parts[i]);
      });
      if (face) {
        const step = w / (face.offsetWidth || 1);
        printOn(face, times(camera, board), [-w / 2, h / 2, (THICK.board / 2 + 0.4) * k], [step, 0, 0], [0, -step, 0], width, height);
      }
      return true;
    },
    dispose() {
      if (face) for (const name of ["visibility", "transform", "width", "height", "font-size"]) face.style.removeProperty(name);
    },
  };
};

export default SlateScene;
