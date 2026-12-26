import { ease, mix } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, sheet, texture, type Program } from "../gl";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import { place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { STUDIO, studio, type Sun } from "../studio";
import { APART, TEAR, TURN_IN } from "./beats";

// Tấm vé giấy dày treo trước nền xanh rêu. Đơn vị là điểm ảnh CSS ở mặt phẳng z = 0, nên chữ HTML in lên giấy đúng cỡ thật.

export type TicketData = {
  /** Hai khối chữ thật: thân vé và cuống vé. Giấy tự to nhỏ theo chữ, tiếng nào cũng vừa. */
  parts: () => readonly [main: HTMLElement | null, stub: HTMLElement | null];
};

const FAR = 1500, WALL = 110, LAYERS = 6;

const SHARED = `
${FILMIC}
uniform sampler2D uMist;
`;
const SHAPE = `
uniform vec2 uHalf, uTear;
// Âm ở trong lòng giấy: góc bo, hai vết khuyết ở đầu đường xé và hàng lỗ răng cưa dọc theo đó.
float shape(vec2 p) {
  vec2 q = abs(p) - uHalf + 13.0;
  float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 13.0, along = dot(p, uTear.yx), away = dot(uHalf, abs(uTear)) - dot(p, uTear), reach = dot(uHalf, abs(uTear.yx));
  float notch = length(vec2(away, abs(along) - reach)) - 17.0, hole = length(vec2(away, mod(along + 6.0, 12.0) - 6.0)) - 3.1;
  return max(d, max(-notch, -hole));
}`;

const BACK = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${SHARED}
${STUDIO}
void main() {
  vec3 ray = sight(vUv), at = uEye + ray * ((-${WALL.toFixed(1)} - uEye.z) / ray.z), n = vec3(0.0, 0.0, 1.0);
  vec2 p = at.xy * 0.0011;
  float grit = texture(uMist, p * 5.0).g, large = textureLod(uMist, p * 0.35 + 0.2, 1.0).r;
  n = normalize(n + (texture(uMist, p * 3.0).rgb - 0.5) * vec3(0.10, 0.10, 0.0));
  vec3 base = mix(vec3(0.0125, 0.052, 0.041), vec3(0.020, 0.071, 0.055), large) * (0.90 + 0.20 * grit);
  // Vệt nắng xiên qua ô cửa, mép mềm.
  float slant = (at.x * 0.86 + at.y * 0.50) * 0.0015, beam = smoothstep(-0.62, -0.30, slant) * smoothstep(0.66, 0.30, slant), bar = 1.0 - 0.72 * smoothstep(0.050, 0.018, abs(slant - 0.02));
  vec2 v = vUv - 0.5;
  vec3 c = lit(base, n, sunlight(at, n) * mix(0.26, 1.0, beam * bar));
  color = vec4(develop(c * (1.0 - dot(v, v) * 0.7)) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const PAPER_V = `#version 300 es
precision highp float;
layout(location = 0) in vec2 aOn;
uniform mat4 uCamera, uModel;
uniform vec2 uHalf;
uniform float uLift;
out vec3 vAt, vNormal;
out vec2 vOn;
void main() {
  vOn = aOn * (uHalf + 1.5);
  vec4 at = uModel * vec4(vOn, uLift, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * vec3(0.0, 0.0, 1.0);
  gl_Position = uCamera * at;
}`;
const PAPER_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vOn;
out vec4 color;
uniform vec3 uEye;
uniform float uTop, uStub;
${SHARED}
${SHAPE}
${STUDIO}
// Nét khắc mảnh kiểu giấy tờ có giá: nhiều vòng hoa thị lồng nhau, in nhạt sau chữ.
float rosette(vec2 p, float petals, float size) {
  float r = length(p) / size, a = atan(p.y, p.x), sum = 0.0;
  for (int i = 0; i < 3; i++) {
    float wave = r * 13.0 + 1.25 * sin(a * petals + float(i) * 2.094) * smoothstep(0.0, 0.5, r);
    sum += smoothstep(fwidth(wave) * 1.3, 0.0, abs(fract(wave) - 0.5) - 0.035);
  }
  return min(sum, 1.0) * smoothstep(1.0, 0.86, r);
}
void main() {
  float d = shape(vOn), a = clamp(0.5 - d / max(fwidth(d), 1e-4), 0.0, 1.0);
  if (a <= 0.0) discard;
  vec2 q = vOn * 0.004;
  float fibre = texture(uMist, q * vec2(3.1, 5.2)).r, fleck = texture(uMist, q * 13.0).g;
  vec3 n = normalize(vNormal + vec3((texture(uMist, q * 7.0).rg - 0.5) * 0.09, 0.0)), stock = vec3(0.835, 0.775, 0.640) * (0.955 + 0.06 * fibre + 0.03 * fleck), base = stock;
  if (uTop > 0.5) {
    vec3 ink = mix(vec3(0.555, 0.145, 0.045), vec3(0.190, 0.033, 0.010), uStub);
    if (uStub > 0.5) base = vec3(0.272, 0.052, 0.017) * (0.93 + 0.10 * fibre);
    vec2 middle = uStub > 0.5 ? vec2(uHalf.x * 0.55, -uHalf.y * 0.62) : vec2(uHalf.x * 0.46, uHalf.y * 0.30);
    float art = rosette(vOn - middle, uStub > 0.5 ? 9.0 : 12.0, uStub > 0.5 ? 210.0 : 250.0) * (uStub > 0.5 ? 0.42 : 0.17);
    // Khung kẻ đôi chạy sát mép.
    vec2 b = abs(vOn) - uHalf;
    float rim = max(b.x, b.y), line = smoothstep(1.1, 0.4, abs(rim + 15.0)) * 0.85 + smoothstep(0.8, 0.2, abs(rim + 19.5)) * 0.7;
    base = mix(base, uStub > 0.5 ? mix(ink, vec3(0.80, 0.70, 0.55), line > 0.1 ? 0.55 : 0.0) : ink, clamp(max(art, line * 0.62), 0.0, 1.0));
    // Mép giấy hơi sờn trắng.
    base = mix(base, stock * 1.04, smoothstep(-2.6, -0.4, d + 1.4 * fleck) * 0.75);
  } else base *= 0.80;
  vec3 ray = normalize(vAt - uEye);
  vec3 c = lit(base, n, sunlight(vAt, n)) + uSunColor * 0.020 * pow(max(dot(reflect(ray, n), uSun), 0.0), 9.0);
  color = vec4((develop(c) + grain(gl_FragCoord.xy) * 0.005) * a, a);
}`;
const PAPER_CAST = `#version 300 es
precision highp float;
in vec2 vOn;
${SHAPE}
void main() { if (shape(vOn) > 0.0) discard; }`;

const TicketScene: Make<TicketData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700;
  const back = build(gl, FULL, BACK), paper = build(gl, PAPER_V, PAPER_F), cast = build(gl, PAPER_V, PAPER_CAST), full = sheet(gl), lamp = studio(gl, small ? 1024 : 2048), mist = texture(gl, clouds(), { repeat: true });
  const quad = mesh(gl, new Float32Array([-1, -1, 1, -1, 1, 1, -1, 1]), new Uint32Array([0, 1, 2, 0, 2, 3]), [2]);

  let width = 1, height = 1;
  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, enter, leave, tilt }: Frame) {
      const [main, stub] = data.parts();
      if (!main || !stub) return false;
      const wide = [main.offsetWidth, stub.offsetWidth], tall = [main.offsetHeight, stub.offsetHeight], row = width / height >= 0.8, bar = 68;
      const come = ease(p, TURN_IN), tear = ease(p, TEAR), apart = ease(p, APART), high = Math.max(tall[0], tall[1]);
      // Màn ngang: cả tấm vé nằm trọn trong khung. Màn dọc: vé dài hơn khung nên máy trôi dần từ thân xuống cuống.
      const fit = row ? Math.min(1, (width * 0.95) / (wide[0] + wide[1] + 46), (height - bar - 44) / high) : Math.min(1, (width * 0.94) / wide[0]);
      const halves: readonly (readonly [number, number])[] = row ? wide.map((w) => [w / 2, high / 2] as const) : wide.map((w, i) => [w / 2, tall[i] / 2] as const);
      const room = height - bar, drift = row ? 0 : mix(room / 2 - 26 - tall[0] * fit, Math.max(tall[1] * fit - room / 2 + 28, (tall[1] * fit) / 2), ease(p, [0.2, 0.82]));
      const sheetAt = times(place([-10 * apart, -bar / 2 + drift - (1 - enter) * 60, 40 - (row ? 150 : 40) * (1 - come)], [mix(0.20, 0.012, come) + tilt.y * 0.025, mix(row ? -0.46 : -0.24, -0.035, come) + tilt.x * 0.045 + leave * 0.12, mix(-0.07, -0.012, come)]), place([0, 0, 0], [0, 0, 0], [fit, fit, fit]));
      // Xé từ một đầu: cuống mở ra quanh đầu kia của hàng lỗ, rồi mới rời hẳn.
      const pivot: Vec3 = row ? [wide[0] / 2 - wide[1] / 2, -high / 2, 0] : [-wide[0] / 2, 0, 0], open3 = -(row ? 0.040 : 0.030) * tear * (1 - (row ? 0.35 : 0.72) * apart);
      const base: readonly Vec3[] = row ? [[-wide[1] / 2, 0, 0], [wide[0] / 2, 0, 0]] : [[0, tall[0] / 2, 0], [0, -tall[1] / 2, 0]];
      const arm: Vec3 = [base[1][0] - pivot[0], base[1][1] - pivot[1], 0];
      const models: readonly Mat4[] = [
        times(sheetAt, place([base[0][0] - (row ? 6 : 0) * apart, base[0][1], 0], [0, 0.03 * apart, 0.006 * tear])),
        times(sheetAt, times(place([pivot[0] + (row ? 26 : 4) * apart, pivot[1] - (row ? 4 : 22) * apart, (row ? 52 : 12) * apart], [row ? 0 : -0.03 * apart, row ? -0.10 * apart : 0, open3]), place(arm))),
      ];
      const view = sight([0, 0, FAR], [0, 0, 0], 2 * Math.atan(height / 2 / FAR), width / height, [0, 0], 200, 4000), reach = Math.max(width, height) * 0.62 + 120;
      const sun: Sun = { toward: [-0.52, 0.72, 1], middle: [0, 0, 0], half: reach, deep: reach * 3, wide: 0.05, color: [1.62, 1.36, 1.02], sky: [0.34, 0.36, 0.38], bounce: [0.24, 0.24, 0.20] };

      const show = (program: Program, i: number) => {
        gl.uniformMatrix4fv(program.at("uModel"), false, models[i]);
        gl.uniform2f(program.at("uHalf"), ...(halves[i] as [number, number]));
        gl.uniform2f(program.at("uTear"), row ? (i ? -1 : 1) : 0, row ? 0 : i ? 1 : -1);
      };
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.BLEND);
      lamp.cast(sun, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        gl.uniform1f(cast.at("uLift"), 0);
        for (const i of [0, 1]) {
          show(cast, i);
          quad.draw(0, 6);
        }
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        lamp.light(program, 5);
      };
      gl.disable(gl.DEPTH_TEST);
      share(back);
      full.draw();
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      share(paper);
      for (const i of [0, 1]) {
        show(paper, i);
        gl.uniform1f(paper.at("uStub"), i);
        for (let layer = 0; layer < LAYERS; layer += 1) {
          gl.uniform1f(paper.at("uLift"), layer * 0.75);
          gl.uniform1f(paper.at("uTop"), layer === LAYERS - 1 ? 1 : 0);
          quad.draw(0, 6);
        }
      }
      gl.disable(gl.BLEND);

      const lift = LAYERS * 0.75;
      [main, stub].forEach((element, i) => {
        const m = models[i], [hw, hh] = halves[i], point = (x: number, y: number, z: number, one: number): Vec3 => [m[0] * x + m[4] * y + m[8] * z + m[12] * one, m[1] * x + m[5] * y + m[9] * z + m[13] * one, m[2] * x + m[6] * y + m[10] * z + m[14] * one];
        printOn(element, view.matrix, point(-hw, hh, lift, 1), point(1, 0, 0, 0), point(0, -1, 0, 0), width, height);
      });
      return false;
    },
    dispose() {
      for (const element of data.parts()) element?.removeAttribute("style");
    },
  };
};

export default TicketScene;
