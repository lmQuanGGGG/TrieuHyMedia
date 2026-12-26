import type { Span } from "../ease";

// Nhịp của khu hai tấm thiệp, tính theo tiến độ cuộn 0..1. Trang dùng để hẹn giờ cho chữ, cảnh dùng để dời máy và mở thiệp.

/** Máy dời tới thiệp thứ nhất, thiệp thứ hai, rồi tới khung phim giữa hai vế câu đối. */
export const GO: readonly Span[] = [[0.06, 0.185], [0.37, 0.49], [0.68, 0.805]];
/** Bìa hai tấm thiệp mở ra; bìa thứ nhất khép lại khi máy rời đi. */
export const OPEN: readonly Span[] = [[0.095, 0.235], [0.4, 0.54]];
export const SHUT: Span = [0.375, 0.47];
/** Lúc chữ của từng phần hiện. */
export const READ: readonly Span[] = [[0.2, 0.375], [0.505, 0.685], [0.79, 2]];
/** Hai dải giấy đỏ thả xuống. */
export const UNROLL: Span = [0.715, 0.875];
/** Chỗ dừng cho các liên kết neo. */
export const REST = [0.29, 0.6, 0.94] as const;
