import type { Span } from "../ease";

/** Mười tấm ảnh múa lân, mỗi tiếng trống bật lên một tấm. */
export const COUNT = 10;
const FIRST = 0.1, STEP = 0.0815;
/** Lúc dùi chạm mặt trống lần thứ i; tiếng cuối cùng (i = COUNT) tung cả mười tấm ra quanh trống. */
export const hit = (i: number) => FIRST + i * STEP;
/** Quãng đọc chữ của tấm thứ i. */
export const READ = (i: number): Span => [hit(i) + STEP * 0.42, hit(i + 1) - STEP * 0.05];
export const TITLE: Span = [-1, FIRST - 0.01];
export const LAST: Span = [hit(COUNT) + STEP * 0.4, 2];
