import { bind, type Program } from "./gl";
import { cross, dot, unit, type Mat4, type Vec3 } from "./space";

// Nguồn sáng chính có bóng đổ thật: vẽ cảnh một lần từ phía đèn để biết chỗ nào bị che, rồi mỗi điểm ảnh tự hỏi lại.
// Vật càng nằm sát mặt bàn thì bóng càng gọn, càng nhấc cao thì bóng càng nhoè.

export type Sun = {
  /** Hướng từ mặt bàn tới đèn. */
  toward: Vec3;
  /** Vùng có bóng: tâm, nửa bề rộng và chiều sâu, theo đơn vị của cảnh. */
  middle: Vec3;
  half: number;
  deep: number;
  /** Đèn to chừng nào: 0.03 là nắng, 0.2 là ô cửa sổ. */
  wide: number;
  color: Vec3;
  /** Ánh sáng nền từ trên xuống và ánh hắt từ dưới lên. */
  sky: Vec3;
  bounce: Vec3;
};

export const STUDIO = `
uniform highp sampler2DShadow uShadow;
uniform highp sampler2D uShadowDepth;
uniform mat4 uSunView;
uniform vec3 uSun, uSunColor, uSky, uBounce, uSpread;
vec2 disk(int i, float count, float turn) {
  float a = float(i) * 2.39996 + turn;
  return vec2(cos(a), sin(a)) * sqrt((float(i) + 0.5) / count);
}
float sunlight(vec3 at, vec3 n) {
  float side = dot(n, uSun);
  if (side <= 0.0) return 0.0;
  vec3 s = (uSunView * vec4(at + n * uSpread.z, 1.0)).xyz * 0.5 + 0.5;
  if (any(lessThan(s, vec3(0.0))) || any(greaterThan(s, vec3(1.0)))) return 1.0;
  float turn = 6.28318 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))), sum = 0.0, count = 0.0;
  for (int i = 0; i < 8; i++) {
    float d = textureLod(uShadowDepth, s.xy + disk(i, 8.0, turn) * uSpread.x, 0.0).r;
    if (d < s.z - 0.0006) { sum += d; count += 1.0; }
  }
  if (count < 0.5) return 1.0;
  float soft = clamp((s.z - sum / count) * uSpread.y, 0.0012, uSpread.x), open = 0.0;
  for (int i = 0; i < 14; i++) open += texture(uShadow, vec3(s.xy + disk(i, 14.0, turn) * soft, s.z - 0.0006));
  return open / 14.0;
}
// Màu một mặt giấy, vải, gỗ mờ dưới nắng (đã có bóng) và ánh sáng nền.
vec3 lit(vec3 base, vec3 n, float sun) {
  return base * (uSunColor * max(dot(n, uSun), 0.0) * sun + mix(uBounce, uSky, n.y * 0.5 + 0.5));
}`;

/** Bộ đèn của một cảnh. `cast` vẽ lại bản đồ bóng, `light` gắn đèn vào shader (dùng hai ô ảnh từ `slot`). */
export function studio(gl: WebGL2RenderingContext, size = 1536) {
  const map = gl.createTexture(), frame = gl.createFramebuffer(), raw = gl.createSampler();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, map);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, size, size);
  for (const [name, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE]] as const) gl.texParameteri(gl.TEXTURE_2D, name, value);
  for (const [name, value] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.NONE]] as const) gl.samplerParameteri(raw, name, value);
  gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, map, 0);
  gl.drawBuffers([gl.NONE]);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  let view: Mat4 = new Float32Array(16), now: Sun | undefined;

  return {
    cast(sun: Sun, paint: (view: Mat4) => void) {
      const back = unit(sun.toward), right = unit(cross([0, 1, 0.001], back)), top = cross(back, right), k = 1 / sun.half, d = 2 / sun.deep;
      view = new Float32Array([right[0] * k, top[0] * k, -back[0] * d, 0, right[1] * k, top[1] * k, -back[1] * d, 0, right[2] * k, top[2] * k, -back[2] * d, 0, -dot(right, sun.middle) * k, -dot(top, sun.middle) * k, dot(back, sun.middle) * d, 1]);
      now = sun;
      gl.activeTexture(gl.TEXTURE0);
      gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
      gl.viewport(0, 0, size, size);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      paint(view);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, gl.canvas.width, gl.canvas.height);
    },
    light(program: Program, slot: number) {
      if (!now) return;
      bind(gl, program, "uShadow", slot, map);
      bind(gl, program, "uShadowDepth", slot + 1, map);
      gl.bindSampler(slot, null);
      gl.bindSampler(slot + 1, raw);
      gl.uniformMatrix4fv(program.at("uSunView"), false, view);
      gl.uniform3f(program.at("uSun"), ...unit(now.toward));
      gl.uniform3f(program.at("uSunColor"), ...now.color);
      gl.uniform3f(program.at("uSky"), ...now.sky);
      gl.uniform3f(program.at("uBounce"), ...now.bounce);
      // Bán kính dò vật che, độ nhoè theo khoảng cách, độ nhấc khỏi mặt để không tự che mình.
      gl.uniform3f(program.at("uSpread"), (now.wide * now.deep * 0.16) / now.half, (now.wide * now.deep * 0.5) / now.half, now.half * 0.0035);
    },
  };
}

/** Shader rỗng cho lượt vẽ từ phía đèn. */
export const CAST = `#version 300 es
precision highp float;
void main() {}`;
