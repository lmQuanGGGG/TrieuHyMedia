/** Các thẻ từ vựng; hình lấy từ phim lớp cô Sarah, chữ tiếng Anh giữ nguyên ở mọi ngôn ngữ. */
export const CARDS = ["Hello", "Listen", "Write", "Think", "Help", "Smile"] as const;
/** Thẻ thứ i lật xong ở đây. */
export const flip = (i: number) => 0.13 + i * 0.15;
