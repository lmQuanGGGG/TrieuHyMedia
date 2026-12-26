let drawn: HTMLCanvasElement | undefined;

/** Vài cành lá thưa, vẽ một lần lên canvas (cả trang dùng chung) rồi để card đồ hoạ làm nhoè. Lặp lại được theo cả hai chiều. */
export function branches(): HTMLCanvasElement {
  if (drawn) return drawn;
  const canvas = drawn = document.createElement("canvas"), size = 512;
  canvas.width = canvas.height = size;
  const paint = canvas.getContext("2d");
  if (!paint) return canvas;
  paint.fillStyle = "#000";
  paint.fillRect(0, 0, size, size);
  paint.fillStyle = paint.strokeStyle = "#fff";
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const leaf = (x: number, y: number, turn: number, long: number) => {
    for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
      paint.save();
      paint.translate(x + dx, y + dy);
      paint.rotate(turn);
      paint.beginPath();
      paint.moveTo(0, 0);
      paint.quadraticCurveTo(long * 0.45, -long * 0.24, long, 0);
      paint.quadraticCurveTo(long * 0.45, long * 0.24, 0, 0);
      paint.fill();
      paint.restore();
    }
  };
  for (const [x0, y0, turn0, count] of [[40, 90, 0.5, 11], [300, 330, -0.35, 9]] as const) {
    let x = x0, y = y0, turn = turn0;
    for (let i = 0; i < count; i += 1) {
      leaf(x, y, turn + (i % 2 ? 0.9 : -0.8) + (random() - 0.5) * 0.5, 44 + random() * 26);
      x += Math.cos(turn) * 24;
      y += Math.sin(turn) * 24;
      turn += (random() - 0.45) * 0.2;
    }
  }
  return canvas;
}
