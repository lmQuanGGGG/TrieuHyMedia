"use client";

import Image from "next/image";
import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import type { PassData } from "@/src/fx/pass/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/pass/scene").then((m) => m.default);

type Props = {
  title: string;
  text: string;
  cta: string;
  href: string;
  card: { photo: string; alt: string; by: string; caption: string; jobs: readonly string[] };
};

/** Lời mời ứng tuyển: tấm thẻ đoàn phim treo bằng dây đeo, đung đưa theo tay cuộn và con trỏ. */
export function PassStage({ title, text, cta, href, card }: Props) {
  const face = useRef<HTMLElement>(null), spot = useRef<HTMLDivElement>(null);
  const data = useMemo<PassData>(() => ({ parts: () => [face.current, spot.current], strap: "TRIEU HY MEDIA" }), []);
  const root = useStage<PassData>({ make, data });

  return (
    <section ref={root} className="hire dark" data-tone="dark" id="apply">
      <div className="stage-view" data-stage-view />
      <div className="wrap hire-in">
        <div className="hire-text">
          <h2 className="title">{title}</h2>
          <p className="lead">{text}</p>
          <a className="btn btn--paper" href={href} target="_blank" rel="noopener noreferrer">{cta}<Arrow /></a>
        </div>
        <div ref={spot} className="hire-spot">
          <article ref={face} className="hire-card">
            <Image className="hire-logo" src="/logos/trieu-hy-media.webp" alt="" width={560} height={183} unoptimized />
            <div className="hire-photo">
              <Image src={card.photo} alt={card.alt} fill sizes="400px" />
              <p>{card.caption}</p>
            </div>
            <h3>{card.by}</h3>
            <ul>{card.jobs.map((job) => <li key={job}>{job}</li>)}</ul>
          </article>
        </div>
      </div>
    </section>
  );
}
