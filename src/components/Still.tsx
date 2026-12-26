// Ảnh chờ của một cảnh cuộn. Mỗi khổ màn một tấm chụp đúng khung đầu của cảnh, nên lúc cảnh vẽ xong hiện lên hình không co giãn; mỗi người xem chỉ tải một tấm.

/** Phải khớp với điều kiện chạy cảnh trong stage.css và stage.ts. */
const LIVE = "(prefers-reduced-motion: no-preference) and (min-height: 541px)";

/** Khổ của từng tấm (rộng chia cao, nhân 100) và khổ màn lớn nhất còn dùng tấm đó. Điện thoại báo khổ màn lúc thanh địa chỉ còn hiện, thấp hơn khung dính, nên hai mốc đầu lệch về phía trên. */
const SHAPES = [[48, "53/100"], [54, "69/100"], [75, "1/1"], [142, "153/100"], [160, "172/100"], [182, "194/100"], [206, null]] as const;

type Props = {
  /** Thư mục có đủ bảy tấm: 48.webp … 206.webp. */
  at: string;
  /** Hình của bản tĩnh, ngang rồi dọc, khi khu vẫn bày hình lúc tắt chuyển động. */
  flat?: readonly [wide: string, tall?: string];
  alt?: string;
  /** Khu mở đầu trang: tải ngay. */
  first?: boolean;
};

export function Still({ at, flat = [`${at}/160.webp`], alt = "", first }: Props) {
  const [wide, tall] = flat;
  return (
    <picture>
      {SHAPES.map(([shape, most]) => <source key={shape} media={most ? `${LIVE} and (max-aspect-ratio: ${most})` : LIVE} srcSet={`${at}/${shape}.webp`} />)}
      {tall && <source media="(max-aspect-ratio: 4/5)" srcSet={tall} />}
      <img className="stage-still" src={wide} alt={alt} loading={first ? "eager" : "lazy"} fetchPriority={first ? "high" : "auto"} />
    </picture>
  );
}
