// Phép tính không gian vừa đủ cho các cảnh WebGL của trang. Ma trận 4x4 xếp theo cột như WebGL cần; y hướng lên.

export type Vec3 = readonly [number, number, number];
export type Mat4 = Float32Array;

export const times = (a: Mat4, b: Mat4): Mat4 => {
  const out = new Float32Array(16);
  for (let c = 0; c < 4; c += 1) for (let r = 0; r < 4; r += 1) {
    let sum = 0;
    for (let k = 0; k < 4; k += 1) sum += a[k * 4 + r] * b[c * 4 + k];
    out[c * 4 + r] = sum;
  }
  return out;
};

export const minus = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const plus = (a: Vec3, b: Vec3, k = 1): Vec3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const blend = (a: Vec3, b: Vec3, t: number): Vec3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const cross = (a: Vec3, b: Vec3): Vec3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const dot = (a: Vec3, b: Vec3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const unit = (a: Vec3): Vec3 => {
  const size = Math.hypot(...a) || 1;
  return [a[0] / size, a[1] / size, a[2] / size];
};

/** Dời rồi xoay quanh x, y, z (radian): điểm được xoay z, rồi x, rồi y, sau cùng mới dời. */
export const place = (at: Vec3, [rx, ry, rz]: Vec3 = [0, 0, 0], size: number | Vec3 = 1): Mat4 => {
  const [sx, sy, sz] = typeof size === "number" ? [size, size, size] : size;
  const cx = Math.cos(rx), nx = Math.sin(rx), cy = Math.cos(ry), ny = Math.sin(ry), cz = Math.cos(rz), nz = Math.sin(rz);
  return new Float32Array([
    (cy * cz + ny * nx * nz) * sx, cx * nz * sx, (-ny * cz + cy * nx * nz) * sx, 0,
    (-cy * nz + ny * nx * cz) * sy, cx * cz * sy, (ny * nz + cy * nx * cz) * sy, 0,
    ny * cx * sz, -nx * sz, cy * cx * sz, 0,
    at[0], at[1], at[2], 1,
  ]);
};

/** Máy quay đứng ở `eye` nhìn vào `look`. */
export const gaze = (eye: Vec3, look: Vec3, up: Vec3 = [0, 1, 0]): Mat4 => {
  const back = unit(minus(eye, look)), right = unit(cross(up, back)), top = cross(back, right);
  return new Float32Array([right[0], top[0], back[0], 0, right[1], top[1], back[1], 0, right[2], top[2], back[2], 0, -dot(right, eye), -dot(top, eye), -dot(back, eye), 1]);
};

/** Ống kính: `tall` là góc mở dọc (radian); `shift` dời tâm hình theo nửa khung (1 = nửa bề ngang, nửa bề cao). */
export const lens = (tall: number, aspect: number, near: number, far: number, shift: readonly [number, number] = [0, 0]): Mat4 => {
  const f = 1 / Math.tan(tall / 2);
  return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, -shift[0], -shift[1], (far + near) / (near - far), -1, 0, 0, (2 * far * near) / (near - far), 0]);
};

/** Điểm trong không gian rơi vào đâu trên khung hình: x, y từ 0 tới 1, gốc ở góc trên bên trái; số thứ ba là khoảng cách tới máy. */
export const onScreen = (m: Mat4, [x, y, z]: Vec3): Vec3 => {
  const w = m[3] * x + m[7] * y + m[11] * z + m[15];
  return [((m[0] * x + m[4] * y + m[8] * z + m[12]) / w) * 0.5 + 0.5, 0.5 - ((m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * 0.5, w];
};
