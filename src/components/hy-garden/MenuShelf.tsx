import { whole } from "@/src/lib/keep";
import { DRINKS } from "./drinks";

export type ShelfGroup = { id: string; title: string; items: { code: string; name: string; price: string; image: string }[] };

/** Thực đơn là một kệ gỗ dài: mỗi nhóm mở đầu bằng tấm bảng nhỏ, mỗi món đứng trên kệ với thẻ giấy ghi tên và giá. Hiệu ứng nằm trọn trong CSS. */
export function MenuShelf({ groups, note }: { groups: readonly ShelfGroup[]; note: string }) {
  const starts = groups.map((_, i) => groups.slice(0, i).reduce((sum, group) => sum + group.items.length + 1, 0));
  const total = groups.reduce((sum, group) => sum + group.items.length + 1, 0);

  return (
    <div className="shelf">
      {groups.map((group, g) => (
        <section className="shelf-group" key={group.id} aria-labelledby={`menu-${group.id}`}>
          <div className="shelf-cell shelf-cell--sign" style={{ "--i": starts[g] }}>
            <span className="shelf-plank" aria-hidden="true" />
            <h3 className="shelf-sign" id={`menu-${group.id}`}><span>{whole(group.title)}</span></h3>
          </div>
          <ul className="shelf-items">
            {group.items.map((item, i) => {
              const [width, height, size, tint] = DRINKS[item.image];
              return (
                <li className="shelf-cell" key={item.code} style={{ "--i": starts[g] + i + 1, "--size": size, "--ratio": width / height, "--tint": tint }}>
                  <span className="shelf-plank" aria-hidden="true" />
                  <span className="shelf-drink">
                    {/* eslint-disable-next-line @next/next/no-img-element -- ảnh đã cắt và nén sẵn đúng cỡ hiển thị */}
                    <img src={`/fx/shelf/${item.image}.webp`} alt={item.name} width={width} height={height} loading="lazy" />
                  </span>
                  <div className="shelf-tag">
                    <h4>{whole(item.name)}</h4>
                    <p><strong>{item.price}</strong><span>{item.code}</span></p>
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      ))}
      <div className="shelf-cell shelf-cell--note" style={{ "--i": total }}>
        <span className="shelf-plank" aria-hidden="true" />
        <p className="shelf-note">{note}</p>
      </div>
    </div>
  );
}
