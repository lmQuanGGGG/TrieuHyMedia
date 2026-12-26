import { clamp01, ease, mix } from "../ease";
import { bind, build, FILMIC, FULL, mesh, open, picture, sheet } from "../gl";
import { gaze, lens, times, unit, type Mat4, type Vec3 } from "../space";
import type { Frame, Make } from "../stage";
import { BEATS } from "./beats";
import { ACROSS, DOWN, FORMS, points } from "./shapes";

// Một tờ giấy, tám hình. Cả trang dịch vụ chỉ có đúng một tờ giấy xanh rêu: mỗi dịch vụ gấp nó thành một thứ khác, xong lại xoè phẳng ra để gấp thứ tiếp theo.
// Lưới điểm của từng hình tính sẵn thành texture số thực; shader đỉnh chỉ việc trộn hình trước → tờ giấy bay → hình sau, trễ dần theo đường chéo nên giấy lật như có tay kéo.
// Bóng đổ là bóng thật: vẽ tờ giấy một lần nữa từ phía mặt trời rồi so độ sâu.

export type PaperData = {
  /** Từ in trên từng hình, đúng thứ tự tám dịch vụ. */
  words: readonly string[];
  /** Phim in lên hình màn dọc (dịch vụ thứ bảy). */
  film: string;
  font: string;
  /** Màu nền trang, sRGB 0..1: mặt bàn phải tan vào đó. */
  paper: Vec3;
  /** Chỗ trống dành cho hình thứ i, theo phần của khung nhìn (trái, trên, phải, dưới): chữ dài ngắn khác nhau thì hình tự to nhỏ theo. */
  room: (i: number, width: number, height: number) => readonly [number, number, number, number];
};

const SHEET = `
uniform highp sampler2D uFrom, uInto;
uniform float uMorph, uTime, uSpin;
uniform vec3 uAir;
// Tờ giấy lúc đang bay giữa hai hình: phẳng, hơi võng, phập phồng theo gió.
vec3 flying(vec2 uv) {
  float wave = 0.10 * sin(uv.x * 3.4 + uv.y * 2.1 + uTime * 1.3) + 0.05 * sin(uv.y * 6.0 - uTime * 1.9);
  vec3 p = vec3((uv.x - 0.5) * 1.4, (0.5 - uv.y) * 1.9, wave + 0.16 * (uv.y - 0.5) * (uv.y - 0.5));
  float c = cos(uAir.x), s = sin(uAir.x);
  p.yz = vec2(c * p.y - s * p.z, s * p.y + c * p.z);
  c = cos(uAir.y); s = sin(uAir.y);
  p.xz = vec2(c * p.x + s * p.z, -s * p.x + c * p.z);
  return p + vec3(0.0, uAir.z, 0.0);
}
float soft(float t) { t = clamp(t, 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
vec3 at(ivec2 id) {
  ivec2 size = textureSize(uFrom, 0);
  id = clamp(id, ivec2(0), size - 1);
  vec2 uv = vec2(id) / vec2(size - 1);
  float late = (uv.x * 0.6 + uv.y * 0.4) * 0.26, t = uMorph * 1.26 - late;
  vec3 p = mix(texelFetch(uFrom, id, 0).xyz, flying(uv), soft(t / 0.5));
  p = mix(p, texelFetch(uInto, id, 0).xyz, soft((t - 0.42) / 0.58));
  float c = cos(uSpin), s = sin(uSpin);
  return vec3(c * p.x + s * p.z, max(p.y, 0.004), -s * p.x + c * p.z);
}`;

