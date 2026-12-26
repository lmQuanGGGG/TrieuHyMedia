import { ease, mix } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, sheet, texture, type Program } from "../gl";
import { lathe } from "../lathe";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import { slab, type Slab } from "../slab";
import { place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";

// Quạt màu: sáu thanh giấy cứng xâu chung một chốt đồng, cuộn tới đâu xoè tới đó. Đơn vị là điểm ảnh CSS trên mặt bàn (z = 0),
// chữ trên từng thanh là HTML thật in lên.

export type FanData = {
  /** Màu của từng thanh, "#rrggbb", từ trên xuống. */
  colors: readonly string[];
  /** Khối chữ của từng thanh. */
  prints: () => readonly (HTMLElement | null)[];
};

const FAR = 1500, THICK = 7;

const TABLE = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${FILMIC}
uniform sampler2D uMist;
${STUDIO}
void main() {
  vec3 ray = sight(vUv), at = uEye + ray * (-uEye.z / ray.z);
  vec2 q = at.xy * 0.0016;
  float grit = texture(uMist, mat2(0.80, 0.60, -0.60, 0.80) * q * 2.2).g, large = textureLod(uMist, q * 0.3, 2.0).r;
  vec3 n = normalize(vec3((texture(uMist, q * 1.7).rg - 0.5) * 0.07, 1.0)), base = vec3(0.655, 0.688, 0.640) * (0.95 + 0.05 * grit + 0.07 * large);
  // Bóng khung cửa sổ, mép rất mềm.
  float slant = (at.x * 0.80 + at.y * 0.60) * 0.0013, sill = 1.0 - 0.20 * smoothstep(0.10, 0.02, abs(slant + 0.30)) - 0.20 * smoothstep(0.10, 0.02, abs(slant - 0.46));
  vec2 v = vUv - 0.5;
  color = vec4(develop(lit(base, n, sunlight(at, n) * sill) * (1.0 - 0.28 * dot(v, v))) + grain(gl_FragCoord.xy) * 0.005, 1.0);
}`;

const BODY_V = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aAt;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aOn;
layout(location = 3) in float aKind;
uniform mat4 uCamera, uModel;
out vec3 vAt, vNormal;
out vec2 vOn;
flat out float vKind;
void main() {
  vec4 at = uModel * vec4(aAt, 1.0);
  vAt = at.xyz;
  vNormal = mat3(uModel) * aNormal;
  vOn = aOn;
  vKind = aKind;
  gl_Position = uCamera * at;
}`;
const BODY_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vOn;
flat in float vKind;
out vec4 color;
uniform vec3 uEye, uTint;
uniform vec2 uSizeOf;
${FILMIC}
uniform sampler2D uMist;
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), c;
  if (vKind > 0.5) {
    // Chốt đồng: phản chiếu gian phòng sáng phía trên, tối phía chân trời.
    vec3 r = reflect(ray, n);
    float sky = smoothstep(-0.1, 0.9, r.z), window1 = smoothstep(0.80, 0.97, dot(r, uSun));
    c = vec3(0.62, 0.40, 0.17) * (0.10 + 0.75 * sky * sky + 2.4 * window1) + 0.03;
  } else {
    vec2 p = (vOn - 0.5) * uSizeOf, q = p * 0.0052;
    float fibre = texture(uMist, q * vec2(1.6, 4.4)).r, fleck = texture(uMist, q * 9.0).g, top = smoothstep(0.55, 0.9, n.z);
    n = normalize(n + vec3((texture(uMist, q * 5.0).rg - 0.5) * 0.05, 0.0));
    // Mặt phủ màu, thành và mép là lõi giấy trắng.
    vec2 b = abs(p) - uSizeOf * 0.5;
    float rim = smoothstep(-2.6, -0.9, max(b.x, b.y) + fleck * 0.35);
    vec3 core = vec3(0.80, 0.78, 0.71), base = mix(core, undevelop(uTint) * 0.80 * (0.95 + 0.07 * fibre + 0.02 * fleck), top * (1.0 - rim * 0.8));
    c = lit(base, n, sunlight(vAt, n)) + uSunColor * 0.012 * pow(max(dot(reflect(ray, n), uSun), 0.0), 7.0);
  }
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.005, 1.0);
}`;

const FanScene: Make<FanData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700, table = build(gl, FULL, TABLE), body = build(gl, BODY_V, BODY_F), cast = build(gl, BODY_V, CAST);
  const full = sheet(gl), lamp = studio(gl, small ? 1024 : 2048), mist = texture(gl, clouds(), { repeat: true });
  const tints = data.colors.map((hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255) as unknown as Vec3), many = tints.length;
  const strip: Slab = { data: [], index: [] }, post: Slab = { data: [], index: [] };
  let long = 1, tall = 1, width = 1, height = 1, card = mesh(gl, new Float32Array(9), new Uint32Array(3), [3, 3, 2, 1]);
  lathe(post, [[21, 0, 1], [21, 5, 1], [17, 9.5, 1], [9, 12.4, 1], [0, 13.2, 1]], 48, true);
  // Khối tiện quay quanh trục y; dựng đứng lên để đầu chốt nhìn về người xem.
  for (let i = 0; i < post.data.length; i += 9) for (const at of [0, 3]) [post.data[i + at + 1], post.data[i + at + 2]] = [-post.data[i + at + 2], post.data[i + at + 1]];
  const pin = mesh(gl, new Float32Array(post.data), new Uint32Array(post.index), [3, 3, 2, 1]);

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      gl.viewport(0, 0, canvas.width, canvas.height);
      const upright = width / height < 0.8;
      // Màn dọc: chốt nằm rất xa ngoài mép trái, các thanh gần song song nên chữ đầu thanh không bị thanh dưới che.
      long = upright ? Math.max(1180, width * 2.6) : width * 0.90 + 60;
      tall = upright ? Math.min(Math.max(118, width * 0.2), (height - 120) / 6.1) : Math.min(170, (height - 84) / 5.95);
      strip.data.length = strip.index.length = 0;
      slab(strip, long, tall, THICK, 12, 1.6, 0);
      card = mesh(gl, new Float32Array(strip.data), new Uint32Array(strip.index), [3, 3, 2, 1]);
    },
    draw({ p, enter, leave, tilt }: Frame) {
      const upright = width / height < 0.8, opened = ease(p, [0.04, 0.8]), hold = 46, reach = long - hold;
      // Khe hở ở đầu xa vừa đúng bề cao một thanh, nên xoè hết là thấy trọn sáu màu.
      const gap = (tall * (upright ? 0.99 : 0.93)) / (reach * 0.93), pivot: Vec3 = [upright ? width / 2 + 14 - reach : -width / 2 + 58, -30 * (1 - enter), 0];
      const view = sight([tilt.x * 40, -70 - tilt.y * 30, FAR], [0, -8, 0], 2 * Math.atan(height / 2 / FAR), width / height, [0, 0], 300, 4000);
      const span = Math.max(width, height) * 0.62 + 160, sun: Sun = { toward: [-0.46, 0.66, 0.92], middle: [0, 0, 0], half: span, deep: span * 3, wide: 0.055, color: [1.42, 1.28, 1.06], sky: [0.36, 0.385, 0.40], bounce: [0.27, 0.27, 0.235] };
      const models = tints.map((_, i): Mat4 => {
        // Mở từ thanh trên cùng: thanh dưới bị kéo theo, có độ trễ như quạt giấy thật.
        const order = i / (many - 1), late = ease(opened, [order * 0.12, 0.88 + order * 0.12]), rest = (0.5 - order) * 0.022, angle = mix(rest, ((many - 1) / 2 - i) * gap, late) + 0.03 * Math.sin(late * Math.PI) - leave * 0.02;
        return times(place([pivot[0], pivot[1], THICK / 2 + 1 + i * (THICK + 0.6)], [0, 0, angle]), place([long / 2 - hold, 0, 0], [0, 0.0012 * (many - i), 0]));
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        lamp.light(program, 5);
      };
      const parts = (program: Program) => {
        gl.uniform2f(program.at("uSizeOf"), long, tall);
        models.forEach((model, i) => {
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          gl.uniform3f(program.at("uTint"), ...tints[i]);
          card.draw(0, strip.index.length);
        });
        if (upright) return;
        gl.uniformMatrix4fv(program.at("uModel"), false, place([pivot[0], pivot[1], many * (THICK + 0.6)]));
        pin.draw(0, post.index.length);
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      lamp.cast(sun, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        parts(cast);
      });
      gl.disable(gl.DEPTH_TEST);
      share(table);
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(body);
      parts(body);

      data.prints().forEach((element, i) => {
        if (!element) return;
        const m = models[i], left = long / 2 - element.offsetWidth - (upright ? 32 : 26), point = (x: number, y: number, z: number, one: number): Vec3 => [m[0] * x + m[4] * y + m[8] * z + m[12] * one, m[1] * x + m[5] * y + m[9] * z + m[13] * one, m[2] * x + m[6] * y + m[10] * z + m[14] * one];
        printOn(element, view.matrix, point(left, tall / 2, THICK / 2 + 0.4, 1), point(1, 0, 0, 0), point(0, -1, 0, 0), width, height);
        // Thanh còn nằm dưới thanh khác thì chữ của nó cũng bị che.
        const over = i === many - 1 ? 1 : ease(opened, [0.62 + 0.04 * i, 0.86 + 0.02 * i]);
        element.style.opacity = over.toFixed(3);
      });
    },
    dispose() {
      for (const element of data.prints()) element?.removeAttribute("style");
    },
  };
};

export default FanScene;
