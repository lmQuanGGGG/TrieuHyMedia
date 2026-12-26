import { ease, mix, seg, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet, texture } from "../gl";
import { printOn } from "../print";
import { slab, type Slab } from "../slab";
import { gaze, lens, place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CLAP } from "./beats";

// Tấm bảng "cờ-lắp" giơ trước ống kính. Bảng mica mờ nhìn xuyên thấy lớp học đang nhoè phía sau, thông tin khoá học in thẳng trên bảng (chữ HTML thật).
// Thanh gỗ gập xuống: khuôn hình giật nhẹ, chớp sáng, màu phẳng của máy quay chuyển thành màu đã lên, rồi nét kéo từ bảng sang người đang giảng.

export type SlateData = {
  photo: string;
  /** Điểm phải giữ trong khung khi cắt ảnh (0..1, gốc trên trái), riêng cho khung ngang và khung dọc. */
  hold: { wide: readonly [number, number]; tall: readonly [number, number] };
  /** Khối chữ in trên bảng. */
  face: () => HTMLElement | null;
};

const WIDE = 1.6, HIGH = 0.98, STICK = 0.115;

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
uniform float uLong, uGap;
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
  if (vKind < 0.5) {
    // Mica mờ: ánh sáng phía sau xuyên qua, mép tấm gom sáng và hơi ngả xanh.
    float rim = 1.0 - smoothstep(0.55, 0.98, abs(vFace));
    vec3 through = shot(at + n.xy * 0.03, 6.2);
    c = through * 0.62 + vec3(0.62, 0.64, 0.62) * (0.20 + 0.62 * lit);
    c *= 0.97 + 0.05 * noise(vUv * vec2(900.0, 560.0));
    // Bóng của thanh gỗ đổ xuống mép trên bảng.
    c *= 1.0 - 0.32 * smoothstep(0.045, 0.0, 1.0 - vUv.y) ;
    c = mix(c, through * 0.7 + vec3(0.62, 0.86, 0.80) * (0.35 + 0.7 * lit), rim * 0.8);
    // Vệt bút lông đã lau, chỉ thấy khi nghiêng.
    c -= 0.018 * smoothstep(0.45, 0.8, noise(vec2(vUv.x * 7.0 + vUv.y * 3.0, vUv.y * 26.0))) * (1.0 - rim);
    c += mirror * (fresnel + 0.02) * 0.9;
  } else {
    // Thanh gỗ: mặt trước sơn sọc chéo, cạnh để mộc.
    float up = vKind > 1.5 ? 1.0 : -1.0;
    float s = vUv.x * uLong * 4.2 + up * (vUv.y - 0.5) * 0.52, f = abs(fract(s) - 0.5), w = fwidth(s) * 0.75;
    float stripe = smoothstep(0.25 - w, 0.25 + w, f);
    float fibre = noise(vec2(vUv.x * uLong * 14.0, vUv.y * 46.0 + vKind * 9.0)) * 0.6 + noise(vec2(vUv.x * uLong * 60.0, vUv.y * 160.0)) * 0.4;
    vec3 wood = mix(vec3(0.33, 0.19, 0.095), vec3(0.62, 0.42, 0.23), fibre);
    vec3 paint = mix(vec3(0.016, 0.017, 0.018), vec3(0.74, 0.74, 0.70), stripe) * (0.93 + 0.1 * fibre);
    float worn = smoothstep(0.80, 0.93, noise(vUv * vec2(uLong * 26.0, 7.0) + vKind * 3.0)) * smoothstep(0.30, 0.5, abs(vUv.y - 0.5));
    float front = smoothstep(0.75, 0.95, vFace);
    vec3 skin = mix(wood, paint, front * (1.0 - worn * 0.7));
    // Chốt thép ở đầu trái.
    vec2 d = (vUv - vec2(0.045 / uLong * 1.05, 0.5)) * vec2(uLong, ${STICK.toFixed(3)});
    float bolt = length(d), head = smoothstep(0.024, 0.0225, bolt) * front;
    skin = mix(skin, vec3(0.30, 0.31, 0.31) * (0.6 + 0.8 * smoothstep(0.024, -0.024, d.x - d.y)), head);
    skin *= 1.0 - 0.6 * smoothstep(0.034, 0.024, bolt) * (1.0 - head) * front;
    c = skin * (0.17 + 0.95 * lit) + mirror * (fresnel * 0.8 + 0.025 + head * 0.35);
    c *= mix(1.0, 0.55 + 0.45 * smoothstep(0.0, 0.10, uGap), vKind > 1.5 ? smoothstep(0.35, -0.9, n.y) : smoothstep(-0.35, 0.9, n.y));
  }
  c = c * (1.0 + uFlash * 0.7);
  color = vec4(develop(c) + grain(gl_FragCoord.xy + fract(uTime) * 71.0) * 0.012, 1.0);
}`;

const SlateScene: Make<SlateData> = async (canvas, data) => {
  const gl = open(canvas), back = build(gl, FULL, BACK), body = build(gl, BODY_V, BODY_F), full = sheet(gl);
  const image = await picture(data.photo), photo = texture(gl, image), own = image.naturalWidth / image.naturalHeight, face = data.face();
  let width = 1, height = 1, shape = mesh(gl, new Float32Array(9), new Uint16Array(3), [3, 3, 2, 1]), parts: number[] = [], size: readonly [number, number] = [WIDE, HIGH], view = 1.95, hit = -9, before = 0;

  const assemble = () => {
    const made: Slab = { data: [], index: [] };
    parts = [0];
    slab(made, size[0], size[1], 0.026, 0.03, 0.008, 0);
    parts.push(made.index.length);
    slab(made, size[0], STICK, 0.044, 0.008, 0.006, 1);
    parts.push(made.index.length);
    slab(made, size[0], STICK, 0.044, 0.008, 0.006, 2);
    parts.push(made.index.length);
    shape = mesh(gl, new Float32Array(made.data), new Uint16Array(made.index), [3, 3, 2, 1]);
  };

  const rise = track([[0, -1.9], [0.15, 0], [CLAP + 0.02, 0], [CLAP + 0.13, -2.3]]), lean = track([[0, 0.55], [0.17, -0.035], [0.4, 0.03], [CLAP + 0.02, 0.0], [CLAP + 0.13, 0.5]]);
  const turn = track([[0, -0.9], [0.18, -0.2], [CLAP, 0.12], [CLAP + 0.13, 0.5]]), jaw = track([[0, 0.26], [0.2, 0.26], [0.4, 0.46], [0.425, 0.46]]);

  return {
    resize(w, h) {
      width = w;
      height = h;
      const aspect = w / h, tall = aspect < 0.8;
      size = tall ? [1, 1.25] : [WIDE, HIGH];
      view = tall ? 1.1 / aspect : Math.max(1.95, 1.78 / aspect);
      assemble();
      if (face) {
        // Chữ trên bảng tính theo bề rộng bảng, nên chỉ cần đặt cỡ chữ gốc một lần.
        const px = (size[0] / view) * h;
        face.style.width = `${px.toFixed(1)}px`;
        face.style.height = `${((px * size[1]) / size[0]).toFixed(1)}px`;
        face.style.fontSize = `${(px / (tall ? 25 : 46)).toFixed(3)}px`;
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
      gl.uniform1f(body.at("uLong"), size[0]);
      gl.uniform1f(body.at("uGap"), angle);
      const [w, h] = size, low = h / 2 + STICK / 2 + 0.004, pin: Vec3 = [-w / 2 + 0.045, low + STICK + 0.002, 0.004];
      const jawAt = times(times(place(pin), place([0, 0, 0], [0, 0, angle])), place([w / 2 - 0.045, 0, 0]));
      [place([0, 0, 0]), place([0, low, 0.004]), jawAt].forEach((own, i) => {
        gl.uniformMatrix4fv(body.at("uPlace"), false, times(board, own));
        shape.draw(parts[i], parts[i + 1] - parts[i]);
      });
      if (face) {
        const k = w / (face.offsetWidth || 1);
        printOn(face, times(camera, board), [-w / 2, h / 2, 0.0135], [k, 0, 0], [0, -k, 0], width, height);
      }
      return true;
    },
    dispose() {
      if (face) for (const name of ["visibility", "transform", "width", "height", "font-size"]) face.style.removeProperty(name);
    },
  };
};

export default SlateScene;