const SHAPE_V = `#version 300 es
precision highp float;
layout(location = 0) in vec2 aId;
uniform mat4 uCamera;
out vec3 vAt, vNormal;
out vec2 vUv;
${SHEET}
void main() {
  ivec2 id = ivec2(aId);
  vec3 p = at(id), dx = at(id + ivec2(1, 0)) - at(id - ivec2(1, 0)), dy = at(id + ivec2(0, 1)) - at(id - ivec2(0, 1));
  vAt = p;
  vNormal = cross(dy, dx);
  vUv = aId / vec2(textureSize(uFrom, 0) - 1);
  gl_Position = uCamera * vec4(p, 1.0);
}`;
const DEPTH_F = `#version 300 es
precision mediump float;
void main() {}`;

const LIGHT = `
uniform highp sampler2D uShadow;
uniform mat4 uSun;
uniform vec3 uKey;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
// 0 là trong bóng, 1 là ngoài nắng. Bóng càng xa vật càng nhoè, như nắng thật.
float sunny(vec3 p, float bias) {
  vec4 s = uSun * vec4(p, 1.0);
  vec3 q = s.xyz * 0.5 + 0.5;
  if (q.x < 0.01 || q.x > 0.99 || q.y < 0.01 || q.y > 0.99) return 1.0;
  float turn = hash(gl_FragCoord.xy) * 6.2831853, block = 0.0, found = 0.0;
  for (int i = 0; i < 10; i++) {
    float a = float(i) * 2.399963 + turn, r = sqrt((float(i) + 0.5) / 10.0) * 0.030;
    float d = texture(uShadow, q.xy + vec2(cos(a), sin(a)) * r).r;
    if (d < q.z - bias) { block += d; found += 1.0; }
  }
  if (found < 0.5) return 1.0;
  float wide = clamp((q.z - block / found) * 0.22, 0.0012, 0.030), sum = 0.0;
  for (int i = 0; i < 20; i++) {
    float a = float(i) * 2.399963 + turn, r = sqrt((float(i) + 0.5) / 20.0) * wide;
    sum += step(q.z - bias, texture(uShadow, q.xy + vec2(cos(a), sin(a)) * r).r);
  }
  return sum / 20.0;
}`;

const SHAPE_F = `#version 300 es
precision highp float;
in vec3 vAt, vNormal;
in vec2 vUv;
uniform sampler2D uPrintA, uPrintB;
uniform float uShowA, uShowB;
uniform vec3 uEye;
out vec4 color;
${FILMIC}
${LIGHT}
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
void main() {
  vec3 view = normalize(uEye - vAt), n = normalize(vNormal);
  bool front = dot(n, view) > 0.0;
  if (!front) n = -n;
  // Sớ giấy: hạt mịn và vài sợi, đủ để mặt giấy bắt nắng không phẳng lì.
  float fibre = noise(vUv * vec2(420.0, 600.0)) * 0.6 + noise(vUv * vec2(90.0, 900.0)) * 0.4;
  vec3 base = front ? vec3(0.0062, 0.038, 0.0285) : vec3(0.60, 0.59, 0.53);
  if (front) {
    vec4 a = texture(uPrintA, vUv), b = texture(uPrintB, vUv);
    base = mix(base, toLinear(a.rgb) * 0.80, a.a * uShowA);
    base = mix(base, toLinear(b.rgb) * 0.80, b.a * uShowB);
  }
  base *= 0.90 + 0.20 * fibre;
  float facing = dot(n, uKey), sun = sunny(vAt + n * 0.012, 0.0022);
  float lit = max(facing, 0.0) * sun, sky = 0.5 + 0.5 * n.y;
  vec3 c = base * (vec3(1.0, 0.95, 0.87) * lit * 1.18 + vec3(0.74, 0.86, 0.96) * (0.12 + 0.20 * sky) + vec3(0.95, 0.93, 0.88) * 0.12 * max(-n.y, 0.0));
  // Nắng xuyên qua mặt giấy khi chiếu từ phía sau.
  c += base * vec3(1.0, 0.9, 0.62) * max(-facing, 0.0) * 0.42 * sunny(vAt - n * 0.03, 0.004);
  c += vec3(0.9) * pow(max(dot(n, normalize(uKey + view)), 0.0), 26.0) * 0.045 * sun;
  color = vec4(develop(c) + grain(gl_FragCoord.xy) * 0.008, 1.0);
}`;

