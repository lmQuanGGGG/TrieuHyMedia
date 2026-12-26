import { build, FILMIC, type Program } from "./gl";
import { bytes } from "./pack";
import type { Mat4, Vec3 } from "./space";

// Phòng dựng bằng Blender, ánh sáng đã tính sẵn (Cycles) và cất theo từng nhóm đèn. Trang chỉ cộng các nhóm lại với cường độ tuỳ lúc,
// nên bật tắt đèn hay đổi màu ánh màn hình thì cả phòng đổi theo như thật mà gần như không tốn sức máy.
// Mặt lớn (tường, sàn, rèm) đọc ánh sáng từ ảnh, đồ đạc đọc ánh sáng gắn ở từng đỉnh. Số nào cũng là căn bậc hai của độ sáng thật chia cho `dinh`.

/** Kiểu số của từng luồng trong tệp nhị phân: [vị trí byte, kiểu, số thành phần]. */
type Stream = readonly [offset: number, kind: "i16" | "i8" | "u16" | "u8" | "f32" | "u32", size: number];
type Shape = { tep: string; soDinh: number; soChiSo: number; luong: Record<string, Stream> };
export type Item = { ten: string; khoi: "mat" | "dinh"; chiSoTu: number; soChiSo: number; nhomRoi: string; loai: "thuong" | "man" | "la" | "kinh" };
type Matter = { ten: string; anh: number; mau: Vec3; bong: number; phat: Vec3; phatNhom: number; mo?: number };
/** Tệp `canh.json` do phần dựng Blender xuất ra. */
type Sheet = {
  hop: { min: Vec3; max: Vec3 };
  /** `nen`: ánh của nhóm đèn này trên nền trống quanh cảnh. */
  nhom: readonly { ten: string; dinh: number; nen?: Vec3 }[];
  anh: readonly string[];
  vatlieu: readonly Matter[];
  bando: { co: number; tep: readonly string[] };
  mat: Shape;
  dinh: Shape;
  mon: readonly Item[];
  /** Màu nền trống, và bảng giờ trong ngày → độ sáng từng nhóm đèn. Chỉ cảnh ngoài trời có. */
  nenMau?: Vec3;
  gio?: readonly { h: number; he: Readonly<Record<string, number>> }[];
};

export type Look = {
  matrix: Mat4;
  eye: Vec3;
  /** Độ sáng và màu của từng nhóm đèn, theo tên nhóm. Nhóm không nhắc tới thì tắt. */
  light: Readonly<Record<string, Vec3>>;
  exposure: number;
  /** Dời một món (mét), co bề ngang của nó quanh trục giữa phòng, hoặc giấu hẳn. */
  move?: (item: Item) => { shift?: Vec3; wide?: number; hide?: boolean } | undefined;
  /** Đặt các biến riêng của cảnh. */
  set?: (program: Program) => void;
};

const MOST = 8, KINDS = ["thuong", "man", "la", "kinh"] as const;
type Options = {
  /** Máy nhỏ: ảnh ánh sáng bớt một nửa mỗi chiều; cảnh có nhiều ảnh bề mặt thì ảnh bề mặt cũng vậy. */
  small?: boolean;
  /** Vẽ vào khung tuyến tính (frame.ts) để kính và tán lá pha màu đúng. Không bật thì vẽ thẳng lên canvas. */
  soft?: boolean;
};

const VERTEX = `#version 300 es
precision highp float;
precision highp int;
layout(location = 0) in vec4 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in vec2 aLightUv;
layout(location = 4) in vec4 aLight0;
layout(location = 5) in vec4 aLight1;
layout(location = 6) in vec4 aLight2;
layout(location = 7) in vec4 aLight3;
layout(location = 8) in vec4 aLight4;
layout(location = 9) in vec4 aLight5;
layout(location = 10) in vec4 aLight6;
layout(location = 11) in vec4 aLight7;
uniform mat4 uCamera;
uniform vec3 uLow, uHigh, uShift, uTint[${MOST}];
uniform float uPeak[${MOST}], uWide;
uniform int uCount;
uniform bool uFaces;
out vec2 vUv;
// Ở mép khối, điểm ảnh chỉ bị phủ một phần: lấy số ngay trong phần được phủ, không thì mép vải và mép gỗ nổi đốm sáng.
centroid out vec2 vLightUv;
centroid out vec3 vLight, vAt, vNormal;
flat out int vMatter;
void main() {
  vec3 at = mix(uLow, uHigh, (aAt.xyz + 32767.0) / 65534.0);
  at.x *= uWide;
  at += uShift;
  vAt = at;
  vNormal = aNormal;
  vUv = aUv;
  vLightUv = aLightUv;
  vMatter = int(aAt.w + 0.5);
  vLight = vec3(0.0);
  if (!uFaces) {
    vec4 light[${MOST}] = vec4[${MOST}](aLight0, aLight1, aLight2, aLight3, aLight4, aLight5, aLight6, aLight7);
    // Bình phương ngay tại đỉnh rồi mới để card nội suy, đúng như lúc nướng.
    for (int k = 0; k < uCount; k++) vLight += light[k].rgb * light[k].rgb * uPeak[k] * uTint[k];
  }
  gl_Position = uCamera * vec4(at, 1.0);
}`;

