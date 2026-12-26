"use client";

import Image from "next/image";
import Link from "next/link";
import { useMemo } from "react";
import { Arrow } from "@/src/components/Arrow";
import { READ } from "@/src/fx/curtain/beats";
import type { CurtainData } from "@/src/fx/curtain/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/curtain/scene").then((module) => module.default);

type Props = { eyebrow: string; title: string; description: string; cta: string; href: string; film: string; screens: readonly string[]; hold: number };

/** CocoDrama: rạp đang chiếu khung ngang, màn nhung khép lại từ hai bên thành khung phim dọc của ứng dụng. */
export function CurtainStage({ eyebrow, title, description, cta, href, film, screens, hold }: Props) {
  const data = useMemo<CurtainData>(() => ({ film, screens, hold }), [film, screens, hold]);
  const root = useStage<CurtainData>({ make, data });

  return (
    <section ref={root} className="stage curtain dark" data-tone="dark" style={{ "--travel": 380 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          {/* eslint-disable-next-line @next/next/no-img-element -- ảnh chờ, cùng tệp với phim trong cảnh */}
          <img className="stage-still curtain-still" src={film} alt="" loading="lazy" />
        </div>
        <p className="curtain-name" data-cue="-1 0.24 0.04" style={{ "--on": 1 }} aria-hidden="true">
          <Image src="/cocodrama/app-icon.png" alt="" width={44} height={44} />CocoDrama
        </p>
        <div className="curtain-text" data-cue={`${READ[0]} 2 0.08`}>
          <p className="small">{eyebrow}</p>
          <h2 className="title">{title}</h2>
          <p>{description}</p>
          <Link href={href} className="btn">{cta}<Arrow /></Link>
        </div>
      </div>
    </section>
  );
}
