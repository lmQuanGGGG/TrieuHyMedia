import { Archivo, Noto_Sans_SC } from "next/font/google";

/** Phông duy nhất của trang: bản hẹp cho tiêu đề, bản thường cho đoạn văn (trục wdth), đủ dấu tiếng Việt. */
export const mainFont = Archivo({
  variable: "--font-archivo",
  subsets: ["latin", "latin-ext", "vietnamese"],
  axes: ["wdth"],
  display: "swap",
});

/** Archivo không có chữ Hán; phông này chỉ được tải khi trang có chữ Hán. */
export const hanFont = Noto_Sans_SC({
  variable: "--font-noto-sans-sc",
  weight: "variable",
  display: "swap",
  preload: false,
});
