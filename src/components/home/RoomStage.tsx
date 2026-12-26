"use client";

import Image from "next/image";
import Link from "next/link";
import { useMemo } from "react";
import { Arrow } from "@/src/components/Arrow";
import { READ } from "@/src/fx/room/beats";
import type { RoomData } from "@/src/fx/room/scene";
import { useStage } from "@/src/fx/useStage";
import { keep, whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/room/scene").then((module) => module.default);

type Props = { eyebrow: string; title: string; description: string; cta: string; href: string; film: string; screens: readonly string[] };

/** CocoDrama: bước vào phòng chiếu riêng, đèn hạ xuống, màn hình dọc sáng lên và nhuộm màu phim khắp phòng. */
export function RoomStage({ eyebrow, title, description, cta, href, film, screens }: Props) {
  const data = useMemo<RoomData>(() => ({ film, screens }), [film, screens]);
  const root = useStage<RoomData>({ make, data });

  return (
    <section ref={root} className="stage room dark" data-tone="dark" style={{ "--travel": 380 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/room/mo-doc.webp" />
            <img className="stage-still" src="/fx/room/mo.webp" alt="" loading="lazy" />
          </picture>
        </div>
        <p className="room-name" data-cue="-1 0.3 0.05" style={{ "--on": 1 }} aria-hidden="true">
          <Image src="/cocodrama/app-icon.png" alt="" width={44} height={44} />CocoDrama
        </p>
        <div className="room-text" data-cue={`${READ[0]} 2 0.08`}>
          <p className="small">{eyebrow}</p>
          <h2 className="title">{whole(keep(title, "short-form", "phim ngắn", "bản địa hóa", "thị trường", "Đông Nam Á"))}</h2>
          <p>{description}</p>
          <Link href={href} className="btn">{cta}<Arrow /></Link>
        </div>
      </div>
    </section>
  );
}
