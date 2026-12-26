"use client";

import { useMemo, type ReactNode } from "react";
import { HEAD, STOPS } from "@/src/fx/garden/beats";
import type { GardenData } from "@/src/fx/garden/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/garden/scene").then((m) => m.default);
const PHOTOS = ["/fx/glass/front-yard.webp", "/fx/glass/coffee-workspace.webp", "/fx/glass/trieu-hy-office.webp", "/fx/glass/upstairs-workspace.webp"] as const;

type Props = {
  head: ReactNode;
  title: string;
  intro: string;
  /** Tên từng góc và một dòng ngắn cho góc đó, theo thứ tự máy đi qua. */
  corners: readonly (readonly [name: string, line: string])[];
};

/** Một cú máy đi khắp quán dựng bằng Blender: từ sân vườn qua mặt kính vào quán, sang văn phòng, rồi nâng lên tầng trên. */
export function WalkStage({ head, title, intro, corners }: Props) {
  const data = useMemo<GardenData>(() => ({}), []);
  const root = useStage<GardenData>({ make, data, pixels: 2.4e6 });

  return (
    <section ref={root} className="stage walk dark" data-tone="dark" style={{ "--travel": 700 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/garden/v2/mo-doc.webp" />
            <img className="stage-still" src="/fx/garden/v2/mo.webp" alt="" fetchPriority="high" />
          </picture>
        </div>
        <div className="walk-head" data-cue={`-1 ${HEAD} 0.035`} style={{ "--on": 1 }}>{head}</div>
        <div className="walk-corners">
          <h2 className="walk-label" data-cue={STOPS.map(([from, to]) => `${from} ${to} 0.022`).join(", ")}>{title}</h2>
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
