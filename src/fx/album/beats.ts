import type { Span } from "../ease";

// Cuốn sổ ảnh: bìa cứng rồi bốn tờ. Lật xong tờ thứ i thì hiện ra cặp trang i + 1.
/** Số tờ, kể cả bìa. */
export const LEAVES = 5;
/** Quãng lật của tờ thứ i; ở giữa là lúc đứng yên cho người ta xem ảnh. */
export const TURN = (i: number): Span => [0.075 + i * 0.176, 0.075 + i * 0.176 + 0.092];
/** Màn dọc chỉ thấy một trang: giữa hai lần lật, máy lia từ trang trái sang trang phải. */
export const SLIDE = (i: number): Span => [TURN(i)[1] + 0.026, TURN(i)[1] + 0.066];
