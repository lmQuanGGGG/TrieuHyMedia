// Mọi thứ của buổi 27/9 treo trên một sợi dây: tấm vải chiếu phim, tờ giấy kể chuyện, bảy tấm ảnh, tờ lịch trình.
// Toạ độ trên tường: x sang phải, y lên trên, gốc ở giữa khung hình lúc mở đầu.

export type Hung = {
  kind: "cloth" | "sheet" | "print";
  /** Ảnh thứ mấy, hoặc khối chữ nào in trên tờ giấy. */
  n: number;
  /** Tâm theo chiều ngang, bề rộng, bề cao (tính cả lề giấy). */
  x: number;
  wide: number;
  high: number;
  /** Dây trên hay dây dưới; màn ngang chỉ có một dây. */
  row: 0 | 1;
};
/** Tỉ lệ ngang trên cao của từng tấm ảnh. Bề rộng và chỗ treo tự tính theo đây, nên thêm bớt ảnh hay đổi hướng ảnh chỉ cần sửa dòng này. */
const SHAPES = [1.5, 1.4724, 0.6667, 0.6667, 0.6667, 0.6667, 1.4634] as const;
export type Plan = {
  hung: readonly Hung[];
  /** Độ cao của từng dây. */
  lines: readonly number[];
  /** Lề giấy quanh ảnh, lề dưới để ghi chú thích, cỡ chữ chú thích. */
  rim: number;
  foot: number;
  type: number;
  /** Chỗ sơn dòng tựa bộ ảnh lên tường: mép trái, mép trên, bề ngang. */
  heading: readonly [number, number, number];
  /** Tâm khung hình khi dừng lại. */
  last: number;
};

const shot = (n: number, x: number, wide: number, row: 0 | 1, rim: number, foot: number): Hung => ({ kind: "print", n, x: x + wide / 2, wide, high: (wide - rim * 2) / SHAPES[n] + rim + foot, row });

function across(): Plan {
  const rim = 0.02, foot = 0.088, gap = 0.085, hung: Hung[] = [{ kind: "cloth", n: 0, x: 0.44, wide: 0.95, high: 0.525, row: 0 }];
  let x = 1.08;
  hung.push({ kind: "sheet", n: 0, x: x + 0.34, wide: 0.68, high: 0.86, row: 0 });
  x += 0.68 + 0.14;
  const from = x;
  SHAPES.forEach((shape, n) => {
    const wide = shape > 1 ? 0.70 : 0.45;
    hung.push(shot(n, x, wide, 0, rim, foot));
    x += wide + gap;
  });
  hung.push({ kind: "sheet", n: 1, x: x + 0.05 + 0.31, wide: 0.62, high: 0.86, row: 0 });
  return { hung, lines: [0.43], rim, foot, type: 0.0262, heading: [from, -0.235, 1.48], last: x + 0.05 + 0.31 };
}
function down(): Plan {
  const rim = 0.018, foot = 0.125, hung: Hung[] = [{ kind: "cloth", n: 0, x: 0, wide: 0.74, high: 0.414, row: 0 }, { kind: "sheet", n: 0, x: 0.82, wide: 0.74, high: 1.2, row: 0 }];
  // Tấm chẵn treo dây trên, tấm lẻ treo dây dưới, sau dòng tựa.
  const next: [number, number] = [1.27, 1.94];
  SHAPES.forEach((shape, n) => {
    const row = n % 2 === 0 ? 0 : 1, wide = shape > 1 ? 0.66 : 0.39;
    hung.push(shot(n, next[row], wide, row, rim, foot));
    next[row] += wide + (row ? 0.08 : 0.07);
  });
  const last = Math.max(...next) + 0.37;
  hung.push({ kind: "sheet", n: 1, x: last, wide: 0.74, high: 1.1, row: 0 });
  return { hung, lines: [0.6, -0.22], rim, foot, type: 0.0305, heading: [1.27, -0.27, 0.6], last };
}
export const ACROSS = across(), DOWN = down();
/** Quãng cuộn máy đi dọc dây. */
export const GO = [0.1, 0.95] as const;
