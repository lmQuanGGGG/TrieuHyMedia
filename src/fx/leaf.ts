import { mesh } from "./gl";

// Tờ giấy có bề dày, lật được và cong được: bìa thiệp, trang sách, ảnh in, dải giấy đỏ. Dùng chung lưới này, hình dạng do shader tính.
// Tờ nằm trên mặt y = 0, gáy ở x = 0, chiều cong chạy theo +x, chiều còn lại theo +z.

/** Mỗi đỉnh: chỗ trên tờ 0..1 (2), mặt trên +1 hay mặt dưới -1 (1), hướng ra của cạnh (2), loại mặt: 0 mặt trên, 1 mặt dưới, 2 cạnh (1). */
export function leafMesh(gl: WebGL2RenderingContext, across = 32, along = 2) {
  const data: number[] = [], index: number[] = [];
  const grid = (columns: number, rows: number, at: (u: number, v: number) => readonly number[], flip: boolean) => {
    const first = data.length / 6;
    for (let j = 0; j <= rows; j += 1) for (let i = 0; i <= columns; i += 1) {
      data.push(...at(i / columns, j / rows));
      if (!i || !j) continue;
      const d = first + j * (columns + 1) + i, c = d - 1, b = d - columns - 1, a = b - 1;
      index.push(...(flip ? [a, b, c, c, b, d] : [a, c, b, b, c, d]));
    }
  };
  grid(across, along, (u, v) => [u, v, 1, 0, 0, 0], false);
  grid(across, along, (u, v) => [u, v, -1, 0, 0, 1], true);
  for (const end of [0, 1]) {
    grid(across, 1, (u, v) => [u, end, v * 2 - 1, 0, end * 2 - 1, 2], end === 0);
    grid(1, along, (u, v) => [end, v, u * 2 - 1, end * 2 - 1, 0, 2], end === 1);
  }
  return mesh(gl, new Float32Array(data), new Uint32Array(index), [2, 1, 2, 1]);
}

/**
 * `leaf(on, side, rim, size, thick, bend, normal)`: điểm của tờ giấy trước khi đặt vào cảnh.
 * bend = (góc nhấc ở gáy, độ cong trên mỗi đơn vị dài, chỗ bắt đầu cong). Góc PI là lật hẳn sang trái.
 */
export const LEAF = `
layout(location = 0) in vec2 aOn;
layout(location = 1) in float aSide;
layout(location = 2) in vec2 aRim;
layout(location = 3) in float aFace;
vec3 leaf(vec2 on, float side, vec2 rim, vec2 size, float thick, vec3 bend, out vec3 normal) {
  float s = on.x * size.x, run = max(s - bend.z, 0.0), angle = bend.x + bend.y * run;
  vec2 first = vec2(cos(bend.x), sin(bend.x)), along = vec2(cos(angle), sin(angle));
  vec2 p = min(s, bend.z) * first + (abs(bend.y) < 0.002 ? run * first : vec2(along.y - first.y, first.x - along.x) / bend.y);
  vec3 up = vec3(-along.y, along.x, 0.0);
  normal = abs(rim.x) + abs(rim.y) > 0.5 ? vec3(along * rim.x, rim.y) : up * side;
  return vec3(p, on.y * size.y) + up * side * thick * 0.5;
}`;
