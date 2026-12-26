// Nhịp của khu màn nhung, tách khỏi cảnh vẽ để phần chữ dùng chung mà không kéo cả cảnh theo.
import { mix } from "../ease";

/** Quãng chữ hiện ra, sau khi màn đã khép gần xong. */
export const READ = [0.37, 0.47] as const;
/** Lúc màn hình ứng dụng thứ i bắt đầu vuốt lên. */
export const screenAt = (i: number, count: number) => mix(0.6, 1, i / count);
