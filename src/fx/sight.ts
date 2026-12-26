import type { Program } from "./gl";
import { gaze, lens, times, type Mat4, type Vec3 } from "./space";

export type Sight = {
  eye: Vec3;
  matrix: Mat4;
  /** Đặt máy quay vào shader có dùng `SIGHT`. */
  set(gl: WebGL2RenderingContext, program: Program): void;
};

/** Máy quay cho cả hai kiểu vẽ: ma trận chiếu cho vật thể, tia nhìn từng điểm ảnh cho nền phủ cả khung. `shift` như ở `lens`. */
export function sight(eye: Vec3, look: Vec3, tall: number, aspect: number, shift: readonly [number, number] = [0, 0], near = 0.1, far = 60): Sight {
  const facing = gaze(eye, look), t = Math.tan(tall / 2), row = (r: number, k: number): Vec3 => [facing[r] * k, facing[4 + r] * k, facing[8 + r] * k];
  const matrix = times(lens(tall, aspect, near, far, shift), facing), right = row(0, t * aspect), up = row(1, t), ahead = row(2, -1);
  return {
    eye,
    matrix,
    set(gl, program) {
      gl.uniform3f(program.at("uEye"), ...eye);
      gl.uniform3f(program.at("uRight"), ...right);
      gl.uniform3f(program.at("uUp"), ...up);
      gl.uniform3f(program.at("uAhead"), ...ahead);
      gl.uniform2f(program.at("uShift"), -shift[0], -shift[1]);
      gl.uniformMatrix4fv(program.at("uCamera"), false, matrix);
    },
  };
}

/** `sight(uv)`: hướng nhìn qua điểm uv của khung hình (0..1, gốc ở góc dưới bên trái). */
export const SIGHT = `
uniform vec3 uEye, uRight, uUp, uAhead;
uniform vec2 uShift;
vec3 sight(vec2 uv) {
  vec2 s = uv * 2.0 - 1.0 + uShift;
  return normalize(uAhead + uRight * s.x + uUp * s.y);
}`;
