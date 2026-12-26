import type { Span } from "../ease";

// Kịch bản khu "một ngày ở nhà Hỷ Garden". Cả phần hình lẫn phần chữ cùng đọc các mốc này.

/** Lời mở đầu đứng cạnh ngôi nhà tới lúc này thì tan. */
export const HELLO = 0.1;
/** Lúc máy dừng ở từng nơi: quán, văn phòng, tầng trên, sân vườn. */
export const STOPS: readonly Span[] = [[0.19, 0.325], [0.385, 0.5], [0.565, 0.68], [0.83, 0.915]];
/** Từ đây trời sẩm, chữ đổi sang màu sáng. */
export const DUSK = 0.765;
/** Đêm xuống, nhìn lại cả nhà sáng đèn. */
export const NIGHT = 0.955;
