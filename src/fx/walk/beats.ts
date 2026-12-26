/** Một cú máy đi khắp quán: sân vườn → qua cửa kính vào góc cà phê → lên tầng trên → xuyên tường sang văn phòng. */
export const MOVES = { enter: [0.11, 0.31], rise: [0.45, 0.61], cross: [0.75, 0.9] } as const;
/** Quãng hiện chữ ở từng chỗ dừng. */
export const STOPS = [[0.135, 0.205], [0.315, 0.46], [0.61, 0.76], [0.9, 2]] as const;
