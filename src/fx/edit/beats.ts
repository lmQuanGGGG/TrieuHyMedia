import type { Span } from "../ease";

// Nhịp của phòng dựng phim: cả căn phòng, máy tới bàn, mười lăm buổi học, rồi máy đi hẳn vào màn hình.

export const COUNT = 15;
const FROM = 0.106, TO = 0.914;
/** Buổi thứ `i` (từ 0) bắt đầu ở tiến độ này. */
export const lesson = (i: number) => FROM + ((TO - FROM) * i) / COUNT;
/** Quãng chữ của buổi `i` có trên màn hình. */
export const spoken = (i: number): Span => [lesson(i) + 0.001, lesson(i + 1) - 0.001];

export const OPEN: Span = [0, 0.04];
export const INTRO: Span = [0.052, 0.1];
/** Máy đi từ cuối phòng tới bàn; cũng trong lúc đó cuốn phim đã xong tua ngược về buổi đầu. */
export const COME: Span = [0.012, 0.1];
/** Máy đi vào màn hình. */
export const PUSH: Span = [0.922, 0.964];
export const END: Span = [0.956, 1];
