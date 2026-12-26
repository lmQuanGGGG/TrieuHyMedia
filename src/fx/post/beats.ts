import type { Span } from "../ease";

// Hộp thư trước cổng: nắp bật lên, lá thư trượt ra, bay về phía người xem, bung hai nếp gấp rồi phủ kín khung.
// Từ FILL[1] trở đi khung chỉ còn mặt giấy trơn, để phần điền thông tin bên dưới trồi lên ngay trên đó.
export const FLAP: Span = [0.05, 0.15];
export const SLIDE: Span = [0.09, 0.25];
export const FLY: Span = [0.21, 0.44];
export const OPEN: Span = [0.33, 0.56];
export const FILL: Span = [0.52, 0.73];
