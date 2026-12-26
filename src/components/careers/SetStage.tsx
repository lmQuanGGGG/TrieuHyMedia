"use client";

import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import { COUNT, GOAL, OFF, OPEN, say, TEAM, turn } from "@/src/fx/set/beats";
import type { SetData } from "@/src/fx/set/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/set/scene").then((m) => m.default);

type Props = {
  open: { by: string; title: readonly [string, string]; intro: string; quick: readonly string[]; apply: string; href: string };
  team: { title: string; note: string };
  /** Năm phẩm chất, mỗi phẩm chất một góc phòng và một ngọn đèn. */
  qualities: readonly (readonly [number: string, title: string, text: string])[];
  goal: { label: string; text: string };
};

const cue = ([from, to]: readonly [number, number], fade: number) => `${from.toFixed(4)} ${to.toFixed(4)} ${fade}`;

/** Phim trường: đủ đèn, tắt lần lượt, rồi mỗi góc bật một ngọn cho một phẩm chất; cuối cùng cả phòng sáng, ghế trước ống kính còn trống. */
export function SetStage({ open, team, qualities, goal }: Props) {
  const switches = useRef<HTMLElement>(null);
  const data = useMemo<SetData>(() => ({
    desk: "/fx/set/v3/ban-dung.webp",
    finder: "/fx/set/v3/may-quay.webp",
    lit: (lamps) => lamps.forEach((on, i) => switches.current?.children[i]?.toggleAttribute("data-lit", on)),
  }), []);
  const root = useStage<SetData>({ make, data });

  return (
    <section ref={root} className="stage set dark" data-tone="dark" style={{ "--travel": 960 }}>
      <span id="team" className="stage-mark" style={{ "--at": TEAM[0] + 0.02, order: 1 }} />
      {qualities.map(([number], i) => <span key={number} id={`lamp-${i + 1}`} className="stage-mark" style={{ "--at": turn(i) + 0.022, order: 3 + i * 2 }} />)}
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/set/mo-doc.webp" />
            <img className="stage-still" src="/fx/set/mo.webp" alt="" fetchPriority="high" />
          </picture>
        </div>

        <header className="set-text set-open" data-cue={cue(OPEN, 0.012)} style={{ "--on": 1 }}>
          <p className="set-by">{open.by}</p>
          <h1 className="display">{open.title[0]}<br />{open.title[1]}</h1>
          <p className="lead">{open.intro}</p>
          <ul className="set-quick">{open.quick.map((item) => <li key={item}>{item}</li>)}</ul>
          <p className="set-go">
            <a className="btn" href={open.href} target="_blank" rel="noreferrer">{open.apply}<Arrow /></a>
            <a className="go" href="#team">{team.title}</a>
          </p>
        </header>

        <div className="set-text set-team" data-cue={cue(TEAM, 0.014)} style={{ order: 2 }}>
          <h2 className="title">{team.title}</h2>
          <p className="lead">{team.note}</p>
        </div>

        {qualities.map(([number, title, text], i) => (
          <article key={number} className="set-text set-one" data-cue={cue(say(i), 0.01)} style={{ order: 4 + i * 2 }}>
            {/* eslint-disable-next-line @next/next/no-img-element -- chỉ hiện ở bản tĩnh, bản có chuyển động không tải */}
            <img className="set-still" src={`/fx/set/${i + 1}.webp`} alt="" width={1000} height={625} loading="lazy" />
            <h3 className="title">{whole(title, "bắt khoảnh khắc")}</h3>
            <p className="lead">{text}</p>
          </article>
        ))}

        <nav ref={switches} className="set-lamps" aria-label={team.title} data-cue={cue([OFF[COUNT - 1] - 0.02, 1.1], 0.012)}>
          {qualities.map(([number, title], i) => <a key={number} href={`#lamp-${i + 1}`} data-lit=""><span>{title}</span></a>)}
        </nav>

        <div className="set-text set-goal" data-cue={cue(GOAL, 0.016)} style={{ order: 20 }}>
          <h2 className="set-by">{goal.label}</h2>
          <p className="title">{whole(goal.text)}</p>
        </div>
      </div>
    </section>
  );
}
