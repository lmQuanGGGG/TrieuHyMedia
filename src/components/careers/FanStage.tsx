"use client";

import { useMemo, useRef } from "react";
import type { FanData } from "@/src/fx/fan/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/fan/scene").then((m) => m.default);

/** Màu sáng thì chữ mực, màu đậm thì chữ giấy. */
const bright = (hex: string) => [1, 3, 5].reduce((sum, i, k) => sum + parseInt(hex.slice(i, i + 2), 16) * [0.3, 0.59, 0.11][k], 0) > 140;

type Props = {
  title: string;
  intro: string;
  /** Mã màu, tên và chỗ dùng. */
  palette: readonly (readonly [hex: string, name: string, use: string])[];
  brandsTitle: string;
  /** Mỗi thương hiệu ba màu, tả bằng chữ trong `colors` và bằng mã màu trong `chips`. */
  brands: readonly { name: string; colors: string; text: string; chips: readonly string[] }[];
};

/** Bảng màu của team là một cây quạt màu bằng giấy cứng, xoè ra theo tay cuộn; bốn thương hiệu là bốn cây quạt nhỏ. */
export function FanStage({ title, intro, palette, brandsTitle, brands }: Props) {
  const chips = useRef<(HTMLElement | null)[]>([]);
  const data = useMemo<FanData>(() => ({ colors: palette.map(([hex]) => hex), prints: () => chips.current }), [palette]);
  const root = useStage<FanData>({ make, data });

  return (
    <section className="tones" data-tone="light">
      <header className="wrap tones-head">
        <h2 className="title">{whole(title)}</h2>
        <p className="lead">{intro}</p>
      </header>
      <article ref={root} className="stage fan" style={{ "--travel": 170 }}>
        <div className="stage-pin">
          <div className="stage-view" data-stage-view />
          <ul>
            {palette.map(([hex, name, use], i) => (
              <li key={hex} ref={(element) => { chips.current[i] = element; }} className="fan-chip" data-ink={bright(hex) ? "" : undefined} style={{ "--chip": hex }}>
                <h3>{name}</h3>
                <p>{use}</p>
                <span>{hex}</span>
              </li>
            ))}
          </ul>
        </div>
      </article>
      <div className="wrap tones-brands">
        <h3 className="subtitle">{brandsTitle}</h3>
        <ul>
          {brands.map(({ name, colors, text, chips: tints }) => (
            <li key={name}>
              <div className="tones-mini" aria-hidden="true">{tints.map((tint, i) => <i key={tint} style={{ "--chip": tint, "--turn": i - 1 }} />)}</div>
              <h4>{name}</h4>
              <p>{colors}</p>
              <p className="quiet">{text}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