const TABLE = `#version 300 es
precision highp float;
in vec2 vUv;
uniform vec3 uEye, uRight, uUp, uAhead, uPaper;
uniform vec2 uShift;
out vec4 color;
${FILMIC}
${LIGHT}
void main() {
  vec2 s = vUv * 2.0 - 1.0 + uShift;
  vec3 way = uAhead + uRight * s.x + uUp * s.y;
  float shade = 1.0;
  if (way.y < -0.001) {
    vec3 p = uEye - way * (uEye.y / way.y);
    shade = mix(0.40, 1.0, sunny(p, 0.0012));
  }
  vec3 c = undevelop(uPaper);
  color = vec4(develop(c * mix(vec3(0.72, 0.86, 0.92), vec3(1.0), shade) * shade) + grain(gl_FragCoord.xy) * 0.006, 1.0);
}`;

const WIDE = 560, HIGH = 800, SHADOW = 1024;

/** Hình in trên từng tờ, vẽ bằng canvas; chỗ trong suốt để lộ màu giấy. */
function prints(words: readonly string[], film: HTMLImageElement | undefined, font: string): HTMLCanvasElement[] {
  const ink = "#f1f0e8", clay = "#c6572b", sage = "#aab79a", navy = "#0e2338";
  return FORMS.map((_, i) => {
    const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
    canvas.width = WIDE;
    canvas.height = HIGH;
    if (!pen || i === 0 || i === FORMS.length - 1) return canvas;
    const word = words[i - 1] ?? "", set = (size: number, weight = 700) => (pen.font = `condensed ${weight} ${size}px ${font}`);
    const fit = (text: string, wide: number, most: number) => {
      set(100);
      const size = Math.min(most, (wide / pen.measureText(text).width) * 100);
      set(size);
      return size;
    };
    pen.fillStyle = pen.strokeStyle = ink;
    pen.lineCap = pen.lineJoin = "round";
    if (i === 1) {
      // Bản đồ: đường đồng mức, một lộ trình và vài điểm dừng.
      pen.globalAlpha = 0.34;
      pen.lineWidth = 2;
      for (let k = 0; k < 13; k += 1) {
        pen.beginPath();
        for (let a = 0; a <= 64; a += 1) {
          const t = (a / 64) * Math.PI * 2, r = 46 + k * 38 + Math.sin(t * 3 + k * 0.5) * (9 + k * 2.2) + Math.cos(t * 2 - k * 0.3) * 12, x = 372 + Math.cos(t) * r, y = 300 + Math.sin(t) * r * 0.9;
          if (a) pen.lineTo(x, y);
          else pen.moveTo(x, y);
        }
        pen.stroke();
      }
      pen.globalAlpha = 1;
      const stops = [[92, 636], [190, 512], [318, 548], [372, 392], [470, 262]] as const;
      pen.strokeStyle = clay;
      pen.lineWidth = 9;
      pen.beginPath();
      stops.forEach(([x, y], k) => (k ? pen.bezierCurveTo(stops[k - 1][0] + 60, stops[k - 1][1] - 10, x - 60, y + 14, x, y) : pen.moveTo(x, y)));
      pen.stroke();
      stops.forEach(([x, y], k) => {
        pen.fillStyle = k === stops.length - 1 ? clay : ink;
        pen.beginPath();
        pen.arc(x, y, k === stops.length - 1 ? 24 : 12, 0, 7);
        pen.fill();
      });
      pen.fillStyle = ink;
      fit(word, 470, 118);
      pen.fillText(word, 44, 742);
    } else if (i === 2) {
      // Loa giấy: chữ chạy dọc thân loa, từ miệng nhỏ ra miệng lớn.
      pen.save();
      pen.translate(WIDE / 2, 190);
      pen.rotate(Math.PI / 2);
      const size = fit(word, 500, 104);
      pen.fillText(word, 0, size * 0.36);
      pen.restore();
      pen.fillStyle = clay;
      pen.fillRect(0, HIGH - 46, WIDE, 46);
    } else if (i === 3) {
      // Trang kịch bản mở đôi.
      fit(word, 208, 72);
      pen.fillText(word, 34, 118);
      pen.fillRect(34, 146, 208, 3);
      const row = (x: number, y: number, wide: number, tone: string) => {
        pen.fillStyle = tone;
        pen.fillRect(x, y, wide, 9);
      };
      for (let page = 0; page < 2; page += 1) for (let k = 0; k < (page ? 23 : 19); k += 1) {
        const x = page ? 318 : 34, y = (page ? 62 : 190) + k * 29, talk = k % 5 === 2 || k % 5 === 3;
        row(x + (talk ? 44 : 0), y, (talk ? 120 : 208) * (0.7 + 0.3 * Math.abs(Math.sin(k * 7.3 + page))), k % 5 === 1 ? clay : "rgba(241,240,232,0.62)");
      }
    } else if (i === 4) {
      // Màn hình dựng đứng ở nửa trên, bàn phím ở nửa dưới.
      pen.fillStyle = sage;
      pen.fillRect(34, 34, WIDE - 68, 350);
      pen.fillStyle = "#123a32";
      fit(word, 420, 120);
      pen.fillText(word, 66, 250);
      pen.fillStyle = clay;
      pen.beginPath();
      pen.roundRect(66, 290, 170, 52, 6);
      pen.fill();
      pen.fillStyle = "rgba(241,240,232,0.9)";
      for (let r = 0; r < 5; r += 1) for (let k = 0; k < 12; k += 1) if (!(r === 4 && k > 2 && k < 9)) {
        pen.beginPath();
        pen.roundRect(46 + k * 39.4, 476 + r * 42, 33, 35, 5);
        pen.fill();
      }
      pen.beginPath();
      pen.roundRect(46 + 3 * 39.4, 476 + 4 * 42, 39.4 * 6 - 6, 35, 5);
      pen.fill();
    } else if (i === 5) {
      // Quạt màu: sáu màu thật của công ty.
      ["#123a32", "#f1f0e8", clay, sage, "#b23f35", navy].forEach((tone, k) => {
        pen.fillStyle = tone;
        pen.fillRect((k * WIDE) / 6, 0, WIDE / 6 + 1, HIGH);
      });
      pen.fillStyle = "#123a32";
      pen.fillRect(0, HIGH * 0.82, WIDE, HIGH * 0.18);
    } else if (i === 6) {
      // Máy bay giấy: tên trên cánh phải, sọc màu ở đuôi.
      pen.fillStyle = clay;
      pen.fillRect(0, HIGH - 58, WIDE, 58);
      pen.fillStyle = ink;
      pen.save();
      pen.translate(476, 250);
      pen.rotate(Math.PI / 2);
      fit(word, 400, 84);
      pen.fillText(word, 40, 30);
      pen.restore();
    } else if (i === 7 && film) {
      // Khung phim dọc của CocoDrama phủ kín mặt trước.
      const side = WIDE * 0.1;
      pen.fillStyle = "#05070a";
      pen.fillRect(0, 0, WIDE, HIGH);
      pen.drawImage(film, side, 0, WIDE - side * 2, HIGH);
    } else if (i === 8) {
      pen.fillStyle = clay;
      pen.fillRect(0, HIGH * 0.36, WIDE, HIGH * 0.4);
      pen.fillStyle = ink;
      pen.textAlign = "center";
      fit("Hỷ Garden", 158, 90);
      pen.fillText("Hỷ Garden", WIDE / 2, HIGH * 0.545);
      fit(word, 120, 20);
      pen.fillText(word, WIDE / 2, HIGH * 0.60);
    }
    return canvas;
  });
}

