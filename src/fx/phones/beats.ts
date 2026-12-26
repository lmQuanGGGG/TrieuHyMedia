/** Nhịp của dãy điện thoại: mở đầu nhìn cả dãy, rồi dừng trước từng máy. */
export const OVERVIEW = [-1, 0.19] as const;
export const COUNT = 5;
export const stop = (i: number) => 0.31 + (i * 0.66) / (COUNT - 1);
