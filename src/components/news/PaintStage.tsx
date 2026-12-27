"use client";

import { useMemo, useRef } from "react";
import { SoundButton } from "@/src/components/SoundButton";
import { Still } from "@/src/components/Still";
import type { NovemberStory } from "@/src/content/novemberStories";
import { WORDS } from "@/src/fx/paint/beats";
import type { PaintData } from "@/src/fx/paint/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/paint/scene").then((m) => m.default);
const FILM = "/news/2011-11/thieu-nhi.mp4", POSTER = "/news/2011-11/thieu-nhi.jpg";

/** 15.11: tờ giấy vẽ dán trên bàn gỗ, cây cọ quét từng nét màu nước, quét tới đâu phim buổi sáng chủ nhật hiện ra tới đó. */
export function PaintStage({ story, soundOn, soundOff }: { story: NovemberStory; soundOn: string; soundOff: string }) {
  const words = useRef<HTMLDivElement>(null), film = useRef<HTMLVideoElement>(null);
  const data = useMemo<PaintData>(() => ({ words: () => words.current, film: () => film.current, poster: POSTER }), []);
  const root = useStage<PaintData>({ make, data });

  return (
    <section ref={root} id={`tin-${story.id}`} className="stage paint" data-tone="dark" style={{ "--travel": 260 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/paint/cho" shapes={[[49, 54], [52, 62], [60, 69], [70, 72], [74, 77], [79, 79.9], [100, 115], [140, 150], [160, 169], [177, 177], [206, 206], [270]]} hold={["50% 52%", "50% 52%"]} />
        </div>
        <div ref={words} className="paint-words" data-cue={`${WORDS.join(" ")} 0.05`} style={{ "--on": 1 }}>
          <p className="story-when"><time dateTime={story.date.split(".").reverse().join("-")}>{story.date}</time>{story.label}</p>
          <h2 className="display">{story.title}</h2>
          <p className="lead">{story.body}</p>
          <SoundButton film={film} on={soundOn} off={soundOff} />
        </div>
        <video ref={film} src={FILM} poster={POSTER} width={720} height={1280} preload="none" muted loop playsInline controls aria-label={story.label} />
      </div>
    </section>
  );
}
