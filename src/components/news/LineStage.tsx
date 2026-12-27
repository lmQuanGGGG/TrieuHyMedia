"use client";

import { useMemo, useRef } from "react";
import { SoundButton } from "@/src/components/SoundButton";
import { Still } from "@/src/components/Still";
import type { WorkshopRecapCopy } from "@/src/content/workshopRecap";
import type { LineData } from "@/src/fx/line/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/line/scene").then((m) => m.default);
const FOLDER = "/news/workshop-2709/", PHOTOS = ["session", "speaker", "portrait", "conversation", "listener", "ideas", "community"].map((name) => `${FOLDER}${name}.webp`);
const POSTER = `${FOLDER}recap-poster.webp`;
/** Cỡ thật của từng ảnh, để bản tĩnh chừa sẵn chỗ và không nhảy khi ảnh về. */
const SIZES = [[1920, 1280], [1920, 1304], [1280, 1920], [1280, 1920], [1280, 1920], [1280, 1920], [1920, 1312]] as const;

/** 27.09: cả buổi chiều treo trên một sợi dây trước tường gạch, từ vải chiếu phim, trang giấy kể chuyện, bảy tấm ảnh cho tới tờ lịch trình. */
export function LineStage({ copy, date, soundOn, soundOff }: { copy: WorkshopRecapCopy; date: string; soundOn: string; soundOff: string }) {
  const title = useRef<HTMLDivElement>(null), clip = useRef<HTMLDivElement>(null), heading = useRef<HTMLHeadingElement>(null);
  const story = useRef<HTMLDivElement>(null), agenda = useRef<HTMLDivElement>(null), film = useRef<HTMLVideoElement>(null);
  const data = useMemo<LineData>(() => ({
    walls: () => [title.current, clip.current, heading.current],
    sheets: () => [story.current, agenda.current],
    film: () => film.current,
    poster: POSTER,
    photos: PHOTOS,
    captions: copy.captions,
  }), [copy.captions]);
  const root = useStage<LineData>({ make, data });

  return (
    <section ref={root} id="workshop-2709" className="stage line dark" data-tone="dark" style={{ "--travel": 430 }}>
      <span id="workshop-2709-video" className="stage-mark" style={{ "--at": 0.02 }} />
      <span id="workshop-2709-story" className="stage-mark" style={{ "--at": 0.2 }} />
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/line/cho" shapes={[[49, 54], [66, 69], [79, 79.9], [100, 119], [120, 140], [160, 160], [206, 206], [270]]} />
        </div>
        <div ref={title} className="line-wall line-title">
          <p className="story-when"><time dateTime={date.split(".").reverse().join("-")}>{date}</time>{copy.label.split("/ ")[1]}</p>
          <h2 className="title">{copy.title[0]}<br />{copy.title[1]}</h2>
          <p className="line-lead">{copy.lead}</p>
          <SoundButton film={film} on={soundOn} off={soundOff} />
        </div>
        <video ref={film} src={`${FOLDER}recap.mp4`} poster={POSTER} width={1280} height={676} preload="none" muted loop playsInline controls aria-label={copy.video} />
        <div ref={clip} className="line-wall line-clip">
          <h3 className="label-big">{copy.video}</h3>
          <p>{copy.videoCopy}</p>
        </div>
        <div ref={story} className="line-sheet">
          <h3 className="subtitle">{copy.intro}</h3>
          <p>{copy.story}</p>
          <blockquote>“{copy.quote}”</blockquote>
          <p className="line-place">Triệu Hỷ Media × Hỷ Garden – Vulee<br />Đà Nẵng, 14:00–16:00</p>
        </div>
        <h3 ref={heading} className="line-wall line-heading title">{whole(copy.gallery)}</h3>
        <ul className="story-photos line-photos">
          {PHOTOS.map((src, i) => (
            <li key={src}>
              <figure>
                {/* eslint-disable-next-line @next/next/no-img-element -- ảnh gốc của buổi gặp, bản tĩnh dùng thẳng */}
                <img src={src} alt="" width={SIZES[i]?.[0]} height={SIZES[i]?.[1]} loading="lazy" />
                <figcaption>{copy.captions[i]}</figcaption>
              </figure>
            </li>
          ))}
        </ul>
        <div ref={agenda} className="line-sheet line-agenda">
          <h3 className="subtitle">{copy.agenda}</h3>
          <ol>{copy.schedule.map((step) => <li key={step}>{step}</li>)}</ol>
        </div>
      </div>
    </section>
  );
}
