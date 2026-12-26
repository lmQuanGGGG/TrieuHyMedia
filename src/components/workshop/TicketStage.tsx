"use client";

import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import type { TicketData } from "@/src/fx/ticket/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/ticket/scene").then((m) => m.default);

type Fact = { label: string; value: string };
type Props = {
  title: string;
  intro: string;
  main: { kicker: string; name: string; now: string; was: string; note: string; facts: readonly Fact[]; listTitle: string; list: readonly string[]; go: string };
  stub: { kicker: string; support: string; note: string; perks: readonly { title: string; text: string }[] };
};

/** Học phí là một tấm vé giấy dày: xoay vào cho đọc giá, rồi xé theo hàng lỗ, cuống vé là phần học bổng. Chữ là HTML thật in lên giấy. */
export function TicketStage({ title, intro, main, stub }: Props) {
  const left = useRef<HTMLDivElement>(null), right = useRef<HTMLDivElement>(null);
  const data = useMemo<TicketData>(() => ({ parts: () => [left.current, right.current] }), []);
  const root = useStage<TicketData>({ make, data });

  return (
    <section id="tuition" className="dark fee" data-tone="dark">
      <header className="wrap fee-head">
        <h2 className="title">{title}</h2>
        <p className="lead">{intro}</p>
      </header>
      <article ref={root} className="stage ticket" style={{ "--travel": 230 }}>
        <div className="stage-pin">
          <div className="stage-view" data-stage-view />
          <div ref={left} className="ticket-main">
            <p className="ticket-kicker">{main.kicker}</p>
            <h3>{main.name}</h3>
            <p className="ticket-price"><strong>{main.now}</strong> <del>{main.was}</del></p>
            <p>{main.note}</p>
            <dl>{main.facts.map(({ label, value }) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>
            <h4>{main.listTitle}</h4>
            <ul>{main.list.map((item) => <li key={item}>{item}</li>)}</ul>
            <a className="btn" href="#register">{main.go}<Arrow /></a>
          </div>
          <div ref={right} className="ticket-stub">
            <p className="ticket-kicker">{stub.kicker}</p>
            <h3>{stub.support}</h3>
            <p>{stub.note}</p>
            <ol>{stub.perks.map((perk) => <li key={perk.title}><strong>{perk.title}</strong> {perk.text}</li>)}</ol>
          </div>
        </div>
      </article>
    </section>
  );
}
