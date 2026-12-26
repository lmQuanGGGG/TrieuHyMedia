/** Mười nhịp của trang dịch vụ: đầu kệ, tám món đồ nghề, cuối kệ còn trống. Tách khỏi cảnh vẽ để trang không phải tải cả cảnh mới biết nhịp. */
export const BEATS = 10;
export const beat = (i: number) => i / (BEATS - 1);
/** Quãng hiện chữ của nhịp thứ i. Hiện từ lúc món đồ đang trượt tới, tan trước khi nó trượt qua chỗ chữ đứng. */
export const spoken = (i: number): readonly [number, number] => [i === 0 ? -1 : beat(i - 0.42), i === BEATS - 1 ? 2 : beat(i + 0.32)];
/** Màn ngang: mặt kệ nằm ở đâu trên khung hình, tính từ mép trên. Chữ đứng trên kệ nên services.css cũng dùng số này. */
export const SHELF = 0.75;