/** Cảnh tự viết hai hàm: `emit(uv)` là hình trên màn chiếu, `shine(...)` là phần bóng loáng đổi theo chỗ đứng (nướng sẵn không có). */
const fragment = (own: string, soft: boolean, size: number) => `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2DArray;
in vec2 vUv;
centroid in vec2 vLightUv;
centroid in vec3 vLight, vAt, vNormal;
flat in int vMatter;
uniform sampler2DArray uPaint, uLightMap;
uniform sampler2D uMatter;
uniform vec3 uTint[${MOST}], uEye;
uniform float uPeak[${MOST}], uExposure;
uniform int uCount, uKind, uTurnOf;
uniform bool uFaces;
out vec4 color;
${FILMIC}
${own}
void main() {
  vec4 matter = texelFetch(uMatter, ivec2(0, vMatter), 0), glow = texelFetch(uMatter, ivec2(1, vMatter), 0), rest = texelFetch(uMatter, ivec2(2, vMatter), 0);
  vec2 dx = dFdx(vUv), dy = dFdy(vUv);
  if (uKind == 1) {
    color = vec4(develop(emit(vUv, dx, dy)), 1.0);
    return;
  }
  vec4 paint = matter.w < 0.0 ? vec4(1.0) : textureGrad(uPaint, vec3(vUv, matter.w), dx, dy);
  float cover = 1.0;
${soft ? `
  // Lá vẽ ba lượt: phần đặc có ghi chiều sâu, rồi pha phần mép và phần xa, sau cùng ghi chiều sâu chỗ lá dày để kính phía sau không đè lên.
  if (uKind == 2) {
    vec2 ex = dx * ${size.toFixed(1)}, ey = dy * ${size.toFixed(1)};
    float far = 0.5 * log2(max(max(dot(ex, ex), dot(ey, ey)), 1e-6));
    cover = mix(clamp((paint.a - 0.5) / max(fwidth(paint.a), 1e-3) + 0.5, 0.0, 1.0), paint.a, smoothstep(0.0, 1.5, far));
    if (uTurnOf == 1 ? cover < 0.93 : uTurnOf == 2 ? cover >= 0.93 || cover < 0.02 : cover < 0.4) discard;
  }` : `
  if (uKind == 2 && paint.a < 0.5 - clamp((length(abs(dx) + abs(dy)) * ${size.toFixed(1)} - 1.0) * 0.05, 0.0, 0.2)) discard;`}
  vec3 light = vLight;
  if (uFaces) {
    light = vec3(0.0);
    for (int k = 0; k < uCount; k++) {
      vec3 part = texture(uLightMap, vec3(vLightUv, float(k))).rgb;
      light += part * part * uPeak[k] * uTint[k];
    }
  }
  vec3 base = paint.rgb * matter.rgb, own = glow.rgb * paint.rgb;
  if (glow.w >= 0.0) own *= uTint[int(glow.w + 0.5)];
  vec3 gleam = shine(vAt, normalize(vAt - uEye), normalize(vNormal), base, rest.y);
${soft ? `
  // Kính: phần trong pha theo độ đục, phần soi bóng thì cộng nguyên.
  if (uKind == 3) cover = rest.x;
  vec3 c = toLinear(develop((base * light + own + (uKind == 3 ? vec3(0.0) : gleam)) * uExposure)) * cover;
  color = uKind == 3 ? vec4(c + toLinear(develop(gleam * uExposure)), cover) : vec4(c, cover);` : `
  vec3 c = (base * light + own + gleam) * uExposure;
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.012, uKind == 3 ? rest.x : cover);`}
}`;

