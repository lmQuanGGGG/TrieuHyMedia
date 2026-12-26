import { ease, mix, track } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet, texture } from "../gl";
import { slab, type Slab } from "../slab";
import { gaze, lens, place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { COUNT, stop } from "./beats";

// Năm chiếc điện thoại đứng thành hàng trên mặt đá đêm, máy quay trượt dọc theo hàng. Màn hình là đèn duy nhất: máy nào tới lượt thì sáng, đi qua rồi thì tắt.
// Mặt đá soi lại từng màn hình bằng cách dò tia thẳng trong shader, nên bóng soi luôn khớp dù máy quay ở đâu.

export type PhonesData = {
  screens: readonly string[];
  /** Bảng cảnh phim của khu nhà đêm, lấy màu làm đốm sáng cửa sổ phía xa. */
  tiles: string;
};

const WIDE = 0.8, HIGH = 1.68, THICK = 0.084, GAP = 1.24;

const COMMON = `
uniform highp sampler2DArray uScreens;
uniform sampler2D uCity;
uniform float uOn[${COUNT}];
// Thành phố xa ngoài nét: đốm cửa sổ, nhìn theo hướng tia.
vec3 city(vec3 ray, float lod) {
  vec2 at = vec2(atan(ray.x, -ray.z) * 0.36 + 0.5, ray.y * 0.72 + 0.36);
  return toLinear(textureLod(uCity, clamp(at, 0.0, 1.0), lod).rgb) * smoothstep(-0.05, 0.12, -ray.z + 0.1);
}
vec3 lit(int i, vec2 uv, float lod) { return undevelop(textureLod(uScreens, vec3(uv, float(i)), lod).rgb) * uOn[i]; }`;

const TABLE = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec2 vUv;
uniform vec3 uEye, uRight, uUp, uAhead;
uniform vec2 uShift, uShade;
uniform mat4 uInto[${COUNT}];
uniform float uTall;
out vec4 color;
${FILMIC}
${COMMON}
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
void main() {
  vec2 s = vUv * 2.0 - 1.0 + uShift;
  vec3 ray = normalize(uAhead + uRight * s.x + uUp * s.y), c = city(ray, 1.0);
  float far = -uEye.y / min(ray.y, -1e-4);
  vec3 p = uEye + ray * far;
  if (ray.y < 0.0 && p.z > -2.3) {
    float grain1 = noise(p.xz * 26.0), grain2 = noise(p.xz * 90.0), vein = smoothstep(0.62, 0.9, noise(p.xz * vec2(2.2, 3.4) + noise(p.xz * 6.0)));
    vec3 stone = vec3(0.020, 0.024, 0.027) * (0.75 + 0.5 * grain1) + vec3(0.016) * vein + vec3(0.05) * smoothstep(0.86, 1.0, grain2);
    vec3 n = normalize(vec3((noise(p.xz * 42.0) - 0.5) * 0.010, 1.0, (noise(p.xz * 42.0 + 9.0) - 0.5) * 0.010));
    vec3 r = reflect(ray, n);
    float facing = clamp(-ray.y, 0.0, 1.0), sheen = 0.05 + 0.95 * pow(1.0 - facing, 4.6);
    vec3 mirror = city(vec3(r.x, r.y, r.z), 3.2) * 0.8, spill = vec3(0.0);
    float shut = 1.0;
    for (int i = 0; i < ${COUNT}; i++) {
      vec3 o = (uInto[i] * vec4(p, 1.0)).xyz, d = (uInto[i] * vec4(r, 0.0)).xyz;
      // Mặt trước của máy ở z = nửa bề dày; tia soi đi về phía đó mới thấy màn hình.
      float t = (${(THICK / 2).toFixed(4)} - o.z) / d.z;
      vec2 at = (o.xy + d.xy * t) / vec2(${WIDE}, ${HIGH});
      if (t > 0.0 && d.z < 0.0) {
        float rough = 1.6 + t * 1.5, soft = 0.012 + t * 0.03;
        float edge = smoothstep(0.5 + soft, 0.5 - soft, abs(at.x)) * smoothstep(0.5 + soft, 0.5 - soft, abs(at.y));
        if (edge > 0.0) {
          vec3 sum = vec3(0.0);
          for (int k = 0; k < 4; k++) sum += lit(i, clamp(at + 0.5 + vec2(0.0, (float(k) - 1.5) * 0.020 * t), 0.02, 0.98), rough);
          mirror = mix(mirror, sum * 0.25, edge);
        }
      }
      // Ánh màn hình rọi xuống mặt đá phía trước máy.
      vec3 away = o - vec3(0.0, -0.25, 0.0);
      float d2 = dot(away, away);
      spill += lit(i, vec2(0.5, 0.42), 7.0) * max(away.z, 0.0) / (0.10 + d2 * d2) * 0.085;
      // Chân máy che sáng.
      float foot = length(max(abs(o.xz) - vec2(${(WIDE / 2).toFixed(3)}, 0.03), 0.0));
      shut *= 0.35 + 0.65 * smoothstep(0.0, 0.16, foot + max(o.z, 0.0) * 0.4);
    }
    c = stone * (vec3(0.10, 0.15, 0.20) + spill * 9.0) * shut + mirror * (sheen * 0.72 + 0.10) * mix(1.0, shut, 0.4) + spill * 0.035;
    c = mix(c, city(ray, 1.0), smoothstep(-2.05, -2.3, p.z) * 0.6);
  }
  float shade = uTall > 0.5 ? smoothstep(uShade.x, uShade.x - 0.3, vUv.y) : smoothstep(uShade.x, uShade.x - 0.4, vUv.x);
  vec2 v = vUv - 0.5;
  c *= (1.0 - uShade.y * shade) * (1.0 - 0.5 * dot(v, v));
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.014, 1.0);
}`;

const PHONE_V = `#version 300 es
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
uniform mat4 uModel, uCamera;
out vec3 vAt, vNormal, vLocal;
out vec2 vUv;
void main() {
  vec4 p = uModel * vec4(aAt, 1.0);
  vAt = p.xyz;
  vNormal = mat3(uModel) * aNormal;
  vLocal = aNormal;
  vUv = aUv;
  gl_Position = uCamera * p;
}`;
const PHONE_F = `#version 300 es
precision highp float;
precision highp sampler2DArray;
in vec3 vAt, vNormal, vLocal;
in vec2 vUv;
uniform vec3 uEye;
uniform vec2 uSize, uShade;
uniform float uBlur, uTall;
uniform int uWhich;
out vec4 color;
${FILMIC}
${COMMON}
void main() {
  vec3 ray = normalize(vAt - uEye), n = normalize(vNormal), r = reflect(ray, n), c, image = vec3(0.0);
  float inside = 0.0;
  float fresnel = pow(1.0 - clamp(dot(-ray, n), 0.0, 1.0), 5.0);
  if (vLocal.z > 0.985) {
    // Màn hình có viền đen mảnh, góc bo; kính phủ ngoài soi nhẹ thành phố.
    vec2 q = (vUv - 0.5) * vec2(${WIDE}, ${HIGH}), box = vec2(${(WIDE / 2 - 0.04).toFixed(3)}, ${(HIGH / 2 - 0.04).toFixed(3)});
    float round1 = 0.07, away = length(max(abs(q) - box + round1, 0.0)) - round1, soft = fwidth(away);
    vec2 uv = q / box * 0.5 + 0.5;
    image = undevelop(texture(uScreens, vec3(uv, float(uWhich)), uBlur).rgb) * uOn[uWhich] * 1.12;
    inside = smoothstep(soft, -soft, away);
    c = vec3(0.0035) + city(r, 2.4) * (0.030 + 0.6 * fresnel) + vec3(0.004, 0.006, 0.008);
  } else {
    // Viền kim loại phay xước.
    vec3 env = city(r, 4.0) * 1.5 + vec3(0.030, 0.040, 0.052) * (0.5 + 0.5 * r.y);
    c = env * vec3(0.72, 0.74, 0.76) * (0.35 + 0.65 * fresnel) + vec3(0.010, 0.012, 0.014);
    c += lit(uWhich, vec2(0.5), 7.0) * 0.10 * smoothstep(0.2, 0.9, vLocal.z);
  }
  vec2 v = gl_FragCoord.xy / uSize;
  float shade = uTall > 0.5 ? smoothstep(uShade.x, uShade.x - 0.3, v.y) : smoothstep(uShade.x, uShade.x - 0.4, v.x);
  float dim = (1.0 - uShade.y * shade) * (1.0 - 0.5 * dot(v - 0.5, v - 0.5));
  // Trộn mép màn hình sau khi đã đổi màu, không thì mép ảnh sáng sẽ răng cưa.
  color = vec4(mix(develop(c * dim), develop((c + image) * dim), inside) + grain(gl_FragCoord.xy) * 0.012, 1.0);
}`;

/** Đốm cửa sổ ngoài nét của khu nhà đêm: màu lấy từ chính các cảnh phim. */
function bokeh(atlas: HTMLImageElement): HTMLCanvasElement {
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d"), tiny = document.createElement("canvas"), small = tiny.getContext("2d", { willReadFrequently: true });
  canvas.width = 1024;
  canvas.height = 512;
  tiny.width = 4;
  tiny.height = 3;
  if (!pen || !small) return canvas;
  small.drawImage(atlas, 0, 0, 4, 3);
  const tones = small.getImageData(0, 0, 4, 3).data, fade = pen.createLinearGradient(0, 0, 0, 512);
  fade.addColorStop(0, "#070d14");
  fade.addColorStop(0.62, "#0d1a24");
  fade.addColorStop(1, "#1b1510");
  pen.fillStyle = fade;
  pen.fillRect(0, 0, 1024, 512);
  let seed = 31;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  pen.globalCompositeOperation = "lighter";
  for (let row = 0; row < 11; row += 1) for (let i = 0; i < 26; i += 1) {
    if (random() < 0.5) continue;
    const pick = Math.floor(random() * 12) * 4, x = i * 41 + (row % 2) * 6 + random() * 5, y = 14 + row * 43 + random() * 4, r = 13 + random() * 5, power = (0.1 + random() ** 2 * 0.42) * Math.min(1, 1.25 - y / 620);
    // Nghiêng về ấm: ánh đèn trong nhà nhiều hơn ánh màn hình.
    const warm = [1.32, 0.98, 0.66], [red, green, blue] = warm.map((k, c) => Math.min(255, (tones[pick + c] * 1.25 + 26) * k));
    const disc = pen.createRadialGradient(x, y, 0, x, y, r);
    disc.addColorStop(0, `rgba(${red},${green},${blue},${power * 0.75})`);
    disc.addColorStop(0.78, `rgba(${red},${green},${blue},${power})`);
    disc.addColorStop(0.92, `rgba(${red},${green},${blue},${power * 0.7})`);
    disc.addColorStop(1, `rgba(${red},${green},${blue},0)`);
    pen.fillStyle = disc;
    pen.beginPath();
    pen.arc(x, y, r, 0, 7);
    pen.fill();
  }
  return canvas;
}

const PhonesScene: Make<PhonesData> = async (canvas, data) => {
  const gl = open(canvas), table = build(gl, FULL, TABLE), body = build(gl, PHONE_V, PHONE_F), full = sheet(gl);
  const [atlas, ...screens] = await Promise.all([data.tiles, ...data.screens].map(picture));
  const far = texture(gl, bokeh(atlas)), into: Slab = { data: [], index: [] };
  slab(into, WIDE, HIGH, THICK, 0.105, 0.026, 0, 10);
  const phone = mesh(gl, new Float32Array(into.data), new Uint32Array(into.index), [3, 3, 2, 1]);

  const layers = gl.createTexture(), w = screens[0].naturalWidth, h = screens[0].naturalHeight, sharp = gl.getExtension("EXT_texture_filter_anisotropic");
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D_ARRAY, layers);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.floor(Math.log2(Math.max(w, h))) + 1, gl.RGBA8, w, h, COUNT);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  screens.forEach((image, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, w, h, 1, gl.RGBA, gl.UNSIGNED_BYTE, image));
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  if (sharp) gl.texParameterf(gl.TEXTURE_2D_ARRAY, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 6);

  // Mỗi máy ngả lưng một chút và xoay lệch nhau vài độ cho giống người thật đặt xuống.
  const lean = -0.17, yaws = [0.13, -0.09, 0.07, -0.12, 0.1], spots = yaws.map((yaw, i) => {
    const model = place([(i - 2) * GAP, (HIGH / 2) * Math.cos(lean) - (THICK / 2) * Math.sin(lean) - 0.004, [0, -0.1, 0.05, -0.06, 0.02][i]], [lean, yaw, 0]);
    return { model, back: undo(model) };
  });
  const along = track([[0, 0.9], [0.2, 0.75], ...Array.from({ length: COUNT }, (_, i) => [[stop(i) - 0.035, i], [stop(i) + 0.05, i]] as const).flat()]);
  let width = 1, height = 1;

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, time, tilt }: Frame) {
      const aspect = width / height, tall = aspect < 0.8, near = ease(p, [0.16, stop(0) - 0.02]), at = along(p), x = (at - 2) * GAP;
      // Lúc mở đứng xa nhìn cả dãy; sau đó áp sát từng máy.
      const eye: Vec3 = tall
        ? [mix(-4.1, x - 0.5, near) + tilt.x * 0.1, mix(1.25, 1.0, near), mix(4.5, 3.9, near)]
        : [mix(-5.3, x - 0.62, near) + tilt.x * 0.16, mix(1.12, 0.96, near) - tilt.y * 0.05 + (1 - enter) * 0.3, mix(2.9, 2.75, near)];
      const look: Vec3 = tall ? [mix(-0.95, x, near), mix(0.72, 0.8, near), 0] : [mix(-0.83, x, near), mix(0.66, 0.78, near), 0];
      const high = tall ? mix(0.62, 0.72, near) : mix(0.56, 0.64, near), shift: [number, number] = tall ? [0, mix(0.4, 0.29, near)] : [mix(0.44, 0.4, near), 0];
      const facing = gaze(eye, look), camera = times(lens(high, aspect, 0.1, 40, shift), facing), t = Math.tan(high / 2);
      const row = (r: number, k: number): Vec3 => [facing[r] * k, facing[4 + r] * k, facing[8 + r] * k];
      // Máy tới lượt sáng hết cỡ, máy đã qua tắt dần, máy chưa tới sáng mờ chờ.
      const glow = spots.map((_, i) => {
        const calm = i === 1 ? 0.62 : 1;
        const gone = at - i, idle = 0.5 + 0.06 * Math.sin(time * 1.7 + i * 2.1);
        return calm * mix(0.86, gone > 0 ? Math.max(0, 1 - gone * 1.5) : Math.max(idle, 1 + gone * 0.7), near);
      });
      const share = (program: typeof table) => {
        bind(gl, program, "uScreens", 0, layers, gl.TEXTURE_2D_ARRAY);
        bind(gl, program, "uCity", 1, far);
        gl.uniform1fv(program.at("uOn[0]"), glow);
        gl.uniform3f(program.at("uEye"), ...eye);
        gl.uniform1f(program.at("uTall"), Number(tall));
        gl.uniform2f(program.at("uShade"), tall ? mix(0.62, 0.5, near) : 0.62, tall ? 0.94 : 0.9);
      };
      gl.disable(gl.DEPTH_TEST);
      table.use();
      share(table);
      gl.uniform3f(table.at("uRight"), ...row(0, t * aspect));
      gl.uniform3f(table.at("uUp"), ...row(1, t));
      gl.uniform3f(table.at("uAhead"), ...row(2, -1));
      gl.uniform2f(table.at("uShift"), -shift[0], -shift[1]);
      spots.forEach(({ back }, i) => gl.uniformMatrix4fv(table.at(`uInto[${i}]`), false, back));
      full.draw();

      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      body.use();
      share(body);
      gl.uniformMatrix4fv(body.at("uCamera"), false, camera);
      gl.uniform2f(body.at("uSize"), canvas.width, canvas.height);
      spots.forEach(({ model }, i) => {
        gl.uniformMatrix4fv(body.at("uModel"), false, model);
        gl.uniform1i(body.at("uWhich"), i);
        gl.uniform1f(body.at("uBlur"), mix(-0.6, Math.min(3.2, Math.abs(at - i) * 1.9 - 0.6), near));
        phone.draw();
      });
      return true;
    },
    dispose() {},
  };
};

/** Nghịch đảo của một phép đặt chỉ xoay và dời. */
function undo(m: Mat4): Mat4 {
  const out = new Float32Array(16);
  for (let r = 0; r < 3; r += 1) {
    for (let c = 0; c < 3; c += 1) out[c * 4 + r] = m[r * 4 + c];
    out[12 + r] = -(m[r * 4] * m[12] + m[r * 4 + 1] * m[13] + m[r * 4 + 2] * m[14]);
  }
  out[15] = 1;
  return out;
}

export default PhonesScene;
