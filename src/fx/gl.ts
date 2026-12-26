// Việc lặt vặt mà cảnh WebGL nào trên trang cũng cần: dịch shader, nạp ảnh, chọn độ nét, giữ nhịp.

export type Program = { use(): void; at(name: string): WebGLUniformLocation | null };

/** Những cặp shader card đang dịch dở của từng khung vẽ, kèm việc phải làm khi dịch xong. */
const pending = new WeakMap<WebGL2RenderingContext, Map<WebGLProgram, () => void>>();

/**
 * Dịch và ghép một cặp shader; sai thì báo lỗi kèm lời nhắn của trình duyệt. Hỏi "xong chưa" ngay lúc này là bắt cả trang đứng chờ card dịch xong
 * (shader dài có thể mất cả giây), nên chỉ hỏi khi dùng tới lần đầu; muốn chờ mà trang vẫn chạy thì gọi `ready`.
 */
export function build(gl: WebGL2RenderingContext, vertex: string, fragment: string): Program {
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]] as const) {
    const shader = gl.createShader(type);
    if (!shader) throw new Error("shader");
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  let checked = false;
  const check = () => {
    if (checked) return;
    checked = true;
    if (gl.getProgramParameter(program, gl.LINK_STATUS) || gl.isContextLost()) return;
    const shaders = gl.getAttachedShaders(program) ?? [];
    throw new Error([gl.getProgramInfoLog(program), ...shaders.map((shader) => gl.getShaderInfoLog(shader))].join("\n"));
  };
  const own = pending.get(gl) ?? new Map<WebGLProgram, () => void>();
  pending.set(gl, own.set(program, check));
  const known = new Map<string, WebGLUniformLocation | null>();
  return {
    use() {
      check();
      gl.useProgram(program);
    },
    at(name) {
      check();
      if (!known.has(name)) known.set(name, gl.getUniformLocation(program, name));
      return known.get(name) ?? null;
    },
  };
}

/** Chờ card dịch xong mọi shader của khung vẽ này; trong lúc chờ, trang vẫn cuộn và bấm như thường. */
export async function ready(gl: WebGL2RenderingContext) {
  const own = pending.get(gl);
  if (!own) return;
  const side = gl.getExtension("KHR_parallel_shader_compile") as { COMPLETION_STATUS_KHR: number } | null;
  if (side) while (!gl.isContextLost() && [...own.keys()].some((program) => !gl.getProgramParameter(program, side.COMPLETION_STATUS_KHR))) await new Promise((done) => setTimeout(done, 16));
  own.forEach((check) => check());
  own.clear();
}

/** Mở WebGL2 trên canvas; máy không có thì ném lỗi để trang chuyển sang bản tĩnh. */
export function open(canvas: HTMLCanvasElement, options: WebGLContextAttributes = {}): WebGL2RenderingContext {
  const gl = canvas.getContext("webgl2", { alpha: false, antialias: true, powerPreference: "high-performance", ...options });
  if (!gl) throw new Error("Trình duyệt không chạy được WebGL2");
  return gl;
}

export async function picture(src: string): Promise<HTMLImageElement> {
  const image = new Image();
  image.decoding = "async";
  image.src = src;
  try {
    await image.decode();
  } catch (reason) {
    // Nơi gọi thường nuốt lỗi để trang vẫn chạy, nên báo ở đây: thiếu một tấm hình là cảnh trống mà không ai hiểu vì sao.
    console.warn(`Thiếu hình hoặc hình hỏng: ${src}`);
    throw reason;
  }
  return image;
}

/** `clear`: ảnh có chỗ trong suốt, nhân sẵn màu với độ đục để viền không bị thâm; shader chia lại cho độ đục. */
type TextureOptions = { mips?: boolean; repeat?: boolean; flip?: boolean; clear?: boolean };

/** Đưa ảnh hoặc canvas lên card đồ hoạ. */
export function texture(gl: WebGL2RenderingContext, source: TexImageSource, { mips = true, repeat = false, flip = true, clear = false }: TextureOptions = {}, into?: WebGLTexture): WebGLTexture {
  const made = into ?? gl.createTexture();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, made);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, flip);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, clear);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  const wrap = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE;
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
  if (mips) gl.generateMipmap(gl.TEXTURE_2D);
  return made;
}

/** Một điểm ảnh màu trơn, giữ chỗ trong lúc ảnh thật chưa về. */
export function plain(gl: WebGL2RenderingContext, [r, g, b, a = 255]: readonly number[]): WebGLTexture {
  const made = gl.createTexture();
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, made);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([r, g, b, a]));
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return made;
}

