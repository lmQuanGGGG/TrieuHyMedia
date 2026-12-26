"use client";

import { useMemo } from "react";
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
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/ways/mo-doc.webp" />
            <img className="stage-still" src="/fx/ways/mo.webp" alt="" loading="lazy" />
          </picture>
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
