"use client";

import { useMemo, useRef } from "react";
import type { WorkshopRecap19Copy } from "@/src/content/workshopRecap19";
import { COUNT, LAST, READ, TITLE } from "@/src/fx/drum/beats";
import type { DrumData } from "@/src/fx/drum/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/drum/scene").then((m) => m.default);
const PHOTOS = Array.from({ length: COUNT }, (_, i) => `/fx/drum/${i + 1}.webp`);

/** 20.09: mặt trống lân. Mỗi tiếng dùi tung giấy màu và bật lên một tấm ảnh múa lân; tiếng cuối tung cả mười tấm. */
export function DrumStage({ copy, date, before }: { copy: WorkshopRecap19Copy; date: string; before: string }) {
  const words = useRef<HTMLDivElement>(null);
  const data = useMemo<DrumData>(() => ({ words: () => words.current, photos: PHOTOS }), []);
  const root = useStage<DrumData>({ make, data });

  return (
    <section ref={root} id="mualan-festive" className="stage drum" data-tone="light" style={{ "--travel": 520 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/drum/mo-doc.webp" />
            <img className="stage-still" src="/fx/drum/mo.webp" alt="" loading="lazy" />
          </picture>
        </div>
        <div ref={words} className="drum-words">
          <div className="drum-title" data-cue={`${TITLE.join(" ")} 0.018`} style={{ "--on": 1 }}>
            <p className="drum-before">{before}</p>
            <p className="story-when"><time dateTime={date.split(".").reverse().join("-")}>{date}</time>{copy.lionEyebrow.split(" — ")[0]}</p>
            <h2 className="title">{copy.lionTitle}</h2>
            <p>{copy.lionCopy}</p>
          </div>
          {PHOTOS.map((src, i) => (
            <figure key={src} data-cue={`${READ(i).map((at) => at.toFixed(4)).join(" ")} 0.012`}>
              {/* eslint-disable-next-line @next/next/no-img-element -- ảnh chỉ hiện ở bản tĩnh, bản có chuyển động dùng ảnh này trong cảnh 3D */}
              <img src={src} alt="" width={900} height={1599} loading="lazy" />
              <figcaption><strong className="subtitle">{copy.lionTitles[i]}</strong>{copy.lionCaptions[i]}</figcaption>
            </figure>
          ))}
          <div className="drum-last" data-cue={`${LAST.map((at) => at.toFixed(4)).join(" ")} 0.018`}>
            <p className="title">{copy.lionHeadTitle[0]}<br />{copy.lionHeadTitle[1]}</p>
            <p><strong>{copy.lionVenueName}</strong><br />{copy.lionVenueAddress}</p>
          </div>
        </div>
      </div>
    </section>
  );
}
