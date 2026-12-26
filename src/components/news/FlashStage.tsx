"use client";

import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import type { NovemberStory } from "@/src/content/novemberStories";
import { CARDS } from "@/src/fx/flash/beats";
import type { FlashData } from "@/src/fx/flash/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/flash/scene").then((m) => m.default);

/** 07.11: thẻ từ vựng dựng trên khay bảng trắng, máy đi tới thẻ nào thẻ đó xoay từ chữ sang hình của buổi học. */
export function FlashStage({ story, watch }: { story: NovemberStory; watch: string }) {
  const words = useRef<HTMLDivElement>(null);
  const data = useMemo<FlashData>(() => ({ words: () => words.current }), []);
  const root = useStage<FlashData>({ make, data });

  return (
    <section ref={root} id={`tin-${story.id}`} className="stage flash" data-tone="light" style={{ "--travel": 330 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/flash/mo-doc.webp" />
            <img className="stage-still" src="/fx/flash/mo.webp" alt="" loading="lazy" />
          </picture>
        </div>
        <div ref={words} className="flash-words">
          <p className="story-when"><time dateTime={story.date.split(".").reverse().join("-")}>{story.date}</time>{story.label}</p>
          <h2 className="title">{whole(story.title)}</h2>
          <p className="lead">{story.body}</p>
          <a className="go" href="#td20-sarah-english">{watch}<Arrow /></a>
        </div>
        <div className="story-photos story-photos--cards">
          {CARDS.map((word) => (
            <figure key={word}>
              {/* eslint-disable-next-line @next/next/no-img-element -- ảnh nhỏ cắt từ phim lớp học, chỉ hiện ở bản tĩnh */}
              <img src={`/fx/flash/${word.toLowerCase()}.webp`} alt="" width={660} height={880} loading="lazy" />
              <figcaption lang="en">{word}</figcaption>
            </figure>
          ))}
        </div>
      </div>
    </section>
  );
}
