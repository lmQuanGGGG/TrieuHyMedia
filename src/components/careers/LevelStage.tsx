"use client";

import { useMemo, useRef } from "react";
import { clamp01, smooth } from "@/src/fx/ease";
import type { FaderData } from "@/src/fx/fader/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/fader/scene").then((m) => m.default);

type Props = {
  title: string;
  note: string;
  /** Lời mời kéo thử, chỉ hiện khi cần gạt kéo được. */
  hint: string;
  /** Ô đầu là tên cột tiêu chí, bốn ô sau là tên bốn mức. */
  headers: readonly string[];
  /** Ô đầu là tiêu chí, bốn ô sau là lời tả từng mức. */
  rows: readonly (readonly string[])[];
};

/** Thang năng lực thành mặt bàn trộn: bảy tiêu chí là bảy cần gạt, cuộn tới thì đẩy dần lên mức bốn, người xem kéo thử để tự chấm mình. */
export function LevelStage({ title, note, hint, headers, rows }: Props) {
  const tracks = useRef<(HTMLElement | null)[]>([]), channels = useRef<(HTMLElement | null)[]>([]), chosen = useRef<(number | undefined)[]>([]);
  const data = useMemo<FaderData>(() => ({
    tracks: () => tracks.current,
    want: (i) => {
      // Cần dựng đứng thì đẩy lần lượt từ trái sang; cần nằm ngang thì hàng nào tới giữa màn hình hàng đó đẩy.
      const line = tracks.current[i]?.getBoundingClientRect(), seen = line ? 1 - line.top / window.innerHeight : 1, later = line && line.height > line.width ? 0.1 + i * 0.03 : 0.16;
      const mine = chosen.current[i], level = mine ?? 1 + 3 * smooth(clamp01((seen - later) / 0.3));
      const channel = channels.current[i], now = String(Math.round(level));
      if (channel && channel.dataset.level !== now) channel.dataset.level = now;
      return (level - 1) / 3;
    },
  }), []);
  const root = useStage<FaderData>({ make, data });

  return (
    <section ref={root} className="levels" data-tone="light">
      <div className="stage-view" data-stage-view />
      <div className="wrap levels-in">
        <header className="levels-head">
          <h2 className="title">{title}</h2>
          <p className="lead">{note} <span className="levels-hint">{hint}</span></p>
        </header>
        <div className="levels-desk">
          <ol className="levels-names" aria-hidden="true">{headers.slice(1).map((name) => <li key={name}>{name}</li>)}</ol>
          {rows.map(([name, ...cells], i) => (
            <div key={name} ref={(element) => { channels.current[i] = element; }} className="channel" data-level="4">
              <h3>{whole(name)}</h3>
              <div className="channel-run">
                <i ref={(element) => { tracks.current[i] = element; }} aria-hidden="true" />
                <input
                  type="range"
                  min={1}
                  max={4}
                  step={1}
                  defaultValue={4}
                  aria-label={name}
                  aria-valuetext={`${headers[4]}: ${cells[3]}`}
                  onInput={({ currentTarget }) => {
                    const level = Number(currentTarget.value);
                    chosen.current[i] = level;
                    currentTarget.setAttribute("aria-valuetext", `${headers[level]}: ${cells[level - 1]}`);
                    const channel = channels.current[i];
                    if (channel) channel.dataset.level = String(level);
                    // Khung cảnh chỉ vẽ khi có chuyện, nên báo cho nó biết là cần vừa bị kéo.
                    window.dispatchEvent(new Event("scroll"));
                  }}
                />
                <ol>{cells.map((cell, k) => <li key={cell}><span className="sr-only">{headers[k + 1]}: </span>{cell}</li>)}</ol>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
