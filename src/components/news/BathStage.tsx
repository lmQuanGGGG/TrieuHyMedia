"use client";

import { useMemo, useRef } from "react";
import { novemberGalleries, type NovemberStory } from "@/src/content/novemberStories";
import { WORDS } from "@/src/fx/bath/beats";
import type { BathData } from "@/src/fx/bath/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/bath/scene").then((m) => m.default);
const PHOTOS = (novemberGalleries["lop-ai"] ?? []).map((name) => `/news/2011-11/lop-ai/${name}.webp`);

/** 12.11: buồng tối tráng ảnh. Ảnh tốt nghiệp nổi dần trong khay dưới đèn đỏ, đèn trắng bật lên thì ra màu, rồi máy đi dọc bồn xem năm tấm còn lại. */
export function BathStage({ story }: { story: NovemberStory }) {
  const words = useRef<HTMLDivElement>(null);
  const data = useMemo<BathData>(() => ({ photos: PHOTOS, words: () => words.current }), []);
  const root = useStage<BathData>({ make, data });

  return (
    <section ref={root} id={`tin-${story.id}`} className="stage bath dark" data-tone="dark" style={{ "--travel": 360 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/bath/mo-doc.webp" />
            <img className="stage-still" src="/fx/bath/mo.webp" alt="" loading="lazy" />
          </picture>
        </div>
        <div ref={words} className="bath-words" data-cue={`${WORDS.join(" ")} 0.04`} style={{ "--on": 1 }}>
          <p className="story-when"><time dateTime={story.date.split(".").reverse().join("-")}>{story.date}</time>{story.label}</p>
          <h2 className="title">{whole(story.title)}</h2>
          <p className="lead">{story.body}</p>
        </div>
        <div className="story-photos">
          {PHOTOS.map((src, i) => (
            // eslint-disable-next-line @next/next/no-img-element -- ảnh gốc của buổi học, bản tĩnh dùng thẳng
            <img key={src} src={src} alt={i ? "" : story.label} loading="lazy" />
          ))}
        </div>
      </div>
    </section>
  );
}
