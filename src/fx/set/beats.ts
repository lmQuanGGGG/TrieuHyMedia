import type { Span } from "../ease";

// Nhịp của phim trường: mở ra đủ đèn, đèn tắt lần lượt, máy đi trong bóng tối tới từng góc rồi góc đó bật đèn, cuối cùng lùi ra thấy cả phòng sáng.

export const COUNT = 5;
/** Lúc từng ngọn tắt ở đầu cảnh; ngọn cuối tắt trước. */
export const OFF = [0.086, 0.08, 0.073, 0.066, 0.059] as const;
export const OPEN: Span = [0, 0.05];
/** Năm chấm đèn chỉ hiện khi chữ mở trang đã tan, vì hai thứ đứng cùng một chỗ. */
export const DOTS: Span = [0.044, 1.1];
export const TEAM: Span = [0.086, 0.168];

const FIRST = 0.17, STEP = 0.147;
/** Máy tới góc thứ `i`. */
export const arrive = (i: number) => FIRST + STEP * (i + 0.42);
/** Đèn góc thứ `i` bật. */
export const turn = (i: number) => FIRST + STEP * (i + 0.47);
export const leave = (i: number) => FIRST + STEP * (i + 1);
/** Chữ của góc thứ `i`: hiện cùng lúc đèn bật, tan khi máy đi. */
export const say = (i: number): Span => [turn(i) - 0.004, leave(i) + 0.004];
export const GOAL: Span = [0.94, 1];
