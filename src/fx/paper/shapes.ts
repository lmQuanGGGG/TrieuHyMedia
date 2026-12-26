import { clamp01, mix, smooth } from "../ease";
import { place, times, type Vec3 } from "../space";

// Tám hình của cùng một tờ giấy. Mỗi hình là một hàm (u, v) → điểm trong không gian: u chạy ngang tờ giấy, v từ đầu xuống chân.
// Đơn vị: tờ giấy rộng 1.4, cao 2. Trục y hướng lên, mặt bàn là y = 0.

export const ACROSS = 113, DOWN = 145;

type Form = {
  at: (u: number, v: number) => Vec3;
  /** Xoay cả hình (radian) rồi dời. */
  turn?: Vec3;
  move?: Vec3;
  /** Khoảng hở so với mặt bàn. */
  lift?: number;
};

const TAU = Math.PI * 2;
const zig = (t: number) => 1 - Math.abs((t % 2) - 1);

const flat: Form = {
  at: (u, v) => {
    const x = (u - 0.5) * 1.4, z = (v - 0.5) * 2, corner = Math.max(0, u + (1 - v) - 1.45) * 0.62, near = Math.max(0, 1 - u + v - 1.6) * 0.5;
    return [x - corner * 0.2, corner * corner * 2.3 + near * near * 1.6 + 0.012 * Math.sin(u * 5 + v * 3), z];
  },
  turn: [0, -0.42, 0],
};
const map: Form = {
  at: (u, v) => {
    const wide = 0.93, ridge = zig(u * 6) * 0.115, fold = zig(v * 4) * 0.045;
    return [(u - 0.5) * 1.4 * wide, 0.02 + ridge + fold, (v - 0.5) * 2 * 0.95];
  },
  turn: [0.5, -0.34, 0],
};
const horn: Form = {
  at: (u, v) => {
    const a = (u - 0.5) * TAU * 1.004, r = mix(0.13, 0.66, v ** 1.25), s = (v - 0.5) * 1.75;
    return [s, r * Math.sin(a), r * Math.cos(a)];
  },
  turn: [-0.34, 0.42, 0.26],
  lift: 0.14,
};
const book: Form = {
  at: (u, v) => {
    const side = u < 0.5 ? -1 : 1, s = Math.abs(u - 0.5) * 2, x = side * 0.7 * (s * 0.94 + 0.06 * Math.sin(s * Math.PI));
    return [x, 0.03 + 0.24 * Math.sin(Math.PI * s ** 0.62) * (1 - s * 0.45) + s * 0.03, (v - 0.5) * 1.72];
  },
  turn: [0.42, -0.26, 0],
};
const screen: Form = {
  at: (u, v) => {
    const x = (u - 0.5) * 1.4, bow = (1 - (2 * u - 1) ** 2) * 0.05, stand = 1.3;
    const t = smooth(clamp01((v - 0.52) / 0.1 + 0.5));
    const up: Vec3 = [x, 0.04 + (0.52 - v) * 2.1 * Math.sin(stand), -0.35 - (0.52 - v) * 2.1 * Math.cos(stand) - bow], low: Vec3 = [x, 0.012, -0.35 + (v - 0.52) * 1.7];
    return [x, mix(Math.max(0.012, up[1]), low[1], t), mix(up[2], low[2], t)];
  },
  turn: [0, -0.36, 0],
};
const fan: Form = {
  at: (u, v) => {
    const pleats = 18, a = (u - 0.5) * 2.45, r = mix(1.52, 0.2, v), wave = (zig(u * pleats) - 0.5) * 0.14 * (r / 1.52);
    return [r * Math.sin(a), r * Math.cos(a), wave + 0.12 * Math.cos(a * 1.2)];
  },
  turn: [-0.16, -0.3, 0],
};
const dart: Form = {
  at: (u, v) => {
    const side = u < 0.5 ? -1 : 1, s = Math.abs(u - 0.5) * 2, t = Math.max(0.004, 1 - v) ** 0.92, z = (0.5 - t) * 2.1, wing = 0.86 * t, keel = 0.3 * Math.min(1, t * 1.7), root = 0.27;
    let x = side * (0.012 + 0.045 * (s / root) * t), y = -keel * (1 - s / root), back = z;
    if (s >= root) {
      const k = (s - root) / (1 - root);
      x = side * (0.057 * t + wing * k);
      y = 0.1 * k * t + 0.03 * Math.sin(k * Math.PI) * t;
      back = z - 0.1 * k * t;
    }
    // Nghiêng cánh để mặt trên quay về phía người xem.
    const bank = 0.62;
    return [x * Math.cos(bank) - y * Math.sin(bank), x * Math.sin(bank) + y * Math.cos(bank), back];
  },
  turn: [-0.34, 1.98, 0],
  lift: 0.42,
};
const phone: Form = {
  at: (u, v) => {
    const s = (u - 0.5) * 1.4, edge = 0.56, over = Math.max(0, Math.abs(s) - edge), x = Math.sign(s) * (Math.min(Math.abs(s), edge) + 0.02 * smooth(clamp01(over / 0.04))), bow = 0.045 * (1 - (x / edge) ** 2);
    return [x, (1 - v) * 2, bow - over * 0.9 - 0.02 * smooth(clamp01(over / 0.03))];
  },
  turn: [-0.06, -0.38, 0],
  lift: 0.01,
};
const cup: Form = {
  at: (u, v) => {
    const a = (u - 0.5) * TAU * 1.01, r = mix(0.6, 0.43, v) + (u > 0.995 ? 0.004 : 0), rim = Math.max(0, 0.045 - v) * 0.9;
    return [(r + rim) * Math.sin(a), (1 - v) * 1.42, (r + rim) * Math.cos(a)];
  },
  turn: [0, -0.06, 0],
};
const blank: Form = {
  at: (u, v) => [(u - 0.5) * 1.4, (0.5 - v) * 2, 0.09 * Math.sin(u * 3.1 + v * 1.7) + 0.06 * (v - 0.4) ** 2],
  turn: [-0.26, -0.34, 0.03],
  lift: 0.05,
};

/** Thứ tự các hình: tờ giấy lúc mở trang, tám dịch vụ theo đúng thứ tự trong company.services, rồi tờ giấy trắng lúc kết. */
export const FORMS: readonly Form[] = [flat, map, horn, book, screen, fan, dart, phone, cup, blank];

/** Toạ độ mọi điểm của một hình, xếp theo hàng, mỗi điểm bốn số cho vừa một điểm ảnh của texture. */
export function points({ at, turn = [0, 0, 0], move = [0, 0, 0], lift = 0 }: Form): Float32Array {
  const out = new Float32Array(ACROSS * DOWN * 4), m = times(place(move), place([0, 0, 0], turn));
  let low = Infinity;
  for (let j = 0; j < DOWN; j += 1) for (let i = 0; i < ACROSS; i += 1) {
    const [x, y, z] = at(i / (ACROSS - 1), j / (DOWN - 1)), k = (j * ACROSS + i) * 4;
    for (let c = 0; c < 3; c += 1) out[k + c] = m[c] * x + m[4 + c] * y + m[8 + c] * z + m[12 + c];
    low = Math.min(low, out[k + 1]);
  }
  for (let k = 1; k < out.length; k += 4) out[k] += lift + 0.006 - low;
  return out;
}
