export const COUNT = 7;
/** Chỗ kính lúp dừng trên dải phim thứ i. */
export const stop = (i: number) => 0.17 + i * 0.131;
/** Quãng hiện chữ của mỗi dải. */
export const spoken = (i: number) => [stop(i) - 0.046, i === COUNT - 1 ? 2 : stop(i) + 0.05] as const;
