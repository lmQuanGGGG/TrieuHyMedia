import type { Mat4, Vec3 } from "./space";

/**
 * Dán một khối HTML thật lên một mặt phẳng trong cảnh, để chữ vẫn chọn được, dịch được và nét ở mọi cỡ màn hình.
 * Điểm (u, v) px của khối nằm ở `corner + right·u + down·v` trong không gian, chiếu qua máy quay `m` ra khung `width`x`height`.
 * Khối cần `position: absolute; left: 0; top: 0; transform-origin: 0 0`. Trả về false (và ẩn khối) khi mặt phẳng ra sau máy quay.
 */
export function printOn(element: HTMLElement, m: Mat4, corner: Vec3, right: Vec3, down: Vec3, width: number, height: number): boolean {
  const column = ([a, b, c]: Vec3, one: number) => {
    const x = m[0] * a + m[4] * b + m[8] * c + m[12] * one, y = m[1] * a + m[5] * b + m[9] * c + m[13] * one, w = m[3] * a + m[7] * b + m[11] * c + m[15] * one;
    return [(x + w) * 0.5 * width, (w - y) * 0.5 * height, w];
  };
  const u = column(right, 0), v = column(down, 0), o = column(corner, 1), far = u[2] * element.offsetWidth, low = v[2] * element.offsetHeight;
  if (Math.min(o[2], o[2] + far, o[2] + low, o[2] + far + low) < 0.3) {
    element.style.visibility = "hidden";
    return false;
  }
  const n = (value: number) => (value / o[2]).toFixed(7);
  element.style.visibility = "visible";
  element.style.transform = `matrix3d(${n(u[0])},${n(u[1])},0,${n(u[2])},${n(v[0])},${n(v[1])},0,${n(v[2])},0,0,1,0,${n(o[0])},${n(o[1])},0,1)`;
  return true;
}
