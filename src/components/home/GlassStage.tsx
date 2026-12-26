"use client";

import Link from "next/link";
import { useMemo } from "react";
import { Arrow } from "@/src/components/Arrow";
import { viewSpan } from "@/src/fx/glass/beats";
import type { GlassData } from "@/src/fx/glass/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/glass/scene").then((module) => module.default);

type Props = {
  eyebrow: string;
  /** "Hỷ Garden — phần còn lại": vế đầu viết trên kính, vế sau nằm dưới. */
  title: string;
  description: string;
  note: string;
  cta: string;
  href: string;
  /** Tên từng góc theo thứ tự các tấm ảnh bên dưới. */
  views: readonly { label: string; photo: string; hold: readonly [number, number] }[];
};

/** Hỷ Garden nhìn qua kính quán mờ hơi nước: lau tới đâu góc thật hiện tới đó. */
export function GlassStage({ eyebrow, title, description, note, cta, href, views }: Props) {
  const [name, rest] = title.split(" — ");
  const data = useMemo<GlassData>(() => ({ views, words: name.split(" "), font: "Archivo, sans-serif" }), [views, name]);
  const root = useStage<GlassData>({ make, data });

  return (
    <section ref={root} className="stage glass dark" data-tone="dark" style={{ "--travel": 400 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          {/* eslint-disable-next-line @next/next/no-img-element -- ảnh nền lúc chờ cảnh, cùng tệp với cảnh nên không tải hai lần */}
          <img className="stage-still" src={views[0].photo} alt={views[0].label} loading="lazy" />
        </div>
        <div className="glass-foot">
          <div className="glass-text">
            <div className="glass-intro" data-cue="-1 0.13 0.035" style={{ "--on": 1 }}>
              <p className="small">{eyebrow}</p>
              <h2 className="subtitle"><span className="glass-name">{name} — </span><span className="glass-rest">{rest}</span></h2>
              <p>{description}</p>
            </div>
            {views.map(({ label }, i) => {
              const [from, to] = viewSpan(i, views.length), size = to - from;
              return <p key={label} className="subtitle glass-label" data-cue={`${(i === 0 ? 0.18 : from + size * 0.24).toFixed(3)} ${i === views.length - 1 ? 0.95 : (to - size * 0.07).toFixed(3)} 0.025`}>{label}</p>;
            })}
            <p className="glass-note" data-cue="0.965 2 0.025">{note}</p>
          </div>
          <Link href={href} className="btn">{cta}<Arrow /></Link>
        </div>
      </div>
    </section>
  );
}
