import { mix } from "./ease";

const drawn = new Map<number, HTMLCanvasElement>();

/** Nhiễu mịn lặp được, bốn kênh bốn mẫu khác nhau: vân bê tông, vết ố, thớ gạch. Tính một lần, cả trang dùng chung. */
export function clouds(size = 256): HTMLCanvasElement {
  const ready = drawn.get(size);
  if (ready) return ready;
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  drawn.set(size, canvas);
  canvas.width = canvas.height = size;
  if (!pen) return canvas;
  const image = pen.createImageData(size, size);
  let seed = 19;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let channel = 0; channel < 3; channel += 1) {
    const total = new Float32Array(size * size);
    for (let cells = 8, power = 0.5; cells <= 128; cells *= 2, power *= 0.55) {
      const grid = Float32Array.from({ length: cells * cells }, random), step = size / cells;
      for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
        const gx = x / step, gy = y / step, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
        const pick = (i: number, j: number) => grid[((iy + j) % cells) * cells + ((ix + i) % cells)];
        total[y * size + x] += power * mix(mix(pick(0, 0), pick(1, 0), sx), mix(pick(0, 1), pick(1, 1), sx), sy);
      }
    }
    for (let i = 0; i < total.length; i += 1) image.data[i * 4 + channel] = Math.min(255, Math.max(0, (total[i] / 1.05 - 0.22) * 1.8 * 255));
  }
  for (let i = 0; i < size * size; i += 1) image.data[i * 4 + 3] = 255;
  pen.putImageData(image, 0, 0);
  return canvas;
}
