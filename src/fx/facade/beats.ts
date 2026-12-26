/** Nhịp của khu nhà đêm: ô cửa cận cảnh → 15 ô sáng đèn → cả toà nhà kéo rèm → một ô mở rèm sau cùng. */
export const NIGHT = { free: [0.17, 0.36], all: [0.47, 0.64], near: [0.7, 0.84], lift: [0.8, 0.93] } as const;
/** Quãng hiện chữ của ba cách xem. */
export const WAYS = [[0.27, 0.45], [0.53, 0.69], [0.8, 2]] as const;
