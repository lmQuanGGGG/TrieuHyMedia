// Nhịp của phòng chiếu, tách khỏi cảnh vẽ để phần chữ dùng chung mà không kéo cả cảnh theo.
import { mix } from "../ease";

/** Quãng đèn tường hạ xuống và màn hình sáng lên. */
export const DIM = [0.09, 0.27] as const;
/** Quãng chữ hiện ra, lúc máy đã tới hàng ghế giữa. */
export const READ = [0.4, 0.5] as const;
/** Lúc màn hình ứng dụng thứ i bắt đầu vuốt lên. */
export const screenAt = (i: number, count: number) => mix(0.6, 1, i / count);
