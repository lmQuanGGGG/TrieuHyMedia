"use client";

import { useMemo, useRef, type RefObject } from "react";
import { SoundButton } from "@/src/components/SoundButton";
import { Still } from "@/src/components/Still";
import type { TeacherDayCopy } from "@/src/content/teacherDay2011";
import { READ, REST } from "@/src/fx/cards/beats";
import type { CardsData } from "@/src/fx/cards/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/cards/scene").then((m) => m.default);
const COVERS = ["/fx/cards/vulee.webp", "/fx/cards/sarah.webp"] as const;
const FILMS = ["ai-film", "sarah-english", "tri-an"] as const;

/** Phim của một tấm thiệp: bản tĩnh hiện thẳng, bản có chuyển động lấy hình đưa vào cảnh 3D. */
function Film({ film, name, label }: { film: RefObject<HTMLVideoElement | null>; name: string; label: string }) {
  return <video ref={film} src={`/news/2011/${name}.mp4`} poster={`/news/2011/${name}.jpg`} width={720} height={1280} preload="none" muted loop playsInline controls aria-label={label} />;
}

const cue = (i: number) => `${READ[i].join(" ")} 0.03`;

/** 20.11: hai tấm thiệp quán gửi thầy Vu Lee và cô Sarah đứng trên bàn, bìa mở ra là lời cảm ơn và phim của từng lớp; cuối cùng là phim tri ân giữa hai vế câu đối. */
export function CardsStage({ copy }: { copy: TeacherDayCopy }) {
  const head = useRef<HTMLElement>(null), words = useRef<(HTMLDivElement | null)[]>([]);
  const first = useRef<HTMLVideoElement>(null), second = useRef<HTMLVideoElement>(null), third = useRef<HTMLVideoElement>(null);
  const [left, right] = copy.couplet;
  const data = useMemo<CardsData>(() => ({
    words: () => words.current,
    films: () => [first.current, second.current, third.current],
    covers: COVERS,
    posters: FILMS.map((film) => `/news/2011/${film}.jpg`),
    couplet: [left, right],
    top: (i) => ((i ? words.current[i - 1] : head.current)?.offsetTop ?? 0) / window.innerHeight || 0.6,
  }), [left, right]);
  const root = useStage<CardsData>({ make, data });

  return (
    <section ref={root} id="td20" className="stage thanks dark" data-tone="dark" style={{ "--travel": 500 }}>
      {FILMS.map((name, i) => <span key={name} id={`td20-${name}`} className="stage-mark" style={{ "--at": REST[i], order: i + 1 }} />)}
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/cards/cho" shapes={[[49, 54], [52, 62], [60, 69], [70, 72], [74, 79.9], [120, 130], [140, 150], [160, 167], [182, 182], [206, 206], [270]]} hold={["68% 58%", "50% 50%"]} />
        </div>
        <header ref={head} className="thanks-head" data-cue="-1 0.07 0.035" style={{ "--on": 1 }}>
          <p className="story-when"><time dateTime="2026-11-20">{copy.finaleLabel}</time>{copy.kicker}</p>
          <h2 className="display">{copy.title.join(" ")}</h2>
          <p className="lead">{copy.lead}</p>
        </header>
        {copy.chapters.map((chapter, i) => (
          <article key={chapter.id} className="thanks-note" style={{ order: i + 1 }}>
            {/* eslint-disable-next-line @next/next/no-img-element -- chỉ hiện ở bản tĩnh, bản có chuyển động dùng ảnh này trong cảnh 3D */}
            <img className="thanks-cover" src={COVERS[i]} alt="" width={880} height={1274} loading="lazy" />
            <Film film={i ? second : first} name={FILMS[i]} label={`${chapter.teacher}, ${chapter.subject}`} />
            <div ref={(element) => { words.current[i] = element; }} className="thanks-words thanks-words--page" data-cue={cue(i)}>
              <p className="thanks-class">{chapter.subject}</p>
              <h3 className="subtitle">{chapter.teacher}</h3>
              <p className="label-big">{chapter.title}</p>
              <p className="thanks-body">{chapter.body}</p>
              <blockquote>“{chapter.quote}”</blockquote>
              <SoundButton film={i ? second : first} on={copy.soundOn} off={copy.soundOff} />
            </div>
          </article>
        ))}
        <article className="thanks-note thanks-note--end" style={{ order: 3 }}>
          <Film film={third} name={FILMS[2]} label={copy.finaleTitle} />
          <div ref={(element) => { words.current[2] = element; }} className="thanks-words" data-cue={cue(2)}>
            <p className="sr-only">{left}. {right}.</p>
            <h3 className="title">{whole(copy.finaleTitle)}</h3>
            <p className="thanks-body">{copy.finaleBody}</p>
            <p className="thanks-sign">{copy.signOff}<br /><strong>Hỷ Garden</strong></p>
            <SoundButton film={third} on={copy.soundOn} off={copy.soundOff} />
          </div>
        </article>
      </div>
    </section>
  );
}
