import { Playfair_Display, Water_Brush } from "next/font/google";

/** Font cọ viết tay cho các tiêu đề lớn (trang Tin tức, trang Khóa học). */
export const brushFont = Water_Brush({
  variable: "--font-brush",
  weight: "400",
  subsets: ["latin", "vietnamese"],
  display: "swap",
});

/** Serif kiểu Didone cho bài 20/11, đồng bộ với thiệp tri ân. */
export const playfairFont = Playfair_Display({
  variable: "--font-td-serif",
  subsets: ["latin", "vietnamese"],
  style: ["normal", "italic"],
  display: "swap",
});
