import { ease, mix } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, sheet, texture } from "../gl";
import type { Frame, Make } from "../stage";

// Tấm kính lọc lạnh đang che trước ống kính, được rút ra khỏi khung: chỗ còn kính thì xanh lạnh và bợt, chỗ kính đi qua thì nắng và màu da trở lại.
// Cạnh kính mài vát nên ảnh sau nó bị bẻ cong và tách màu một chút.

type Photo = { src: string; focus: readonly [number, number]; lift: number };

export type FilterData = {
  /** Ảnh ngang và ảnh dọc, kèm chỗ phải giữ trong khung (0..1) và độ mở thêm nắng khi kính đã rút. */
  wide: Photo;
  tall: Photo;
};

const VIEW = `#version 300 es
precision highp float;
in vec2 vUv;
out vec4 color;
${FILMIC}
uniform sampler2D uPhoto;
uniform vec4 uCover;
uniform vec2 uSize, uPane, uHalf, uTurn, uTilt;
uniform float uLift;
vec3 photo(vec2 p) { return undevelop(texture(uPhoto, p / uSize * uCover.zw + uCover.xy).rgb) * uLift; }
float pane(vec2 q) { vec2 b = abs(q) - uHalf + 30.0; return length(max(b, 0.0)) + min(max(b.x, b.y), 0.0) - 30.0; }
void main() {
  vec2 p = vUv * uSize, r = p - uPane, q = vec2(r.x * uTurn.x + r.y * uTurn.y, r.y * uTurn.x - r.x * uTurn.y);
  float d = pane(q);
  vec3 c;
  if (d < 0.0) {
    float deep = -d;
    vec2 g = normalize(vec2(pane(q + vec2(0.5, 0.0)) - pane(q - vec2(0.5, 0.0)), pane(q + vec2(0.0, 0.5)) - pane(q - vec2(0.0, 0.5))) + 1e-6);
    vec2 out1 = vec2(g.x * uTurn.x - g.y * uTurn.y, g.y * uTurn.x + g.x * uTurn.y);
    // Mép vát bẻ ảnh mạnh, lòng kính chỉ xô ảnh đi vài điểm.
    float bevel = smoothstep(17.0, 3.0, deep);
    vec2 off = out1 * bevel * bevel * -46.0 + r * -0.007 + vec2(-5.0, 4.0);
    c = vec3(photo(p + off * 1.10).r, photo(p + off).g, photo(p + off * 0.90).b);
    float grey = dot(c, vec3(0.30, 0.59, 0.11));
    // Lọc lạnh: mất màu ấm, vùng tối ngả xanh, tương phản xẹp xuống.
    c = mix(vec3(grey), c, 0.42) * vec3(0.43, 0.68, 1.04) * 1.05 + vec3(0.010, 0.026, 0.052);
    float across = dot(q, vec2(0.80, 0.60)) / uSize.y + uTilt.x * 0.10 + uPane.x / uSize.x * 0.9;
    float streak = smoothstep(0.10, 0.02, abs(fract(across * 0.55) - 0.34)) * 0.6 + smoothstep(0.022, 0.006, abs(fract(across * 0.55) - 0.49)) * 0.5;
    c += vec3(0.62, 0.80, 1.0) * streak * 0.045;
    // Cạnh mài: một vạch sáng ngoài cùng, rồi dải kính dày ngả lục.
    vec2 light = normalize(vec2(-0.55, 0.83));
    float lit = 0.5 + 0.5 * dot(out1, light);
    c = mix(c, c * vec3(0.42, 0.72, 0.70), bevel * 0.72);
    c += vec3(0.70, 0.95, 0.98) * (smoothstep(1.9, 0.5, abs(deep - 1.7)) * mix(0.18, 1.05, lit) + smoothstep(2.2, 0.4, abs(deep - 16.0)) * mix(0.05, 0.30, 1.0 - lit));
  } else c = photo(p) * (1.0 - 0.30 * exp(-d / 26.0));
  // Vạch mép kính ở ngay ngoài: răng cưa thì mềm lại.
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.007, 1.0);
}`;

const FilterScene: Make<FilterData> = async (canvas, data) => {
  const gl = open(canvas), view = build(gl, FULL, VIEW), full = sheet(gl);
  let width = 1, height = 1, side: "wide" | "tall" | "" = "", ratio = 1, photo: WebGLTexture | undefined;
  const need = () => (width / height < 0.8 ? "tall" : "wide");
  const load = async (which: "wide" | "tall") => {
    side = which;
    const image = await picture(data[which].src);
    if (side !== which) return;
    ratio = image.naturalWidth / image.naturalHeight;
    photo = texture(gl, image, { mips: true }, photo);
  };
  await load(window.innerWidth < window.innerHeight * 0.8 ? "tall" : "wide");

  return {
    resize(nextWidth, nextHeight, target) {
      width = nextWidth;
      height = nextHeight;
      gl.viewport(0, 0, target.width, target.height);
      if (need() !== side) void load(need());
    },
    draw({ p, enter, tilt }: Frame) {
      if (!photo) return true;
      const away = ease(p, [0.10, 0.86]), upright = need() === "tall", angle = mix(-0.055, 0.17, away) + tilt.x * 0.008;
      // Phủ kín khung, giữ người trong ảnh ở lại.
      const { focus: [fx, fy], lift } = data[need()], shape = width / height, w = Math.min(1, shape / ratio), h = Math.min(1, ratio / shape);
      view.use();
      bind(gl, view, "uPhoto", 0, photo);
      gl.uniform4f(view.at("uCover"), (1 - w) * fx, (1 - h) * (1 - fy), w, h);
      gl.uniform2f(view.at("uSize"), width, height);
      gl.uniform2f(view.at("uHalf"), upright ? width * 0.62 : width * 0.44, upright ? height * 0.40 : height * 0.68);
      gl.uniform2f(view.at("uPane"), width * mix(upright ? 0.72 : 0.80, upright ? 1.80 : 1.62, away) + (1 - enter) * width * 0.05, height * mix(0.53, 0.60, away));
      gl.uniform2f(view.at("uTurn"), Math.cos(angle), Math.sin(angle));
      gl.uniform2f(view.at("uTilt"), tilt.x, tilt.y);
      gl.uniform1f(view.at("uLift"), lift);
      gl.disable(gl.DEPTH_TEST);
      full.draw();
      return side !== need();
    },
    dispose() {},
  };
};

export default FilterScene;
