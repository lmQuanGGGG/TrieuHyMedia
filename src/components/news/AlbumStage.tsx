"use client";

import Link from "next/link";
import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import type { Locale } from "@/src/content/site";
import type { WorkshopRecap19Copy } from "@/src/content/workshopRecap19";
import { TURN } from "@/src/fx/album/beats";
import type { AlbumData } from "@/src/fx/album/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/album/scene").then((m) => m.default);
const PHOTOS = Array.from({ length: 7 }, (_, i) => `/fx/album/${i + 1}.webp`);

/** 19.09: cuốn sổ ảnh bìa vải. Bìa mở ra, từng tờ lật qua bảy tấm ảnh, trang cuối là lời mời sang khoá học. */
export function AlbumStage({ copy, locale }: { copy: WorkshopRecap19Copy; locale: Locale }) {
  const cover = useRef<HTMLDivElement>(null), story = useRef<HTMLDivElement>(null), quote = useRef<HTMLDivElement>(null), next = useRef<HTMLDivElement>(null);
  const data = useMemo<AlbumData>(() => ({ words: () => [cover.current, story.current, quote.current, next.current], photos: PHOTOS, captions: copy.captions }), [copy]);
  const root = useStage<AlbumData>({ make, data });

  return (
    <section ref={root} id="workshop-1909" className="stage album" data-tone="light" style={{ "--travel": 700 }}>
      <span id="workshop-1909-story" className="stage-mark" style={{ "--at": TURN(0)[1] + 0.012, order: 1 }} />
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/album/mo-doc.webp" />
            <img className="stage-still" src="/fx/album/mo.webp" alt="" loading="lazy" />
          </picture>
        </div>
        <div ref={cover} className="album-page album-cover">
          <p className="story-when"><time dateTime={copy.date.split(".").reverse().join("-")}>{copy.date}</time>{copy.label.split(" / ")[0]}</p>
          <h2 className="title">{copy.title[0]}<br />{whole(copy.title[1])}</h2>
          <p>{copy.lead}</p>
        </div>
        <div ref={story} className="album-page album-story">
          <h3 className="subtitle">{copy.intro.split(/(?<=[.。]) ?/).map((line) => <span key={line}>{line}</span>)}</h3>
          <p>{copy.story}</p>
          <p className="album-foot">{copy.gallery}</p>
        </div>
        <div className="album-photos">
          {PHOTOS.map((src, i) => (
            <figure key={src}>
              {/* eslint-disable-next-line @next/next/no-img-element -- ảnh chỉ hiện ở bản tĩnh, bản có chuyển động dùng ảnh này trong cảnh 3D */}
              <img src={src} alt="" width={900} height={1599} loading="lazy" />
              <figcaption>{copy.captions[i]}</figcaption>
            </figure>
          ))}
        </div>
        <div ref={quote} className="album-page album-quote">
          <blockquote className="title">{copy.quote}</blockquote>
          <p className="album-foot">{copy.deckTitle.join(locale === "zh" ? "，" : ". ")}</p>
        </div>
        <div ref={next} className="album-page album-next">
          <p className="label">{copy.nextLabel}</p>
          <h3 className="title">{whole(copy.nextTitle)}</h3>
          <p>{copy.nextCopy}</p>
          <Link className="btn" href={`/${locale}/workshop`}>{copy.cta}<Arrow /></Link>
        </div>
      </div>
    </section>
  );
}
