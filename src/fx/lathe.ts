// Vật tròn xoay: vẽ nửa đường viền rồi quay quanh trục y. Dùng cho kính lúp, bút, trống, đinh tán…

export type Lathe = { data: number[]; index: number[] };
/** Một điểm trên đường viền: bán kính, độ cao, nhãn vật liệu của đoạn bắt đầu từ điểm này. */
export type Rim = readonly [r: number, y: number, kind?: number];

/** Thêm một vật vào `into`. Mỗi đỉnh: vị trí (3), pháp tuyến (3), góc quanh trục 0..1 và chỗ trên đường viền (2), nhãn vật liệu (1). `round` thì pháp tuyến lượn mượt qua các đoạn cùng vật liệu. */
export function lathe(into: Lathe, path: readonly Rim[], around = 96, round = false) {
  const face = path.slice(1).map(([r, y], i) => {
    const dr = r - path[i][0], dy = y - path[i][1], size = Math.hypot(dr, dy) || 1;
    return [dy / size, -dr / size] as const;
  });
  const bend = (i: number, j: number): readonly [number, number] => {
    const a = face[i], b = face[j];
    if (!round || !b || (path[i][2] ?? 0) !== (path[j][2] ?? 0)) return a;
    const x = a[0] + b[0], y = a[1] + b[1], size = Math.hypot(x, y) || 1;
    return [x / size, y / size];
  };
  for (let i = 0; i + 1 < path.length; i += 1) {
    const [r0, y0, kind = 0] = path[i], [r1, y1] = path[i + 1], n0 = bend(i, i - 1), n1 = bend(i, i + 1), first = into.data.length / 9;
    for (let k = 0; k <= around; k += 1) {
      const u = k / around, c = Math.cos(u * 2 * Math.PI), s = Math.sin(u * 2 * Math.PI);
      into.data.push(r0 * c, y0, r0 * s, n0[0] * c, n0[1], n0[0] * s, u, i, kind, r1 * c, y1, r1 * s, n1[0] * c, n1[1], n1[0] * s, u, i + 1, kind);
      if (k > 0) {
        const at = first + k * 2;
        into.index.push(at - 2, at - 1, at, at, at - 1, at + 1);
      }
    }
  }
}
