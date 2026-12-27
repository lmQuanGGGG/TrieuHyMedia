"use client";

import Link from "next/link";
import { Arrow } from "@/src/components/Arrow";
import { Still } from "@/src/components/Still";
import { DUSK, HELLO, NIGHT, STOPS } from "@/src/fx/house/beats";
import type { Frame } from "@/src/fx/stage";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/house/scene").then((module) => module.default);

type Props = {
  eyebrow: string;
  title: string;
  description: string;
  note: string;
  cta: string;
  href: string;
  /** Bốn nơi theo đúng thứ tự máy đi qua, kèm ảnh thật cho bản không chuyển động. */
  rooms: readonly { label: string; photo: string }[];
};

/** Hỷ Garden: cả nhà thu lại trên nền giấy, mái nhấc lên để nhìn vào từng phòng, trời đi từ sáng tới tối. */
export function HouseStage({ eyebrow, title, description, note, cta, href, rooms }: Props) {
  const [name, rest] = title.split(" — ");
  const root = useStage<undefined>({
    make,
    data: undefined,
    onFrame: ({ p }: Frame) => {
      const tone = p > DUSK ? "dark" : "light", section = root.current;
      if (!section || section.dataset.tone === tone) return;
      section.dataset.tone = tone;
      section.classList.toggle("dark", tone === "dark");
    },
  });

  return (
    <section ref={root} className="stage house" data-tone="light" style={{ "--travel": 640 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/house/v2/cho" shapes={[[50, 69], [79, 79.9], [80, 119], [120, 149], [160, 160], [206, 206], [270]]} hold={["69% 51%", "50% 31%"]} flat={["/fx/house/v2/mo.webp", "/fx/house/v2/mo-doc.webp"]} />
        </div>
        <div className="house-text">
          <div className="house-hello" data-cue={`-1 ${HELLO} 0.04`} style={{ "--on": 1 }}>
            <p className="small">{eyebrow}</p>
            <h2 className="title">{name}{"\u00a0— "}<span className="house-rest">{rest}</span></h2>
            <p>{description}</p>
          </div>
          <ul className="house-rooms">
            {rooms.map(({ label, photo }, i) => (
              <li key={label} data-cue={`${STOPS[i][0]} ${STOPS[i][1]} 0.025`}>
                {/* eslint-disable-next-line @next/next/no-img-element -- ảnh chỉ hiện ở bản không chuyển động, trình duyệt không tải khi đang ẩn */}
                <img src={photo} alt="" width={1448} height={1086} loading="lazy" />
                <span className="subtitle">{whole(label, "tầng trên", "coffee workspace", "TRIEU HY MEDIA")}</span>
              </li>
            ))}
          </ul>
          <p className="house-note" data-cue={`${NIGHT} 2 0.03`}>{note}</p>
        </div>
        <Link href={href} className="btn">{cta}<Arrow /></Link>
      </div>
    </section>
  );
}
