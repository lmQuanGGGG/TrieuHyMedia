import { clamp01, ease, mix, seg, smooth, track } from "../ease";
import { bind, build, FILMIC, FULL, open, picture, plain, sheet, texture } from "../gl";
import type { Frame, Make } from "../stage";
import { strip } from "../strip";

// Máy quay mở cảnh, dựng bằng Blender thành một dãy khung hình: máy nằm trên bàn gỗ trong nắng chiều, ta vòng ra trước mặt nó,
// tiến sát vào ống kính, lá khẩu mở ra tấm ảnh thật đang nằm ngay phía sau, rồi tấm ảnh thu về khung của nó trên trang giấy.
// Biết vòng trước ống kính ở đâu trong từng khung nên hai khung kề nhau được nắn cho khớp rồi mới trộn: cuộn chậm mấy cũng trôi, không nhảy từng khung.

export type CameraData = {
  folder: string;
  /** Ảnh hiện ra sau lá khẩu, và điểm phải giữ trong khung khi cắt (0..1, gốc trên trái). */
  photo: string;
  hold: readonly [number, number];
  /** Khung ảnh lúc cuối nằm ở đâu, tính theo phần của màn hình: trái, trên, rộng, cao. */
  frame: (width: number, height: number) => readonly [number, number, number, number];
  paper: readonly [number, number, number];
};

/** Vòng trước và lỗ khẩu độ của một khung: tâm (gốc trên trái), bán kính vòng, bán kính lỗ, đều theo bề ngang khung. */
type Ring = readonly [x: number, y: number, ring: number, hole: number];
/** `beats`: hết đoạn đứng yên lúc đầu, máy đã quay mặt lại, bắt đầu tiến vào, tới sát lá khẩu, lá khẩu mở hết. `rest`: hai chỗ máy gần như đứng yên có thêm một tấm dựng lớn. */
type Film = { wide: number; tall: number; beats: readonly [number, number, number, number, number]; ring: readonly Ring[]; rest?: readonly { at: number; file: string }[] };