const NUMBER = { i16: "SHORT", i8: "BYTE", u16: "UNSIGNED_SHORT", u8: "UNSIGNED_BYTE", f32: "FLOAT", u32: "UNSIGNED_INT" } as const;

async function fetched(path: string): Promise<Response> {
  const answer = await fetch(path);
  if (!answer.ok) throw new Error(`Thiếu tệp cảnh: ${path}`);
  return answer;
}

/** Lượt vẽ: loại món, lượt của lá, có pha với thứ phía sau không, có ghi chiều sâu không. */
type Turn = { kind: number; turn: number; blend: boolean; ink: boolean };
const PLAIN: readonly Turn[] = [0, 1, 2, 3].map((kind) => ({ kind, turn: 0, blend: kind === 3, ink: true }));
const SOFT: readonly Turn[] = [
  { kind: 0, turn: 0, blend: false, ink: true }, { kind: 1, turn: 0, blend: false, ink: true },
  { kind: 2, turn: 1, blend: false, ink: true }, { kind: 2, turn: 2, blend: true, ink: true }, { kind: 2, turn: 3, blend: false, ink: false },
  { kind: 3, turn: 0, blend: true, ink: true },
];

/** Nạp một cảnh đã nướng sáng từ thư mục `folder`. */
export async function baked(gl: WebGL2RenderingContext, folder: string, own: string, { small = false, soft = false }: Options = {}) {
  const sheet = (await (await fetched(`${folder}/canh.json`)).json()) as Sheet, groups = sheet.nhom, side = small ? sheet.bando.co / 2 : sheet.bando.co;
  const size = small && sheet.anh.length > 8 ? 512 : 1024;
  const raw: ImageBitmapOptions = { colorSpaceConversion: "none", premultiplyAlpha: "none" };
  const shrunk = (to: number): ImageBitmapOptions => ({ ...raw, resizeWidth: to, resizeHeight: to, resizeQuality: "high" });
  const image = async (name: string, options: ImageBitmapOptions = raw) => createImageBitmap(await (await fetched(`${folder}/${name}`)).blob(), options);
  const [faces, props, paints, lights] = await Promise.all([
    bytes(`${folder}/${sheet.mat.tep}`),
    bytes(`${folder}/${sheet.dinh.tep}`),
    Promise.all(sheet.anh.map((name) => image(name, size < 1024 ? shrunk(size) : raw))),
    Promise.all(sheet.bando.tep.map((name) => image(name, small ? shrunk(side) : raw))),
  ]);
  const program = build(gl, VERTEX, fragment(own, soft, size));

  const stack = async (images: readonly ImageBitmap[], wide: number, format: number, painted: boolean) => {
    const made = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, made);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, painted ? Math.log2(wide) + 1 : 1, format, wide, wide, images.length);
    for (const [layer, picture] of images.entries()) {
      gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, layer, wide, wide, 1, gl.RGBA, gl.UNSIGNED_BYTE, picture);
      picture.close();
      // Đưa từng tấm một, nhường lượt giữa hai tấm để trang đang cuộn không khựng.
      await new Promise((done) => setTimeout(done));
    }
    const wrap = painted ? gl.REPEAT : gl.CLAMP_TO_EDGE, sharp = painted && gl.getExtension("EXT_texture_filter_anisotropic");
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, wrap);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, wrap);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, painted ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    if (painted) gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    if (sharp) gl.texParameterf(gl.TEXTURE_2D_ARRAY, sharp.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(sharp.MAX_TEXTURE_MAX_ANISOTROPY_EXT) as number));
    return made;
  };
  const paint = await stack(paints, size, gl.SRGB8_ALPHA8, true), light = await stack(lights, side, gl.RGBA8, false);

  // Mỗi vật liệu một hàng ba ô: màu + số ảnh, màu tự phát + nhóm đèn, độ trong + độ bóng.
  const matter = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, matter);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 3, sheet.vatlieu.length, 0, gl.RGBA, gl.FLOAT, new Float32Array(sheet.vatlieu.flatMap((one) => [...one.mau, one.anh, ...one.phat, one.phatNhom, one.mo ?? 1, one.bong, 0, 0])));
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);

  const shape = (from: Shape, bytes: ArrayBuffer) => {
    const made = gl.createVertexArray(), split = from.luong.chiSo[0];
    gl.bindVertexArray(made);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(bytes, 0, split), gl.STATIC_DRAW);
    const feed = (location: number, name: string, scaled: boolean) => {
      const [offset, kind, size] = from.luong[name];
      gl.enableVertexAttribArray(location);
      gl.vertexAttribPointer(location, size, gl[NUMBER[kind]], scaled, 0, offset);
    };
    feed(0, "viTri", false);
    feed(1, "phapTuyen", true);
    feed(2, "uv", false);
    if (from.luong.uvDen) feed(3, "uvDen", true);
    if (from.luong.den) groups.forEach((_, k) => {
      gl.enableVertexAttribArray(4 + k);
      gl.vertexAttribPointer(4 + k, 4, gl.UNSIGNED_BYTE, true, 4 * groups.length, from.luong.den[0] + 4 * k);
    });
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(bytes, split, from.soChiSo * 4), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return made;
  };
  const shapes = { mat: shape(sheet.mat, faces), dinh: shape(sheet.dinh, props) };
  // Vẽ theo loại để ít đổi trạng thái; đồ kính vẽ sau cùng vì phải pha với thứ ở phía sau.
  const sorted = KINDS.map((kind) => sheet.mon.filter((item) => item.loai === kind));
  const peaks = new Float32Array(MOST), tints = new Float32Array(MOST * 3);
  groups.forEach(({ dinh }, k) => { peaks[k] = dinh; });

  return {
    sheet,
    draw({ matrix, eye, light: lit, exposure, move, set }: Look) {
      program.use();
      groups.forEach(({ ten }, k) => tints.set(lit[ten] ?? [0, 0, 0], k * 3));
      const put = (unit: number, name: string, target: number, made: WebGLTexture) => {
        gl.activeTexture(gl.TEXTURE0 + unit);
        gl.bindTexture(target, made);
        gl.uniform1i(program.at(name), unit);
      };
      put(0, "uPaint", gl.TEXTURE_2D_ARRAY, paint);
      put(1, "uLightMap", gl.TEXTURE_2D_ARRAY, light);
      put(2, "uMatter", gl.TEXTURE_2D, matter);
      set?.(program);
      gl.uniformMatrix4fv(program.at("uCamera"), false, matrix);
      gl.uniform3fv(program.at("uEye"), eye);
      gl.uniform3fv(program.at("uLow"), sheet.hop.min);
      gl.uniform3fv(program.at("uHigh"), sheet.hop.max);
      gl.uniform3fv(program.at("uTint"), tints);
      gl.uniform1fv(program.at("uPeak"), peaks);
      gl.uniform1i(program.at("uCount"), groups.length);
      gl.uniform1f(program.at("uExposure"), exposure);
      gl.enable(gl.DEPTH_TEST);
      gl.blendFunc(soft ? gl.ONE : gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      for (const { kind, turn, blend, ink } of soft ? SOFT : PLAIN) {
        if (!sorted[kind].length) continue;
        gl.uniform1i(program.at("uKind"), kind);
        gl.uniform1i(program.at("uTurnOf"), turn);
        if (kind >= 2) gl.disable(gl.CULL_FACE);
        else gl.enable(gl.CULL_FACE);
        if (blend) gl.enable(gl.BLEND);
        else gl.disable(gl.BLEND);
        gl.depthMask(!blend);
        gl.colorMask(ink, ink, ink, ink);
        for (const item of sorted[kind]) {
          const { shift = [0, 0, 0], wide = 1, hide = false } = move?.(item) ?? {};
          if (hide) continue;
          gl.bindVertexArray(shapes[item.khoi]);
          gl.uniform1i(program.at("uFaces"), item.khoi === "mat" ? 1 : 0);
          gl.uniform3f(program.at("uShift"), shift[0], shift[1], shift[2]);
          gl.uniform1f(program.at("uWide"), wide);
          gl.drawElements(gl.TRIANGLES, item.soChiSo, gl.UNSIGNED_INT, item.chiSoTu * 4);
        }
      }
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.DEPTH_TEST);
      gl.bindVertexArray(null);
    },
  };
}
