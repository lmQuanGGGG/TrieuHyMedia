"use client";

import { useMemo } from "react";
import type { StoryboardData } from "@/src/fx/storyboard/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/storyboard/scene").then((module) => module.default);

type Props = { title: string; steps: readonly (readonly [title: string, text: string])[] };

/** Cách làm việc: tờ storyboard vẽ chì, bút tô tới đâu thì nét vẽ thành ảnh thật tới đó. Lời từng bước nằm ngay trên mặt giấy. */
export function StoryboardStage({ title, steps }: Props) {
  const data = useMemo<StoryboardData>(() => ({
    frames: [1, 2, 3, 4, 5].map((i) => ({ sketch: `/fx/storyboard/phac-${i}.webp`, photo: `/fx/storyboard/that-${i}.webp` })),
    notes: () => [...document.querySelectorAll<HTMLElement>(".board-note")],
    font: "Archivo, sans-serif",
    brand: "TRIEU HY MEDIA",
  }), []);
  const root = useStage<StoryboardData>({ make, data });

  return (
    <section ref={root} className="stage board dark" data-tone="dark" style={{ "--travel": 480 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view />
        <h2 className="title board-title" data-cue="-1 0.075 0.04" style={{ "--on": 1 }}>{title}</h2>
        <ol className="board-notes">
          {steps.map(([name, text], i) => (
            <li key={name} className="board-note">
              {/* eslint-disable-next-line @next/next/no-img-element -- chỉ dùng cho bản tĩnh, cùng tệp với hình trong cảnh */}
              <img src={`/fx/storyboard/that-${i + 1}.webp`} alt="" width={1024} height={640} loading="lazy" />
              <h3>{name}</h3>
              <p>{text}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
