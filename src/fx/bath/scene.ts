import { ease, mix, seg, smooth } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, plain, sheet, texture } from "../gl";
import { clouds } from "../noise";
import { sight, SIGHT } from "../sight";
import type { Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { GROW, LAMP, PAN } from "./beats";

// Buồng tối tráng ảnh: tờ giấy trắng nằm dưới nước, ảnh tốt nghiệp nổi dần dưới đèn đỏ. Đèn trắng bật lên thì ra màu, rồi máy đi dọc bồn rửa, năm tấm còn lại đang ngâm ở đó.
// Đơn vị: màn ngang là chiều cao khung hình, màn dọc là chiều ngang khung hình.

export type BathData = {
  photos: readonly string[];
  /** Khối chữ; cũng ngả đỏ theo đèn. */
  words: () => HTMLElement | null;
};

/** Mỗi tấm: tâm x, z; bề ngang; góc xoay. Bề cao tính từ hình. */
type Print = readonly [x: number, z: number, wide: number, turn: number];
const ACROSS: readonly Print[] = [[0.35, 0.015, 0.98, -0.012], [1.24, 0.0, 0.54, 0.03], [1.985, -0.262, 0.79, -0.024], [1.955, 0.292, 0.78, 0.018], [2.87, -0.272, 0.78, 0.022], [2.85, 0.296, 0.70, -0.028]];
const DOWN: readonly Print[] = [[0, -0.6, 0.95, -0.012], [-0.03, 1.74, 0.82, 0.024], [0.02, 2.7, 0.93, -0.02], [-0.02, 3.38, 0.92, 0.016], [0.02, 4.08, 0.93, -0.014], [0, 4.8, 0.92, 0.02]];

const WATER = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform sampler2D uPhotos[6], uMist;
uniform vec4 uPrints[6];
uniform vec2 uHalf[6];
uniform vec4 uTub, uShade;
uniform float uTime, uGrow, uLamp;
uniform vec2 uLook;
${SIGHT}
${FILMIC}
const vec3 RED = vec3(1.0, 0.040, 0.012);
float box(vec2 q, vec2 b, float r) { vec2 d = abs(q) - b + r; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r; }
// Độ dốc mặt nước: vài lớp sóng dài lăn tăn, cộng gợn nhỏ.
vec2 slope(vec2 p) {
  vec2 s = vec2(0.0);
  for (int i = 0; i < 6; i++) {
    float f = float(i), a = f * 1.73 + 0.4;
    vec2 k = vec2(cos(a), sin(a)) * (5.0 + f * 3.6);
    s += k * cos(dot(k, p) + uTime * (0.9 + f * 0.33) + f * 1.9) * (0.0030 / (1.0 + f * 0.75));
  }
  vec2 to = p * 0.62 + uTime * vec2(0.010, 0.007), m = textureLod(uMist, to, 3.4).rg - 0.5;
  return s + m * 0.045;
}
// Lưới sáng dưới đáy nước.
float net(vec2 p) {
  vec2 warp = (textureLod(uMist, p * 0.5 + uTime * 0.008, 4.0).rg - 0.5) * 0.30;
  float a = textureLod(uMist, (p + warp) * 0.80 + uTime * vec2(0.011, -0.008), 2.9).r - textureLod(uMist, (p - warp).yx * 0.74 - uTime * vec2(0.009, 0.010), 2.9).g;
  float b = textureLod(uMist, (p - warp) * 1.15 - uTime * vec2(0.010, 0.013) + 0.4, 2.9).b - textureLod(uMist, (p + warp).yx * 1.07 + uTime * vec2(0.012, -0.006) + 0.7, 2.9).r;
  return pow(1.0 - min(1.0, abs(a) * 2.2), 5.0) + 0.75 * pow(1.0 - min(1.0, abs(b) * 2.2), 6.0);
}
vec3 photo(int i, vec2 uv, vec2 dx, vec2 dy) {
  if (i == 0) return textureGrad(uPhotos[0], uv, dx, dy).rgb;
  if (i == 1) return textureGrad(uPhotos[1], uv, dx, dy).rgb;
  if (i == 2) return textureGrad(uPhotos[2], uv, dx, dy).rgb;
  if (i == 3) return textureGrad(uPhotos[3], uv, dx, dy).rgb;
  if (i == 4) return textureGrad(uPhotos[4], uv, dx, dy).rgb;
  return textureGrad(uPhotos[5], uv, dx, dy).rgb;
}
// Ánh đèn rơi xuống chỗ này: đèn đỏ là một chụp nhỏ phía trên bên phải, đèn trắng là hai ống dài trên trần.
vec3 falling(vec2 p) {
  vec2 d = p - uLook - vec2(0.30, -0.10);
  vec3 red = RED * 0.74 / (1.0 + dot(d, d) * 2.2), white = vec3(1.0, 0.99, 0.965) * (1.02 - 0.10 * length(p - uLook));
  return mix(red, white, uLamp);
}
vec3 below(vec2 p, vec2 q, float foot) {
  float wave = net(q), rough = texture(uMist, q * 2.3).g;
  vec3 lamp = falling(p), c = mix(vec3(0.060), vec3(0.022, 0.026, 0.027), uLamp) * (0.9 + 0.3 * rough) * lamp * (0.85 + 1.05 * wave);
  for (int i = 0; i < 6; i++) {
    vec4 at = uPrints[i];
    vec2 k = q - at.xy, half2 = uHalf[i];
    if (dot(k, k) > dot(half2, half2) * 1.35 + 0.02) continue;
    float cs = cos(at.w), sn = sin(at.w);
    k = mat2(cs, -sn, sn, cs) * k;
    float lift = 0.010 + 0.004 * sin(uTime * 0.5 + float(i));
    c *= 1.0 - 0.62 * smoothstep(0.045, -0.02, box(k - vec2(lift, lift * 1.4), half2, 0.004)) * step(0.0, box(k, half2, 0.002));
    float d = box(k, half2, 0.002);
    if (d > foot) continue;
    vec2 inner = half2 - 0.0165, uv = k / inner * vec2(0.5, -0.5) + 0.5, one = vec2(0.5, 0.5) / inner * foot;
    vec3 paper = vec3(0.86, 0.855, 0.83);
    vec3 shot = photo(i, clamp(uv, 0.0, 1.0), vec2(one.x, 0.0), vec2(0.0, one.y));
    float lum = dot(shot, vec3(0.30, 0.59, 0.11));
    // Chỗ tối nổi lên trước, chỗ sáng sau cùng, loang không đều như giấy đang ngấm thuốc.
    float grown = i == 0 ? smoothstep(0.0, 0.5, uGrow * 1.75 - lum * 0.72 - 0.30 * texture(uMist, k * 0.9 + 0.2).b - 0.05) : 1.0;
    vec3 ink = undevelop(shot), mono = vec3(pow(lum, 2.2) * 0.80 + 0.012);
    vec3 face = mix(paper, mix(mono, ink, uLamp), grown);
    face = mix(paper, face, smoothstep(foot * 0.5, -foot * 0.5, box(k, inner, 0.001)));
    // Tờ giấy hơi cong trong nước nên sáng tối nhẹ theo chiều dài.
    float curl = 1.0 + 0.035 * sin(k.x / half2.x * 2.6 + float(i) * 1.7 + uTime * 0.3);
    c = mix(c, face * lamp * curl * (0.97 + 0.12 * wave), smoothstep(foot, -foot, d));
  }
  return c;
}
void main() {
  vec3 ray = sight(vUv);
  float far = -uEye.y / min(ray.y, -1e-4), foot = far * uShade.w;
  vec2 p = (uEye + ray * far).xz;
  float rim = box(p - uTub.xy, uTub.zw, 0.07);
  vec3 c;
  if (rim < 0.0) {
    vec2 s = slope(p) * smoothstep(0.0, -0.05, rim);
    vec3 n = normalize(vec3(-s.x, 1.0, -s.y)), r = reflect(ray, n);
    vec2 q = p + ray.xz / -ray.y * 0.035 + s * 0.16;
    c = below(p, q, foot);
    // Thành bồn khuất sáng, mép nước dâng một gờ mảnh.
    c *= mix(0.25, 1.0, smoothstep(0.0, -0.10, rim));
    vec2 roof = p - uLook + r.xz / max(r.y, 0.1) * 1.9;
    float fresnel = 0.022 + 0.9 * pow(1.0 - max(dot(-ray, n), 0.0), 5.0);
    float glow = exp(-dot(roof - vec2(-0.55, -1.02), roof - vec2(-0.55, -1.02)) * 90.0), tube = exp(-pow((roof.y + 1.02) / 0.05, 2.0)) + exp(-pow((roof.y - 0.98) / 0.05, 2.0));
    c += mix(RED * 20.0 * glow, vec3(1.0, 0.99, 0.95) * tube * mix(7.0, 2.6, uShade.z), uLamp) * fresnel;
    c += falling(p) * 0.5 * smoothstep(-0.006, -0.001, rim) * 0.18;
  } else {
    // Miệng bồn nhựa đen và mặt bàn đá phía ngoài.
    float lip = smoothstep(0.052 + foot, 0.052 - foot, rim), top = exp(-pow((rim - 0.014) / 0.011, 2.0)) + 0.35 * exp(-pow((rim - 0.043) / 0.006, 2.0)), grit = texture(uMist, p * 5.0).r * 0.6 + texture(uMist, p * 13.0).g * 0.4;
    vec3 bench = mix(vec3(0.20), vec3(0.060, 0.060, 0.058), uLamp) * (0.55 + 0.9 * grit) * (1.0 - 0.75 * exp(-max(rim - 0.05, 0.0) * 26.0)), plastic = vec3(0.012) + mix(0.42, 0.10, uLamp) * vec3(top);
    c = mix(bench, plastic, lip) * falling(p);
  }
  vec2 v = vUv - 0.5;
  c *= 1.0 - dot(v, v) * mix(1.15, 0.55, uLamp);
  // Chỗ đặt chữ dìm tối lại.
  float dim = uShade.z > 0.5 ? smoothstep(uShade.x + uShade.y, uShade.x, vUv.y) : smoothstep(uShade.x + uShade.y, uShade.x, vUv.x);
  c *= 1.0 - 0.86 * dim * step(0.001, uShade.y);
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.007, 1.0);
}`;

const BathScene: Make<BathData> = async (canvas, data) => {
  const gl = open(canvas), water = build(gl, FULL, WATER), full = sheet(gl), mist = texture(gl, clouds(), { repeat: true });
  // Tấm đầu phải có ngay; năm tấm sau nạp dần trong lúc ảnh đầu đang hiện.
  const first = await picture(data.photos[0]), photos = data.photos.map((_, i) => (i ? plain(gl, [226, 224, 216]) : texture(gl, first)));
  const ratio = data.photos.map(() => 1.5);
  ratio[0] = first.naturalWidth / first.naturalHeight;
  let dead = false, width = 1, height = 1, tall = false;
  data.photos.slice(1).forEach((src, i) => picture(src).then((image) => {
    if (dead) return;
    texture(gl, image, {}, photos[i + 1]);
    ratio[i + 1] = image.naturalWidth / image.naturalHeight;
  }).catch(() => undefined));

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      tall = width / height < 0.8;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, tilt, time }: Frame) {
      const aspect = width / height, prints = tall ? DOWN : ACROSS, go = ease(p, PAN), wide = tall ? 1.05 : Math.max(1.14 * aspect, 1.62), all = wide / aspect;
      const from: readonly [number, number] = tall ? [0, all / 2 - 1.1] : [0, 0], to: readonly [number, number] = tall ? [0, 5.24 - all / 2] : [3.32 - wide / 2, 0];
      const x = mix(from[0], to[0], go), z = mix(from[1], to[1], go), high = 0.42, deep = all / 2 / Math.tan(high / 2), lean = 0.13 + (1 - enter) * 0.22;
      const eye: Vec3 = [x + tilt.x * 0.05, deep * Math.cos(lean), z + deep * Math.sin(lean) + tilt.y * 0.03], view = sight(eye, [x, 0, z], high, aspect, [0, tall ? 0 : -0.03]);
      // Đèn ống chớp hai nhịp rồi mới sáng hẳn.
      const t = seg(p, LAMP), lamp = t <= 0 ? 0 : t < 0.12 ? 0.75 : t < 0.26 ? 0.05 : t < 0.4 ? 0.9 : t < 0.5 ? 0.2 : mix(0.55, 1, smooth((t - 0.5) * 2));
      data.words()?.style.setProperty("--lamp", lamp.toFixed(3));
      const reading = 1 - ease(p, [PAN[0] - 0.03, PAN[0] + 0.06]);
      gl.disable(gl.DEPTH_TEST);
      gl.disable(gl.BLEND);
      water.use();
      view.set(gl, water);
      photos.forEach((made, i) => {
        gl.activeTexture(gl.TEXTURE0 + i);
        gl.bindTexture(gl.TEXTURE_2D, made);
        const [px, pz, w, turn] = prints[i];
        gl.uniform4f(water.at(`uPrints[${i}]`), px, pz, 0, turn);
        gl.uniform2f(water.at(`uHalf[${i}]`), w / 2, w / 2 / ratio[i] + 0.004);
      });
      gl.uniform1iv(water.at("uPhotos[0]"), [0, 1, 2, 3, 4, 5]);
      bind(gl, water, "uMist", 6, mist);
      gl.uniform4f(water.at("uTub"), ...(tall ? [0, 2.09, 0.6, 3.3] : [1.42, 0, 2.31, 0.553]) as [number, number, number, number]);
      gl.uniform4f(water.at("uShade"), tall ? 0.34 : 0.2, 0.28 * reading, Number(tall), (Math.tan(high / 2) * 2) / canvas.height);
      gl.uniform1f(water.at("uTime"), time);
      gl.uniform1f(water.at("uGrow"), ease(p, GROW));
      gl.uniform1f(water.at("uLamp"), lamp);
      gl.uniform2f(water.at("uLook"), x, z);
      full.draw();
      return true;
    },
    dispose() {
      dead = true;
    },
  };
};

export default BathScene;
