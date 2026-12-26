// Tấm hộp bo góc, vát cạnh tròn: bảng, thanh gỗ, thẻ giấy dày… Tâm ở gốc, mặt trước quay về +z.

export type Slab = { data: number[]; index: number[] };

type Rim = { x: number; y: number; nx: number; ny: number };

/** Dựng khối từ đường viền: vát cạnh hai mặt, thành đứng ở giữa, bịt mặt trước và mặt sau. */
function extrude(into: Slab, outline: readonly Rim[], wide: number, high: number, thick: number, edge: number, kind: number) {
  const n = outline.length, steps = 4, rings: { inset: number; z: number; side: number; front: number }[] = [];
  for (let i = 0; i <= steps; i += 1) {
    const a = (i / steps) * (Math.PI / 2);
    rings.push({ inset: edge * (1 - Math.sin(a)), z: thick / 2 - edge * (1 - Math.cos(a)), side: Math.sin(a), front: Math.cos(a) });
  }
  for (let i = steps; i >= 0; i -= 1) rings.push({ ...rings[i], z: -rings[i].z, front: -rings[i].front });
  const point = (x: number, y: number, z: number, nx: number, ny: number, nz: number) => into.data.push(x, y, z, nx, ny, nz, x / wide + 0.5, y / high + 0.5, kind) / 9 - 1;
  const first = into.data.length / 9;
  for (const ring of rings) for (const p of outline) point(p.x - p.nx * ring.inset, p.y - p.ny * ring.inset, ring.z, p.nx * ring.side, p.ny * ring.side, ring.front);
  for (let r = 0; r + 1 < rings.length; r += 1) for (let i = 0; i < n; i += 1) {
    const a = first + r * n + i, b = first + r * n + ((i + 1) % n), c = a + n, d = b + n;
    into.index.push(a, c, b, b, c, d);
  }
  for (const [ring, z] of [[0, 1], [rings.length - 1, -1]] as const) {
    const middle = point(0, 0, rings[ring].z, 0, 0, z);
    for (let i = 0; i < n; i += 1) {
      const a = first + ring * n + i, b = first + ring * n + ((i + 1) % n);
      into.index.push(...(z > 0 ? [middle, a, b] : [middle, b, a]));
    }
  }
}

/**
 * Thêm một tấm vào `into`. Mỗi đỉnh: vị trí (3), pháp tuyến (3), u v trên mặt trước (2), nhãn vật liệu (1).
 * `round` là bán kính góc, `edge` là độ vát cạnh.
 */
export function slab(into: Slab, wide: number, high: number, thick: number, round: number, edge: number, kind: number, corner = 6) {
  const outline: Rim[] = [];
  for (const [sx, sy, from] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]] as const) for (let i = 0; i <= corner; i += 1) {
    const a = (from + i / corner) * (Math.PI / 2), nx = Math.cos(a), ny = Math.sin(a);
    outline.push({ x: sx * (wide / 2 - round) + nx * round, y: sy * (high / 2 - round) + ny * round, nx, ny });
  }
  extrude(into, outline, wide, high, thick, edge, kind);
}

/** Như `slab` nhưng theo một đa giác lồi bất kỳ, liệt kê ngược chiều kim đồng hồ quanh gốc: bảng mũi tên, thẻ cắt góc… `wide`, `high` chỉ để tính u v. */
export function plate(into: Slab, corners: readonly (readonly [x: number, y: number])[], wide: number, high: number, thick: number, round: number, edge: number, kind: number, corner = 5) {
  const count = corners.length, outward = corners.map(([x, y], i) => {
    const [x1, y1] = corners[(i + 1) % count], size = Math.hypot(x1 - x, y1 - y);
    return [(y1 - y) / size, (x - x1) / size] as const;
  });
  const outline = corners.flatMap(([x, y], i) => {
    const [ax, ay] = outward[(i + count - 1) % count], [bx, by] = outward[i], half = Math.sqrt((1 + ax * bx + ay * by) / 2), back = round / half, mx = (ax + bx) / (2 * half), my = (ay + by) / (2 * half);
    const from = Math.atan2(ay, ax), turn = Math.atan2(ax * by - ay * bx, ax * bx + ay * by);
    return Array.from({ length: corner + 1 }, (_, k): Rim => {
      const a = from + (turn * k) / corner, nx = Math.cos(a), ny = Math.sin(a);
      return { x: x - mx * back + nx * round, y: y - my * back + ny * round, nx, ny };
    });
  });
  extrude(into, outline, wide, high, thick, edge, kind);
}
