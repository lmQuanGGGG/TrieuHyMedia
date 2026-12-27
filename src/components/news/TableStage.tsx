"use client";

import { useMemo } from "react";
import { Arrow } from "@/src/components/Arrow";
import { Still } from "@/src/components/Still";
import { spoken } from "@/src/fx/table/beats";
import type { TableData } from "@/src/fx/table/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/table/scene").then((m) => m.default);
const FRAMES = Array.from({ length: 14 }, (_, i) => `/fx/table/${i >> 1}-${i % 2}.webp`);

export type Story = {
  /** Mã neo của khu kể chuyện này ở dưới trang. */
  id: string;
  /** Ngày diễn ra, dạng dd.mm.yyyy. */
  date: string;
  label: string;
  title: string;
};
type Props = { title: string; stories: readonly Story[]; read: string };

const day = (date: string) => date.split(".").reverse().join("-");

/** Bàn soi phim: mỗi chuyện là một dải phim nằm trên mặt kính sáng, kính lúp trượt qua từng dải. Đây cũng là mục lục của trang. */
export function TableStage({ title, stories, read }: Props) {
  const data = useMemo<TableData>(() => ({ sheet: "/fx/table/dai.webp", frames: FRAMES, marks: stories.map(({ date }) => `TRIEU HY MEDIA   ${date}`) }), [stories]);
  const root = useStage<TableData>({ make, data });

  return (
    <section ref={root} className="stage lightbox" data-tone="dark" style={{ "--travel": 560 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/table/cho" shapes={[[66, 69], [79, 79.9], [144, 144], [160, 160], [182, 182], [206, 206], [270]]} hold={["60% 68%", "58% 71%"]} flat={["/fx/table/mo.webp", "/fx/table/mo-doc.webp"]} first />
        </div>
        <header className="lightbox-head" data-cue="-1 0.06 0.03" style={{ "--on": 1 }}>
          <h1 className="display">{title}</h1>
          <ol className="lightbox-list">
            {stories.map((story) => (
              <li key={story.id}>
                <time dateTime={day(story.date)}>{story.date.slice(0, 5)}</time>
                <a href={`#${story.id}`}>{story.title}</a>
              </li>
            ))}
          </ol>
        </header>
        <div className="lightbox-stops" aria-hidden="true">
          {stories.map((story, i) => (
            <div key={story.id} data-cue={`${spoken(i).map((at) => at.toFixed(4)).join(" ")} 0.018`}>
              <p className="lightbox-when">{story.date}</p>
              <p className="title">{whole(story.title, "AI Short Drama:", "Khởi nguồn", "sáng tạo")}</p>
              <p className="lead">{story.label}</p>
              <a className="btn" href={`#${story.id}`} tabIndex={-1}>{read}<Arrow /></a>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