/** Gắn ảnh vào ô `unit` rồi báo cho shader. */
export function bind(gl: WebGL2RenderingContext, program: Program, name: string, unit: number, made: WebGLTexture | null, target: number = gl.TEXTURE_2D) {
  gl.activeTexture(gl.TEXTURE0 + unit);
  gl.bindTexture(target, made);
  gl.uniform1i(program.at(name), unit);
}

/** Một mảng đỉnh dạng số thực xen kẽ, kèm chỉ số tam giác. `parts` là số thành phần của từng thuộc tính, theo thứ tự location 0, 1, 2… */
export function mesh(gl: WebGL2RenderingContext, data: Float32Array, index: Uint32Array | Uint16Array, parts: readonly number[]) {
  const shape = gl.createVertexArray(), points = gl.createBuffer(), corners = gl.createBuffer();
  gl.bindVertexArray(shape);
  gl.bindBuffer(gl.ARRAY_BUFFER, points);
  gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, corners);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW);
  const stride = parts.reduce((sum, size) => sum + size, 0) * 4;
  let at = 0;
  parts.forEach((size, location) => {
    gl.enableVertexAttribArray(location);
    gl.vertexAttribPointer(location, size, gl.FLOAT, false, stride, at);
    at += size * 4;
  });
  gl.bindVertexArray(null);
  const kind = index instanceof Uint32Array ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT;
  return {
    draw(from = 0, count = index.length - from) {
      gl.bindVertexArray(shape);
      gl.drawElements(gl.TRIANGLES, count, kind, from * index.BYTES_PER_ELEMENT);
    },
  };
}

/** Một tam giác phủ kín khung, cho các lượt vẽ cả màn hình. Shader dùng kèm: `FULL`. */
export function sheet(gl: WebGL2RenderingContext) {
  const shape = gl.createVertexArray();
  return { draw() { gl.bindVertexArray(shape); gl.drawArrays(gl.TRIANGLES, 0, 3); } };
}
export const FULL = `#version 300 es
out vec2 vUv;
void main() {
  vUv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(vUv * 2.0 - 1.0, 0.0, 1.0);
}`;

/** Độ nét vẽ: màn hình càng nhiều điểm ảnh càng nét, nhưng có trần để máy yếu không phải vẽ quá nhiều. */
export const sharpness = (width: number, height: number, pixels: number, most = 2) => Math.min(window.devicePixelRatio || 1, most, Math.sqrt(pixels / Math.max(1, width * height)));

/**
 * Máy vẽ không kịp thì bớt nét từng nấc. Bớt rồi mà nhịp vẫn thế (điện thoại đang tiết kiệm pin, máy bận việc khác) thì trả lại như cũ và thôi hẳn.
 * Chạy êm được một lúc thì thử nâng lại một lần. Mỗi khung hình gọi hàm trả về một lần, kèm khoảng cách tới khung trước tính bằng giây.
 */
export function pacer(apply: (share: number) => void) {
  const gaps: number[] = [];
  let share = 1, before = 0, slow = 0, calm = 0, retried = false, done = false;
  const set = (next: number) => apply((share = next));
  return (gap: number) => {
    if (done || gap > 0.2 || gaps.push(gap) < 24) return;
    const usual = gaps.sort((a, b) => a - b)[12], late = usual > 0.024;
    gaps.length = 0;
    if (before && usual > before * 0.9) {
      done = true;
      return set(share / 0.7);
    }
    before = 0;
    slow = late ? slow + 1 : 0;
    calm = late ? 0 : calm + 1;
    if (share > 0.5 && slow > (retried ? 0 : 1)) {
      done = retried;
      before = usual;
      slow = 0;
      set(share * 0.7);
    } else if (share < 1 && calm > 9 && !retried) {
      retried = true;
      set(share / 0.7);
    }
  };
}

/** Các hàm GLSL dùng chung: chuyển màu kiểu phim, hạt chống vệt, băm số. */
export const FILMIC = `
vec3 toLinear(vec3 c) { return pow(max(c, 0.0), vec3(2.2)); }
// Đường cong phim: vùng sáng gập êm, vùng tối giữ được chi tiết.
vec3 develop(vec3 c) {
  c = max(c, 0.0);
  c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14);
  return pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2));
}
// Ngược của develop: ảnh chụp đã có màu hoàn chỉnh, đi qua hàm này rồi qua develop thì ra đúng màu gốc.
vec3 undevelop(vec3 y) {
  y = pow(clamp(y, 0.0, 0.985), vec3(2.2));
  vec3 a = 2.51 - 2.43 * y, b = 0.03 - 0.59 * y;
  return (sqrt(b * b + 0.56 * a * y) - b) / (2.0 * a);
}
float grain(vec2 at) { return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453) - 0.5; }
`;
