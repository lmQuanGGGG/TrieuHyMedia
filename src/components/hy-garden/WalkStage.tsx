"use client";

import { useMemo, type ReactNode } from "react";
import { STOPS } from "@/src/fx/walk/beats";
import type { WalkData } from "@/src/fx/walk/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/walk/scene").then((m) => m.default);
const PHOTOS = ["/fx/glass/front-yard.webp", "/fx/glass/coffee-workspace.webp", "/fx/glass/upstairs-workspace.webp", "/fx/glass/trieu-hy-office.webp"] as const;

type Props = {
  head: ReactNode;
  title: string;
  intro: string;
  /** Tên từng góc và một dòng ngắn cho góc đó, theo thứ tự máy đi qua. */
  corners: readonly (readonly [name: string, line: string])[];
};

/** Một cú máy đi khắp quán: từ sân vườn qua cửa kính, lên tầng trên, xuyên tường sang văn phòng. */
export function WalkStage({ head, title, intro, corners }: Props) {
  const data = useMemo<WalkData>(() => ({ photos: PHOTOS, empty: "/fx/walk/nen.webp", things: "/fx/walk/vat.webp", near: "/fx/walk/gan.webp", sofa: "/fx/walk/ghe.webp" }), []);
  const root = useStage<WalkData>({ make, data, pixels: 2.2e6 });

  return (
    <section ref={root} className="stage walk dark" data-tone="dark" style={{ "--travel": 560 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/walk/mo-doc.webp" />
            <img className="stage-still" src="/fx/walk/mo.webp" alt="" fetchPriority="high" />
          </picture>
        </div>
        <div className="walk-head" data-cue="-1 0.085 0.04" style={{ "--on": 1 }}>{head}</div>
        <div className="walk-corners">
          <h2 className="walk-label" data-cue={`${STOPS[0][0]} 2 0.03`}>{title}</h2>
          <p className="walk-intro">{intro}</p>
          <ol>
            {corners.map(([name, line], i) => (
              <li key={name} data-cue={`${STOPS[i][0]} ${STOPS[i][1]} 0.022`}>
                {/* eslint-disable-next-line @next/next/no-img-element -- ảnh đã nén sẵn đúng cỡ, chỉ hiện ở bản tĩnh */}
                <img src={PHOTOS[i]} alt={name} width={1448} height={1086} loading="lazy" />
                <h3 className="title">{name}</h3>
                {line && <p>{line}</p>}
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
