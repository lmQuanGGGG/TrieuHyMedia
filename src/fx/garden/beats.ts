import type { Span } from "../ease";

/** Quãng hiện chữ ở từng chỗ dừng: sân trước, góc cà phê, văn phòng, tầng trên. */
export const STOPS = [[0.175, 0.265], [0.425, 0.52], [0.685, 0.775], [0.905, 2]] as const satisfies readonly Span[];
/** Chữ mở trang tan hết trước khi máy bước vào sân. */
export const HEAD = 0.08;