const PaperScene: Make<PaperData> = async (canvas, data) => {
  const gl = open(canvas), form = build(gl, SHAPE_V, SHAPE_F), caster = build(gl, SHAPE_V, DEPTH_F), table = build(gl, FULL, TABLE), full = sheet(gl);
  const [film] = await Promise.all([picture(data.film).catch(() => undefined), document.fonts.load(`condensed 700 40px ${data.font}`).catch(() => undefined)]);

  const ids = new Float32Array(ACROSS * DOWN * 2), index = new Uint32Array((ACROSS - 1) * (DOWN - 1) * 6);
  for (let j = 0, k = 0; j < DOWN; j += 1) for (let i = 0; i < ACROSS; i += 1) {
    ids.set([i, j], (j * ACROSS + i) * 2);
    if (i < ACROSS - 1 && j < DOWN - 1) {
      const a = j * ACROSS + i, c = a + ACROSS;
      index.set([a, c, a + 1, a + 1, c, c + 1], k);
      k += 6;
    }
  }
  const grid = mesh(gl, ids, index, [2]);
  const shapes = FORMS.map((one) => {
    const made = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, made);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, ACROSS, DOWN, 0, gl.RGBA, gl.FLOAT, points(one));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    return made;
  });
  const sharp = gl.getExtension("EXT_texture_filter_anisotropic");
  const printed = prints(data.words, film, data.font).map((source) => {
    const made = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, made);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    return made;
  });
  const shadow = gl.createTexture(), target = gl.createFramebuffer();
  gl.bindTexture(gl.TEXTURE_2D, shadow);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, SHADOW, SHADOW, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
  for (const [name, value] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]] as const) gl.texParameteri(gl.TEXTURE_2D, name, value);
  gl.bindFramebuffer(gl.FRAMEBUFFER, target);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadow, 0);
  gl.drawBuffers([gl.NONE]);
  gl.readBuffer(gl.NONE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);

  // Khung bao của từng hình trên màn hình dưới máy quay gốc (tan nửa góc nhìn = 1), để về sau chỉ phóng và dời cho vừa chỗ trống.
  const eye0: Vec3 = [0, 2.35, 5.1], look0: Vec3 = [0, 0.62, 0], base = gaze(eye0, look0);
  const boxes = FORMS.map((one) => {
    const all = points(one), box = [Infinity, Infinity, -Infinity, -Infinity];
    for (let k = 0; k < all.length; k += 28) {
      const x = all[k], y = all[k + 1], z = all[k + 2], far = -(base[2] * x + base[6] * y + base[10] * z + base[14]);
      const sx = (base[0] * x + base[4] * y + base[8] * z + base[12]) / far, sy = (base[1] * x + base[5] * y + base[9] * z + base[13]) / far;
      box[0] = Math.min(box[0], sx);
      box[1] = Math.min(box[1], sy);
      box[2] = Math.max(box[2], sx);
      box[3] = Math.max(box[3], sy);
    }
    return box;
  });
  /** Mỗi hình một cỡ và một chỗ đứng: [độ phóng, dời ngang, dời dọc]. */
  let seats: [number, number, number][] = [];

  const key = unit([-0.58, 0.86, 0.62]);
  // Mặt trời nhìn xuống: khung chiếu vuông, không phối cảnh.
  const reach = 2.5, sun: Mat4 = times(new Float32Array([1 / reach, 0, 0, 0, 0, 1 / reach, 0, 0, 0, 0, -1 / 4.5, 0, 0, 0, 0, 1]), gaze([key[0] * 4 + 0.35, key[1] * 4, key[2] * 4 - 0.2], [0.35, 0.45, -0.2]));
  sun[14] -= 4 / 4.5; // đưa mặt bàn về giữa khoảng sâu
  let width = 1, height = 1;

  return {
    resize(w, h) {
      width = w;
      height = h;
      const aspect = w / h;
      seats = boxes.map(([left, low, right, top], i) => {
        const [x0, y0, x1, y1] = data.room(i, w, h), wide = (x1 - x0) * 2, high = (y1 - y0) * 2;
        const zoom = Math.min((wide * aspect) / (right - left), high / (top - low), 4.1);
        return [zoom, x0 + x1 - 1 - (((left + right) / 2) * zoom) / aspect, 1 - y0 - y1 - ((low + top) / 2) * zoom];
      });
    },
    draw({ p, time, tilt }: Frame) {
      const aspect = width / height, at = clamp01(p) * (BEATS - 1), from = Math.min(BEATS - 2, Math.floor(at)), morph = ease(at - from, [0.2, 0.8]);
      const spin = tilt.x * 0.14 + Math.sin(time * 0.35) * 0.035 + (at - Math.round(at)) * 0.22, side = Math.sin((from + 1) * 2.4);
      const air: Vec3 = [-0.35 + 0.3 * side, -0.5 + 0.9 * side + (morph - 0.5) * 1.2, 1.12];

      const [zoom, right, up] = [0, 1, 2].map((k) => mix(seats[from][k], seats[from + 1][k], morph)), eye: Vec3 = [eye0[0], eye0[1] - tilt.y * 0.12, eye0[2]];
      const high = 2 * Math.atan(1 / zoom), shift: [number, number] = [right, up];
      const facing = gaze(eye, look0), camera = times(lens(high, aspect, 0.5, 30, shift), facing);
      const set = (program: typeof form) => {
        program.use();
        bind(gl, program, "uFrom", 0, shapes[from]);
        bind(gl, program, "uInto", 1, shapes[from + 1]);
        gl.uniform1f(program.at("uMorph"), morph);
        gl.uniform1f(program.at("uTime"), time);
        gl.uniform1f(program.at("uSpin"), spin);
        gl.uniform3f(program.at("uAir"), ...air);
      };

      gl.enable(gl.DEPTH_TEST);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target);
      gl.viewport(0, 0, SHADOW, SHADOW);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      set(caster);
      gl.uniformMatrix4fv(caster.at("uCamera"), false, sun);
      grid.draw();
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);

      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.disable(gl.DEPTH_TEST);
      const light = (program: typeof form) => {
        bind(gl, program, "uShadow", 4, shadow);
        gl.uniformMatrix4fv(program.at("uSun"), false, sun);
        gl.uniform3f(program.at("uKey"), ...key);
        gl.uniform3f(program.at("uEye"), ...eye);
      };
      table.use();
      light(table);
      const t = Math.tan(high / 2), row = (r: number, k: number): Vec3 => [facing[r] * k, facing[4 + r] * k, facing[8 + r] * k];
      gl.uniform3f(table.at("uRight"), ...row(0, t * aspect));
      gl.uniform3f(table.at("uUp"), ...row(1, t));
      gl.uniform3f(table.at("uAhead"), ...row(2, -1));
      gl.uniform2f(table.at("uShift"), -shift[0], -shift[1]);
      gl.uniform3f(table.at("uPaper"), ...data.paper);
      full.draw();

      gl.enable(gl.DEPTH_TEST);
      set(form);
      light(form);
      gl.uniformMatrix4fv(form.at("uCamera"), false, camera);
      bind(gl, form, "uPrintA", 2, printed[from]);
      bind(gl, form, "uPrintB", 3, printed[from + 1]);
      gl.uniform1f(form.at("uShowA"), 1 - ease(morph, [0.12, 0.4]));
      gl.uniform1f(form.at("uShowB"), ease(morph, [0.55, 0.85]));
      grid.draw();
      return true;
    },
    dispose() {},
  };
};

export default PaperScene;
