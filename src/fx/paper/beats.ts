/** Mười nhịp của trang dịch vụ: mở trang, tám dịch vụ, lời kết. Tách khỏi cảnh vẽ để trang không phải tải cả cảnh mới biết nhịp. */
export const BEATS = 10;
export const beat = (i: number) => i / (BEATS - 1);
/** Quãng hiện chữ của nhịp thứ i. */
export const spoken = (i: number): readonly [number, number] => [i === 0 ? -1 : beat(i - 0.24), i === BEATS - 1 ? 2 : beat(i + 0.24)];
