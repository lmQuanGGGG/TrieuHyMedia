import type { Span } from "../ease";

// Nhịp của biển chỉ đường: đứng nhìn cả cây cột, rồi đi vòng quanh cột tới từng tấm bảng.
export const TITLE: Span = [0, 0.2];
export const STOPS: readonly Span[] = [[0.25, 0.46], [0.5, 0.71], [0.75, 1]];