const VIEW = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uOne, uTwo, uRest, uPhoto;
uniform vec4 uCrop;            // phần khung phim đang thấy: trái, trên, rộng, cao
uniform vec4 uRing;            // vòng trước lúc này: tâm, bán kính; w: rộng chia cao của khung phim
uniform vec4 uFitOne, uFitTwo, uFitRest; // tâm vòng trước của khung đó, tỉ lệ ở lòng ống, tỉ lệ ở vành
uniform vec2 uTexel, uSize, uCover, uHold;
uniform vec4 uBox;             // khung của tấm ảnh: trái, dưới, rộng, cao
uniform vec3 uPaper;
uniform float uMix, uCalm, uFilm, uCrisp, uBlur, uZoom, uRound, uLit, uLeft, uCorner, uUpright;
out vec4 color;
${FILMIC}
vec4 film(sampler2D frame, vec4 fit, vec2 at) {
  vec2 away = at - uRing.xy;
  float far = length(away * vec2(1.0, 1.0 / uRing.w)) / uRing.z;
  vec2 uv = fit.xy + away * mix(fit.z, fit.w, smoothstep(0.35, 0.95, far));
  vec4 c = texture(frame, uv), l = texture(frame, uv - vec2(uTexel.x, 0.0)), r = texture(frame, uv + vec2(uTexel.x, 0.0)), t = texture(frame, uv - vec2(0.0, uTexel.y)), b = texture(frame, uv + vec2(0.0, uTexel.y));
  // Màn hình nét hơn khung phim thì gọt lại cạnh cho sắc; sát mép lỗ khẩu độ thì thôi, kẻo có viền.
  float solid = step(0.995, min(min(c.a, min(l.a, r.a)), min(t.a, b.a)));
  vec3 lift = c.rgb - 0.25 * (l.rgb + r.rgb + t.rgb + b.rgb);
  c.rgb = max(c.rgb + clamp(lift * uCrisp * solid, -0.06, 0.06), 0.0);
  return c;
}
vec3 print(vec2 uv) {
  if (uBlur < 0.0004) return texture(uPhoto, uv).rgb;
  vec3 sum = vec3(0.0);
  float level = max(0.0, log2(uBlur * float(textureSize(uPhoto, 0).x) * 0.42));
  for (int i = 0; i < 14; i++) {
    float turn = float(i) * 2.39996, away = sqrt((float(i) + 0.5) / 14.0) * uBlur;
    sum += textureLod(uPhoto, uv + vec2(cos(turn), sin(turn) * 1.6) * away, level).rgb;
  }
  return sum / 14.0;
}
void main() {
  vec2 at = (vUv - uBox.xy) / uBox.zw, uv = uHold * (1.0 - uCover) + at * uCover;
  vec3 c = print((uv - 0.5) / uZoom + 0.5) * uLit;
  if (uFilm > 0.5) {
    vec2 q = uCrop.xy + vec2(vUv.x, 1.0 - vUv.y) * uCrop.zw;
    vec4 shot = film(uOne, uFitOne, q);
    if (uMix > 0.002) shot = mix(shot, film(uTwo, uFitTwo, q), uMix);
    if (uCalm > 0.002) shot = mix(shot, film(uRest, uFitRest, q), uCalm);
    // Nửa để chữ thì dịu xuống.
    float side = uUpright > 0.5 ? smoothstep(0.34, 0.98, vUv.y) : 1.0 - smoothstep(0.06, 0.6, vUv.x);
    float nook = uUpright > 0.5 ? 1.0 - smoothstep(0.02, 0.42, vUv.y) : (1.0 - smoothstep(0.02, 0.62, vUv.y)) * (1.0 - smoothstep(0.1, 0.46, vUv.x));
    shot.rgb *= (1.0 - side * uLeft) * (1.0 - nook * uCorner);
    c = shot.rgb + c * (1.0 - shot.a);
  }
  vec2 half_ = uBox.zw * uSize * 0.5, d = abs((vUv - uBox.xy) * uSize - half_) - half_ + uRound;
  float edge = length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - uRound;
  c = mix(c, uPaper, uRound > 0.0 ? smoothstep(-0.75, 0.75, edge) : 0.0);
  color = vec4(c + grain(gl_FragCoord.xy) * 0.012 * uFilm, 1.0);
}`;

// Bụi lơ lửng trong nắng: vài chục hạt rất nhỏ, trôi chậm, chỉ thấy khi bay qua vệt nắng.
const DUST = `#version 300 es
precision highp float;
uniform float uTime, uShow, uDot;
uniform vec4 uCrop;
out float vShine;
void main() {
  vec4 h = fract(sin(float(gl_VertexID) * vec4(12.9898, 78.233, 39.425, 93.989) + 1.7) * vec4(43758.5453, 24634.6345, 51437.123, 17231.77));
  vec2 at = vec2(fract(h.x + uTime * (h.z - 0.38) * 0.011 + 0.012 * sin(uTime * 0.21 + h.w * 6.0)), fract(h.y - uTime * (0.002 + 0.006 * h.w) + 0.01 * sin(uTime * 0.17 + h.z * 6.0)));
  vec2 seen = (at - uCrop.xy) / uCrop.zw;
  float near = step(0.86, h.w), beam = at.y - (0.98 - at.x * 0.78);
  vShine = uShow * exp(-beam * beam * 16.0) * (0.55 + 0.45 * sin(uTime * (0.5 + h.x) + h.y * 20.0)) * mix(0.5, 0.13, near) * smoothstep(0.0, 0.08, at.x) * smoothstep(1.0, 0.92, at.x) * smoothstep(0.0, 0.08, at.y) * smoothstep(1.0, 0.92, at.y);
  gl_Position = vec4(seen.x * 2.0 - 1.0, 1.0 - seen.y * 2.0, 0.0, 1.0);
  gl_PointSize = uDot * mix(1.6 + 2.2 * h.z, 11.0 + 9.0 * h.z, near);
}`;
const MOTE = `#version 300 es
precision highp float;
in float vShine;
out vec4 color;
void main() {
  float d = length(gl_PointCoord - 0.5) * 2.0;
  color = vec4(vec3(1.0, 0.83, 0.62) * vShine * smoothstep(1.0, 0.25, d), 1.0);
}`;

/** Mốc của cả cảnh. Chữ ở LensStage.tsx dùng chung nên luôn khớp hình. */
export const BEATS = { still: 0.075, facing: 0.36, push: 0.47, inside: 0.64, open: 0.81, frame: [0.86, 0.97] } as const;

const CameraScene: Make<CameraData> = async (canvas, data) => {
  const gl = open(canvas, { antialias: false });
  const films = await fetch(`${data.folder}/khung.json`).then((answer) => answer.json() as Promise<{ ngang: Film; doc?: Film }>);
  const upright = window.innerWidth / window.innerHeight < 0.8 && Boolean(films.doc), own = upright && films.doc ? films.doc : films.ngang;
  const [still, facing, push, inside, opened] = own.beats, last = own.ring.length - 1, long = own.wide / own.tall;
  const frames = strip(gl, { file: (index) => `${data.folder}/${upright ? "doc" : "ngang"}/${String(index).padStart(3, "0")}.webp`, count: own.ring.length, wide: own.wide, tall: own.tall, keep: upright ? 9 : 11 });
  await frames.first;
  const view = build(gl, FULL, VIEW), dust = build(gl, DUST, MOTE), full = sheet(gl), motes = gl.createVertexArray();
  const when = track([[0, 0], [BEATS.still, still], [BEATS.facing, facing], [BEATS.push, push], [BEATS.inside, inside], [BEATS.open, opened]]);
  let photo = plain(gl, [120, 96, 74]), shape = 16 / 9, width = 1, height = 1, late = true, dead = false, born: number | undefined;
  void picture(data.photo).then((image) => {
    if (dead) return;
    photo = texture(gl, image);
    shape = image.naturalWidth / image.naturalHeight;
    late = true;
  }).catch(() => undefined);

  // Màn hình nét hơn khung phim thì tải thêm hai tấm lớn cho hai chỗ dừng, sau khi mọi thứ cần gấp đã về.
  const rests = (own.rest ?? []).map((rest) => ({ ...rest, texture: undefined as WebGLTexture | undefined, since: 0 }));
  let asked = false;
  const sharpen = () => {
    asked = true;
    for (const rest of rests) void fetch(`${data.folder}/${rest.file}`).then((answer) => (answer.ok ? answer.blob() : Promise.reject(new Error(String(answer.status))))).then((blob) => createImageBitmap(blob, { premultiplyAlpha: "premultiply", colorSpaceConversion: "none" })).then((bitmap) => {
      if (!dead) rest.texture = texture(gl, bitmap, { flip: false });
      bitmap.close();
      late = true;
    }).catch(() => undefined);
  };

  const cover = (aspect: number, picture: number) => (aspect > picture ? [1, picture / aspect] : [aspect / picture, 1]) as [number, number];
  /** Vòng trước ở một thời điểm lẻ: tâm đi thẳng, cỡ tăng theo cấp số nhân như khi máy tiến đều. */
  const ringAt = (time: number): Ring => {
    const i = Math.min(last, Math.floor(time)), a = own.ring[i], b = own.ring[Math.min(last, i + 1)], t = time - i, grow = (x: number, y: number) => x * (y / x) ** t;
    return [mix(a[0], b[0], t), mix(a[1], b[1], t), grow(a[2], b[2]), grow(a[3], b[3])];
  };
  /** Nắn khung `index` cho khớp thời điểm `time`: tâm của nó, tỉ lệ ở lòng ống và ở vành. Lúc lá khẩu đang mở thì lỗ lớn lên vì mở, không phải vì tiến gần, nên để nguyên. */
  const fit = (index: number, now: Ring, time: number): [number, number, number, number] => {
    const [x, y, ring, hole] = own.ring[index], outer = ring / now[2], straight = Math.min(index, time) >= facing;
    return [x, y, !straight ? outer : Math.max(index, time) > inside ? 1 : hole / now[3], Math.max(index, time) > inside ? 1 : outer];
  };

  return {
    resize(w, h) {
      width = w;
      height = h;
      gl.viewport(0, 0, canvas.width, canvas.height);
    },
    draw({ p, tilt, time }: Frame) {
      // Vừa vào trang thì máy trôi nhẹ như đang quay thật, rồi cuộn mới đi tiếp.
      born ??= time;
      const age = time - born, drift = still * 0.36 * (1 - Math.exp(-age / 2.4)), reel = mix(drift, when(p), smooth(seg(p, [0, BEATS.still])));
      const aspect = width / height, px = canvas.width, framed = ease(p, BEATS.frame), film = reel < last - 0.01, shown = frames.at(reel);
      const opening = ease(p, [BEATS.inside, BEATS.open]), turned = smooth(clamp01((reel - still) / (facing - still))), calm = 1 - smooth(clamp01((reel - push) / 4));

      const [left, top, wide, high] = data.frame(width, height), box = [mix(0, left, framed), mix(0, 1 - top - high, framed), mix(1, wide, framed), mix(1, high, framed)];
      const [cw, ch] = cover(aspect, long), margin = 1 - 0.018 * calm;
      const crop = [(1 - cw * margin) * mix(upright ? 0.5 : 0.35, 0.5, turned) + tilt.x * 0.006 * calm, (1 - ch * margin) * mix(0.62, 0.5, turned) + tilt.y * 0.006 * calm, cw * margin, ch * margin];

      // Gần chỗ dừng thì tấm lớn hiện dần lên trên khung phim; máy đi tiếp là nhường lại ngay.
      const sharp = px / (own.wide * crop[2]), rest = rests.find(({ at, texture: made }) => made && reel > at - 5 && reel < at + 10);
      if (!asked && sharp > 1.12 && age > 0.6) sharpen();
      if (rest && !rest.since) rest.since = time;
      const calmed = rest ? (1 - smooth(clamp01((Math.abs(reel - rest.at) - (reel < rest.at ? 1.5 : 5)) / (reel < rest.at ? 3 : 5)))) * smooth(clamp01((time - rest.since) / 0.7)) : 0;

      gl.disable(gl.DEPTH_TEST);
      gl.disable(gl.BLEND);
      view.use();
      const now = ringAt(reel);
      if (shown) {
        const { before, after } = shown, between = after.index === before.index ? 0 : clamp01((reel - before.index) / (after.index - before.index));
        bind(gl, view, "uOne", 0, before.texture);
        bind(gl, view, "uTwo", 1, after.texture);
        gl.uniform4f(view.at("uFitOne"), ...fit(before.index, now, reel));
        gl.uniform4f(view.at("uFitTwo"), ...fit(after.index, now, reel));
        gl.uniform1f(view.at("uMix"), smooth(between));
      }
      bind(gl, view, "uPhoto", 2, photo);
      if (rest?.texture) {
        bind(gl, view, "uRest", 3, rest.texture);
        gl.uniform4f(view.at("uFitRest"), ...fit(rest.at, now, reel));
      }
      gl.uniform4f(view.at("uRing"), now[0], now[1], now[2], long);
      gl.uniform4f(view.at("uCrop"), crop[0], crop[1], crop[2], crop[3]);
      gl.uniform2f(view.at("uTexel"), 1 / own.wide, 1 / own.tall);
      gl.uniform2f(view.at("uSize"), px, canvas.height);
      gl.uniform2f(view.at("uCover"), ...cover((box[2] * width) / (box[3] * height), shape));
      gl.uniform2f(view.at("uHold"), data.hold[0], 1 - data.hold[1]);
      gl.uniform4f(view.at("uBox"), box[0], box[1], box[2], box[3]);
      gl.uniform3f(view.at("uPaper"), ...data.paper);
      const values = {
        uFilm: Number(film && Boolean(shown)), uCalm: calmed, uCrisp: mix(0.25, 0.9, clamp01(sharp - 0.9)), uBlur: mix(0.035, 0, smooth(clamp01((opening - 0.2) / 0.75))),
        uZoom: mix(1.14, 1.02, ease(p, [BEATS.inside, BEATS.frame[0]])), uRound: (4 * px * framed) / width, uLit: mix(0.86, 1, opening), uUpright: Number(aspect < 0.8),
        uLeft: 0.46 * (1 - ease(p, [BEATS.still * 0.6, BEATS.still + 0.1])), uCorner: 0.72 * ease(p, [0.25, 0.32]) * (1 - ease(p, [BEATS.push, BEATS.push + 0.07])),
      };
      for (const [name, value] of Object.entries(values)) gl.uniform1f(view.at(name), value);
      full.draw();

      const sun = calm * (1 - 0.6 * turned) * smooth(clamp01(age / 1.5));
      if (sun > 0.01) {
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_COLOR);
        dust.use();
        gl.uniform1f(dust.at("uTime"), time);
        gl.uniform1f(dust.at("uShow"), sun);
        gl.uniform1f(dust.at("uDot"), px / Math.max(width, 900));
        gl.uniform4f(dust.at("uCrop"), crop[0], crop[1], crop[2], crop[3]);
        gl.bindVertexArray(motes);
        gl.drawArrays(gl.POINTS, 0, 84);
        gl.disable(gl.BLEND);
      }
      return sun > 0.01 || (film && !shown?.exact) || Boolean(rest && time - rest.since < 0.8) || (late && !(late = false));
    },
    dispose() {
      dead = true;
      frames.dispose();
    },
  };
};

export default CameraScene;
