import type { Span } from "../ease";

/** Ảnh nổi dần dưới đèn đỏ, rồi bật đèn trắng, rồi máy đi dọc bồn rửa ảnh. */
export const GROW: Span = [0.05, 0.4];
export const LAMP: Span = [0.42, 0.485];
export const PAN: Span = [0.6, 0.985];
/** Khối chữ tắt khi máy bắt đầu đi. */
export const WORDS: Span = [-1, 0.6];
