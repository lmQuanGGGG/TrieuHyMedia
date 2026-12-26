// Nhịp của khu kính mờ, tách khỏi cảnh vẽ để phần chữ dùng chung mà không kéo cả cảnh theo.

/** Quãng đầu dành cho dòng chữ viết sẵn trên kính. */
export const FIRST = 0.12;
/** Mỗi góc chiếm một quãng: lau, đứng xem, hơi nước phủ lại. */
export const viewSpan = (i: number, count: number): readonly [number, number] => {
  const size = (1 - FIRST) / count;
  return [i === 0 ? 0 : FIRST + size * i, i === count - 1 ? 1 : FIRST + size * (i + 1)];
};
