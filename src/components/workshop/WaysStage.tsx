"use client";

import { useMemo } from "react";
import { Still } from "@/src/components/Still";
import type { Span } from "@/src/fx/ease";
import { STOPS, TITLE } from "@/src/fx/ways/beats";
import type { WaysData } from "@/src/fx/ways/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/ways/scene").then((m) => m.default);

type Way = { direction: string; model: string; desc: string; income: string };
type Props = { title: string; intro: string; pay: string; ways: readonly Way[] };

const cue = ([from, to]: Span) => `${from} ${to} 0.025`;

/** Ra khỏi lớp học là gặp cây cột chỉ đường: ba tấm bảng gỗ, ba hướng đi. Cuộn thì đi vòng quanh cột tới từng bảng. */
export function WaysStage({ title, intro, pay, ways }: Props) {
  const data = useMemo<WaysData>(() => ({ boards: ways.map(({ direction, model }) => ({ letter: direction, name: model })) }), [ways]);
  const root = useStage<WaysData>({ make, data });

  return (
    <section ref={root} className="stage ways" data-tone="light" style={{ "--travel": 400 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/ways/cho" shapes={[[49, 69], [70, 79.9], [120, 139], [140, 159], [160, 173], [174, 193], [206, 206], [270]]} hold={["68% 50%", "50% 38%"]} flat={["/fx/ways/mo.webp", "/fx/ways/mo-doc.webp"]} />
        </div>
        <header className="ways-text" data-cue={cue(TITLE)} style={{ "--on": 1 }}>
          <h2 className="title">{whole(title)}</h2>
          <p className="lead">{intro}</p>
        </header>
        {ways.map(({ direction, model, desc, income }, i) => (
          <article key={direction} className="ways-text" data-cue={cue(STOPS[i])}>
            <h3 className="subtitle">{model}</h3>
            <p className="lead">{desc}</p>
            <p className="ways-pay">{pay} <strong>{income}</strong></p>
          </article>
        ))}
      </div>
    </section>
  );
}
