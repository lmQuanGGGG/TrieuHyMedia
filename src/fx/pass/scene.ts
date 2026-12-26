import { clamp01 } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, sheet, texture, type Program } from "../gl";
import { clouds } from "../noise";
import { printOn } from "../print";
import { sight, SIGHT } from "../sight";
import { slab, type Slab } from "../slab";
import { place, times, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { CAST, STUDIO, studio, type Sun } from "../studio";

// Thẻ đoàn phim treo bằng dây đeo, đung đưa thật theo tay cuộn và con trỏ: một con lắc cho dây, một con lắc nhỏ cho tấm thẻ, một lò xo xoay.
// Đơn vị là điểm ảnh CSS, tường ở sau lưng. Mặt thẻ là HTML in lên.

export type PassData = {
  /** Mặt thẻ, và chỗ trống trên trang để treo thẻ vào giữa. */
  parts: () => readonly [card: HTMLElement | null, spot: HTMLElement | null];
  /** Chữ dệt trên dây đeo. */
  strap: string;
};

const FAR = 1600, WALL = 74, RIM = 13, CLIP = 40, STRAP = 26;

const WALL_F = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${SIGHT}
${FILMIC}
uniform sampler2D uMist;
uniform vec3 uSpot;
${STUDIO}
void main() {
  vec3 ray = sight(vUv), at = uEye + ray * ((-${WALL.toFixed(1)} - uEye.z) / ray.z);
  vec2 q = at.xy * 0.0012;
  float grit = texture(uMist, mat2(0.80, 0.60, -0.60, 0.80) * q * 2.6).g, large = textureLod(uMist, q * 0.4, 1.0).r;
  vec3 n = normalize(vec3((texture(uMist, q * 1.9).rg - 0.5) * 0.12, 1.0)), base = mix(vec3(0.0170, 0.0440, 0.0365), vec3(0.0240, 0.0580, 0.0480), large) * (0.90 + 0.20 * grit);
  // Vòng sáng của ngọn đèn phim trường, mép mềm, hơi méo vì rọi xiên.
  vec2 s = (at.xy - uSpot.xy) / uSpot.z;
  float round1 = length(vec2(s.x * 0.98 + s.y * 0.10, s.y * 0.84)), spot = smoothstep(1.06, 0.80, round1) * mix(0.78, 1.0, smoothstep(0.9, 0.0, round1));
  color = vec4(develop(lit(base, n, sunlight(at, n) * spot) * 1.0) + grain(gl_FragCoord.xy) * 0.007, 1.0);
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
uniform vec3 uEye;
uniform vec2 uCard, uRope;
${FILMIC}
uniform sampler2D uMist, uWeave;
${STUDIO}
void main() {
  vec3 n = normalize(vNormal), ray = normalize(vAt - uEye), r = reflect(ray, n), c;
  float sun = sunlight(vAt, n), glint = max(dot(r, uSun), 0.0);
  if (vKind < 0.5) {
    // Vỏ nhựa ép quanh thẻ: trong, hơi xanh, mép bắt sáng; khe luồn móc ở trên.
    vec2 p = (vOn - 0.5) * uCard;
    vec2 e = vec2(max(abs(p.x) - 24.0, 0.0), p.y - uCard.y * 0.5 + 21.0);
    float hole = length(e) - 5.5, rim = max(abs(p.x) - uCard.x * 0.5, abs(p.y) - uCard.y * 0.5);
    vec3 base = mix(vec3(0.30, 0.37, 0.355), vec3(0.62, 0.66, 0.63), smoothstep(-5.0, -0.5, rim));
    base = mix(base, vec3(0.006, 0.020, 0.016), smoothstep(0.6, -0.6, hole));
    c = lit(base, n, sun) + uSunColor * (0.30 * pow(glint, 60.0) + 0.05 * pow(glint, 8.0)) * sun + vec3(0.020, 0.026, 0.025);
    c += smoothstep(1.4, 0.3, abs(hole - 1.0)) * 0.10 * sun;
  } else if (vKind < 1.5) {
    // Dây dệt: sợi chéo nhỏ, hai mép viền, chữ dệt chạy dọc.
    vec2 p = vec2((vOn.x - 0.5) * uRope.x, vOn.y * uRope.y);
    float rib = 0.5 + 0.5 * sin((p.y + abs(p.x) * 0.9) * 2.1), hem = smoothstep(uRope.x * 0.5 - 3.2, uRope.x * 0.5 - 2.2, abs(p.x));
    float mark = texture(uWeave, vec2(fract(p.y / 420.0), 0.5 + p.x / uRope.x * 0.98)).r;
    vec3 base = mix(vec3(0.235, 0.052, 0.018), vec3(0.150, 0.032, 0.012), hem);
    base = mix(base, vec3(0.56, 0.51, 0.42), mark * (1.0 - hem)) * (0.80 + 0.24 * rib);
    n = normalize(n + vec3(sin(p.x * 0.32) * 0.10, (rib - 0.5) * 0.16, 0.0));
    c = lit(base, n, sun);
  } else {
    // Móc kim loại mờ.
    float sky = smoothstep(-0.5, 1.0, r.y * 0.7 + r.z * 0.5), box1 = smoothstep(0.72, 0.96, glint);
    c = vec3(0.60, 0.59, 0.56) * (0.05 + 0.42 * sky * sky + 1.9 * box1 * sun) + lit(vec3(0.05), n, sun);
  }
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

/** Chữ dệt lặp lại dọc dây đeo. */
async function weave(gl: WebGL2RenderingContext, words: string) {
  const face = "condensed 700 40px Archivo, sans-serif", art = document.createElement("canvas");
  await document.fonts.load(face, words);
  art.width = 1024;
  art.height = 64;
  const pen = art.getContext("2d")!;
  pen.fillStyle = "#000";
  pen.fillRect(0, 0, art.width, art.height);
  pen.font = face;
  pen.fillStyle = "#fff";
  pen.textAlign = "center";
  pen.textBaseline = "middle";
  pen.fillText(words, art.width / 2, art.height / 2 + 2, 900);
  return texture(gl, art, { mips: true });
}

const PassScene: Make<PassData> = async (canvas, data) => {
  const gl = open(canvas), small = window.innerWidth < 700, wall = build(gl, FULL, WALL_F), body = build(gl, BODY_V, BODY_F), cast = build(gl, BODY_V, CAST);
  const full = sheet(gl), lamp = studio(gl, small ? 1024 : 2048), mist = texture(gl, clouds(), { repeat: true }), marks = await weave(gl, data.strap);
  let width = 1, height = 1, wide = 0, high = 0, rope = 0, shape: { mesh: ReturnType<typeof mesh>; ends: number[] } | undefined;
  // Con lắc: góc dây, góc thẻ so với dây, góc xoay quanh dây; mỗi cái kèm vận tốc.
  const swing = { a: 0.30, va: 0, b: -0.1, vb: 0, turn: -0.7, vt: 0 };
  let before = -1;

  const rebuild = () => {
    const into: Slab = { data: [], index: [] }, ends: number[] = [];
    slab(into, wide + RIM * 2, high + RIM * 2 + 22, 5, 18, 1.3, 0);
    ends.push(into.index.length);
    slab(into, STRAP, rope, 1.6, 0.7, 0.5, 1, 2);
    ends.push(into.index.length);
    slab(into, 21, CLIP + 6, 8, 6, 2.2, 2);
    ends.push(into.index.length);
    slab(into, 40, 13, 10, 5, 2.4, 2);
    ends.push(into.index.length);
    shape = { mesh: mesh(gl, new Float32Array(into.data), new Uint32Array(into.index), [3, 3, 2, 1]), ends };
  };

  return {
    resize(nextWidth, nextHeight) {
      width = nextWidth;
      height = nextHeight;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ enter, leave, dt, tilt }: Frame) {
      const [card, spot] = data.parts();
      if (!card || !spot) return false;
      const box = canvas.getBoundingClientRect(), hang = spot.getBoundingClientRect();
      const middle: Vec3 = [hang.left + hang.width / 2 - box.left - width / 2, height / 2 - (hang.top + hang.height / 2 - box.top), 0], top: Vec3 = [middle[0], height / 2 + 170, 0];
      const w = card.offsetWidth, h = card.offsetHeight, line = Math.max(80, top[1] - (middle[1] + h / 2 + RIM + 22 + CLIP));
      if (w !== wide || h !== high || Math.abs(line - rope) > 1) {
        [wide, high, rope] = [w, h, line];
        rebuild();
      }
      if (!shape) return false;

      // ---- đung đưa
      const now = enter - leave, push = before < 0 ? 0 : Math.max(-3, Math.min(3, (now - before) / Math.max(dt, 0.004)));
      before = now;
      const steps = Math.max(1, Math.ceil(dt / 0.006)), t = dt / steps, face = tilt.x * 0.34;
      for (let i = 0; i < steps; i += 1) {
        swing.va += (-13 * Math.sin(swing.a) - 0.95 * swing.va + push * 0.62) * t;
        swing.a += swing.va * t;
        swing.vb += (-46 * swing.b - 2.6 * swing.vb - swing.va * 2.4) * t;
        swing.b += swing.vb * t;
        swing.vt += (-15 * (swing.turn - face) - 1.7 * swing.vt + swing.va * 5.5) * t;
        swing.turn += swing.vt * t;
      }
      const restless = Math.abs(swing.a) + Math.abs(swing.va) + Math.abs(swing.b) + Math.abs(swing.vb) + Math.abs(swing.turn - face) + Math.abs(swing.vt) > 0.006;

      const whole = place(top, [0, 0, swing.a]), knot = times(whole, place([0, -rope, 0], [0, swing.turn, swing.b])), lean = Math.asin(Math.min(0.4, 64 / rope));
      const cardAt = times(knot, place([0, -(CLIP - 9) - (high + RIM * 2 + 22) / 2 + 16, 0], [0.012, 0, 0]));
      const strap = (side: number) => times(times(whole, place([0, -rope, 0], [0, side * 0.45, -side * lean])), place([0, rope / 2, side * 1.4]));
      const pieces: readonly (readonly [part: number, model: Mat4])[] = [
        [0, cardAt], [1, strap(1)], [1, strap(-1)],
        [2, times(knot, place([0, -CLIP / 2 + 2, 3]))], [3, times(knot, place([0, 0, 3]))],
      ];
      // Máy quay đứng trước giữa màn hình, nên cuộn thì thẻ lệch khỏi tường như thật.
      const lift = box.top + box.height / 2 - window.innerHeight / 2, view = sight([0, lift, FAR], [0, lift, 0], 2 * Math.atan(height / 2 / FAR), width / height, [0, (lift * 2) / height], 300, 4000);
      const span = Math.max(high * 0.95, 420), sun: Sun = { toward: [-0.50, 0.56, 0.92], middle: [middle[0], middle[1] + 60, -WALL / 2], half: span, deep: span * 3.4, wide: 0.030, color: [2.35, 2.12, 1.72], sky: [0.30, 0.34, 0.35], bounce: [0.16, 0.20, 0.17] };
      const parts = (program: Program) => {
        for (const [part, model] of pieces) {
          const from = part ? shape!.ends[part - 1] : 0;
          gl.uniformMatrix4fv(program.at("uModel"), false, model);
          shape!.mesh.draw(from, shape!.ends[part] - from);
        }
      };
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      lamp.cast(sun, (matrix) => {
        cast.use();
        gl.uniformMatrix4fv(cast.at("uCamera"), false, matrix);
        parts(cast);
      });
      const share = (program: Program) => {
        program.use();
        view.set(gl, program);
        bind(gl, program, "uMist", 2, mist);
        lamp.light(program, 5);
      };
      gl.disable(gl.DEPTH_TEST);
      share(wall);
      gl.uniform3f(wall.at("uSpot"), middle[0] + 26, middle[1] - 26, Math.max(high * 0.80, 330));
      full.draw();
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      share(body);
      bind(gl, body, "uWeave", 3, marks);
      gl.uniform2f(body.at("uCard"), wide + RIM * 2, high + RIM * 2 + 22);
      gl.uniform2f(body.at("uRope"), STRAP, rope);
      parts(body);

      const m = cardAt, point = (x: number, y: number, z: number, one: number): Vec3 => [m[0] * x + m[4] * y + m[8] * z + m[12] * one, m[1] * x + m[5] * y + m[9] * z + m[13] * one, m[2] * x + m[6] * y + m[10] * z + m[14] * one];
      printOn(card, view.matrix, point(-wide / 2, high / 2 - 11, 3, 1), point(1, 0, 0, 0), point(0, -1, 0, 0), width, height);
      card.style.setProperty("--shine", clamp01(0.5 + swing.turn * 1.1 + swing.a * 0.6).toFixed(3));
      return restless;
    },
    dispose() {
      data.parts()[0]?.removeAttribute("style");
    },
  };
};

export default PassScene;
