import type { CSSProperties } from "react";

// Ảnh chờ của một cảnh cuộn: tấm chụp đúng khung đầu của cảnh, nằm dưới canvas cho tới lúc cảnh vẽ xong và hiện dần lên. Mỗi người xem chỉ tải một tấm.
//
// Muốn hình không phình hay co lại đúng lúc đó thì phải chọn tấm theo cách ống kính giữ khung khi màn đổi khổ (dòng tính góc nhìn trong scene.ts của từng cảnh):
//   cảnh giữ nguyên bề cao thì lấy tấm rộng hơn màn, bị xén hai bên;
//   cảnh giữ nguyên bề ngang thì lấy tấm hẹp hơn màn, bị xén trên dưới.
// Lấy nhầm phía thì object-fit: cover phóng tấm lên, to hơn cảnh đúng bằng tỉ lệ giữa hai khổ. Mỗi cảnh giữ khung một kiểu nên có danh sách riêng.

/** Phải khớp với điều kiện chạy cảnh trong stage.css và stage.ts. */
const LIVE = "(prefers-reduced-motion: no-preference) and (min-height: 541px)";

/** Chụp lại tấm nào mà giữ tên tệp thì tăng số này: máy từng vào trang còn giữ tấm cũ, địa chỉ không đổi thì lần sau vẫn thấy tấm cũ. */
const SHOT = 2;

/**
 * Tấm nào cho màn nào: [khổ của tấm, khổ màn lớn nhất còn dùng tấm đó]. Khổ là rộng chia cao × 100, xếp từ hẹp tới rộng; tấm cuối cho mọi màn rộng hơn.
 * Cảnh đổi sang bố cục dọc khi khổ dưới 80. Điện thoại báo khổ lúc thanh địa chỉ còn hiện, lớn hơn khung dính tới 15%: khung 52 báo là 56 tới 59, khung 60 báo là 68.
 */
export type Shapes = readonly (readonly [shape: number, most?: number])[];

type Props = {
  /** Thư mục có đủ các tấm trong `shapes`, tên tệp là khổ của tấm. */
  at: string;
  shapes: Shapes;
  /** Điểm đứng yên của ống kính khi khung đổi khổ, ngang rồi dọc; tấm bị xén quanh đúng điểm này. Bỏ trống là giữa khung. */
  hold?: readonly [wide: string, tall?: string];
  /** Hình của bản tĩnh, ngang rồi dọc, khi khu vẫn bày hình lúc tắt chuyển động. */
  flat?: readonly [wide: string, tall?: string];
  alt?: string;
  /** Khu mở đầu trang: tải ngay. */
  first?: boolean;
};

export function Still({ at, shapes, hold, flat, alt = "", first }: Props) {
  const shot = (shape: number): string => `${at}/${shape}.webp?v=${SHOT}`;
  const [wide, tall] = flat ?? [shot(shapes[shapes.length - 1][0])];
  return (
    <picture>
      {shapes.map(([shape, most]) => <source key={shape} media={most ? `${LIVE} and (max-aspect-ratio: ${Math.round(most * 10)}/1000)` : LIVE} srcSet={shot(shape)} />)}
      {tall && <source media="(max-aspect-ratio: 4/5)" srcSet={tall} />}
      <img className="stage-still" src={wide} alt={alt} loading={first ? "eager" : "lazy"} fetchPriority={first ? "high" : "auto"} style={hold && ({ "--hold": hold[0], "--hold-tall": hold[1] ?? hold[0] } as CSSProperties)} />
    </picture>
  );
}
