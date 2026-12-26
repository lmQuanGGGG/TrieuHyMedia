"use client";

import { useMemo } from "react";
import { COUNT, OVERVIEW, stop } from "@/src/fx/phones/beats";
import type { PhonesData } from "@/src/fx/phones/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/phones/scene").then((m) => m.default);
const SCREENS = Array.from({ length: COUNT }, (_, i) => `/fx/phones/${i + 1}.webp`);

type Props = { title: string; intro: string; captions: readonly string[]; alts: readonly string[] };

/** Dãy điện thoại trên mặt đá: máy quay dừng trước từng màn hình thật của ứng dụng. */
export function PhonesStage({ title, intro, captions, alts }: Props) {
  const data = useMemo<PhonesData>(() => ({ screens: SCREENS, tiles: "/fx/facade/o-cua.webp" }), []);
  const root = useStage<PhonesData>({ make, data, pixels: 2.6e6 });
  const half = (stop(1) - stop(0)) / 2;

  return (
    <section ref={root} className="stage row dark" data-tone="dark" style={{ "--travel": 430 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view />
        <div className="row-head" data-cue={`${OVERVIEW[0]} ${OVERVIEW[1]} 0.05`} style={{ "--on": 1 }}>
          <h2 className="title">{title}</h2>
          <p className="lead">{intro}</p>
        </div>
        <ol className="row-list">
          {captions.map((caption, i) => (
            <li key={caption} data-cue={`${(stop(i) - half + 0.03).toFixed(3)} ${i === COUNT - 1 ? 2 : (stop(i) + half - 0.02).toFixed(3)} 0.025`}>
              {/* eslint-disable-next-line @next/next/no-img-element -- ảnh đã nén sẵn đúng cỡ, chỉ hiện ở bản tĩnh */}
              <img src={SCREENS[i]} alt={alts[i]} width={640} height={1344} loading="lazy" />
              <h3 className="title">{caption}</h3>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
