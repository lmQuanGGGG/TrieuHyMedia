import { bind, build, FILMIC, FULL, open, sheet, texture } from "../gl";
import { branches } from "../leaves";
import { clouds } from "../noise";
import type { Frame, Make } from "../stage";

// Nắng qua cửa sổ rơi trên mặt giấy: đọc từ đầu tới cuối trang thì mặt trời đi từ sáng sang chiều.

const PAPER = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
uniform sampler2D uMist, uLeaves;
uniform vec2 uRoom;
uniform float uGo, uTime;
${FILMIC}
// Một dãy ô kính: 1 trong ô, 0 trên nan cửa.
float panes(float x, float size, float count, float soft) {
  float at = x / size + count * 0.5, inside = smoothstep(0.0, soft, at) * smoothstep(count, count - soft, at), bar = abs(fract(at) - 0.5) * 2.0;
  return inside * smoothstep(1.0 - 0.055, 1.0 - 0.055 - soft * 2.0, bar);
}
void main() {
  vec2 p = (vUv - 0.5) * uRoom;
  float lean = mix(0.62, -0.62, uGo), soft = 0.05 + 0.05 * (0.5 - p.y);
  vec2 w = vec2(p.x + p.y * lean - mix(-0.34, 0.34, uGo) * uRoom.x, p.y + 0.06), sway = vec2(sin(uTime * 0.5), cos(uTime * 0.37)) * 0.008;
  float light = panes(w.x, 0.34, 3.0, soft) * panes(w.y, 0.40, 3.0, soft);
  float where = smoothstep(0.36, 0.62, textureLod(uMist, w * 0.23 + 0.2, 2.0).r + 0.22 * w.y);
  light *= 1.0 - 0.8 * clamp(where * (textureLod(uLeaves, w * 0.62 + sway, 2.4).r + 0.7 * textureLod(uLeaves, w.yx * 0.44 + 0.3 - sway * 1.7, 3.3).r), 0.0, 1.0);
  float fibre = texture(uMist, p * vec2(5.0, 9.0)).g * 0.6 + texture(uMist, p.yx * 13.0).b * 0.4 - 0.5;
  vec3 shade = mix(vec3(0.876, 0.892, 0.884), vec3(0.892, 0.878, 0.858), uGo), sun = mix(vec3(0.984, 0.980, 0.950), vec3(0.992, 0.944, 0.862), uGo);
  color = vec4(mix(shade, sun, light) + fibre * 0.014 + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const SunlitScene: Make<null> = async (canvas) => {
  const gl = open(canvas), paper = build(gl, FULL, PAPER), full = sheet(gl), mist = texture(gl, clouds(), { repeat: true }), leaves = texture(gl, branches(), { repeat: true });
  let aspect = 1;
  return {
    resize(width, height) {
      aspect = width / height;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, time }: Frame) {
      paper.use();
      gl.uniform2f(paper.at("uRoom"), aspect, 1);
      gl.uniform1f(paper.at("uGo"), p);
      gl.uniform1f(paper.at("uTime"), time);
      bind(gl, paper, "uMist", 0, mist);
      bind(gl, paper, "uLeaves", 1, leaves);
      full.draw();
      return true;
    },
    dispose() {},
  };
};

export default SunlitScene;
