"use client";

import { useStage } from "@/src/fx/useStage";
import { track } from "@/src/fx/ease";
import type { Frame } from "@/src/fx/stage";

/** Năm nguyên tắc đứng xa gần khác nhau; cuộn thì nét kéo từ chữ xa nhất tới chữ gần nhất như vặn vòng lấy nét. */
export function FocusStage({ title, words }: { title: string; words: readonly string[] }) {
  const last = words.length - 1, hold = 0.62;
  const focus = track(words.flatMap((_, i) => {
    const size = 1 / words.length;
    return [[size * (i + (1 - hold) / 2) - (i === 0 ? 0.05 : 0), i], [size * (i + (1 + hold) / 2) + (i === last ? 0.05 : 0), i]] as const;
  }));
  const root = useStage<null>({
    data: null,
    onFrame: ({ p }: Frame) => {
      const at = focus(p);
      root.current?.querySelectorAll<HTMLElement>("li").forEach((word, i) => word.style.setProperty("--off", Math.abs(i - at).toFixed(3)));
    },
  });

  return (
    <section ref={root} className="stage focus" data-tone="light" style={{ "--travel": 260 }}>
      <div className="stage-pin">
        <h2 className="focus-title">{title}</h2>
        <ul className="focus-words">
          {words.map((word, i) => <li key={word} style={{ "--near": i / last, "--off": i }}>{word}</li>)}
        </ul>
      </div>
    </section>
  );
}
