"use client";

import Link from "next/link";
import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import { beat, spoken } from "@/src/fx/paper/beats";
import { useStage } from "@/src/fx/useStage";
import type { PaperData } from "@/src/fx/paper/scene";

const make = () => import("@/src/fx/paper/scene").then((m) => m.default);

export type PaperService = {
  id: string;
  name: string;
  description: string;
  scope: string;
  process: string;
  /** Hai mảng tự vận hành có trang riêng. */
  own?: { label: string; href: string };
  contact: string;
};
type Props = {
  title: string;
  intro: string;
  services: readonly PaperService[];
  /** Từ in lên từng hình giấy. */
  words: readonly string[];
  film: string;
  labels: { scope: string; process: string; discuss: string; daily: string; self: string };
  closing: { title: string; cta: string; href: string };
};

const cue = (i: number) => `${spoken(i).map((at) => at.toFixed(4)).join(" ")} 0.018`;

/** Một tờ giấy gấp lần lượt thành tám thứ, mỗi thứ là một dịch vụ; cuối trang nó lại là tờ giấy trắng chờ việc mới. */
export function PaperStage({ title, intro, services, words, film, labels, closing }: Props) {
  const texts = useRef<(HTMLElement | null)[]>([]);
  const data = useMemo<PaperData>(() => ({
    words,
    film,
    font: "Archivo, sans-serif",
    paper: [0.957, 0.957, 0.937],
    // Màn ngang: hình ở bên phải khối chữ. Màn dọc: hình nằm giữa menu và mép trên của khối chữ.
    room: (i, width, height) => {
      const text = texts.current[i], tall = width / height < 0.8;
      if (!text) return [0.55, 0.14, 0.96, 0.9];
      if (tall) return [0.06, (i === 0 || i === 9 ? 76 : 116) / height, 0.94, Math.max(0.3, (text.offsetTop - 16) / height)];
      return [Math.min(0.62, (text.offsetWidth + 24) / width), 0.13, 0.965, 0.9];
    },
  }), [words, film]);
  const root = useStage<PaperData>({ make, data });

  return (
    <section ref={root} className="stage folds" data-tone="light" style={{ "--travel": 900 }}>
      {services.map((service, i) => <span key={service.id} id={service.id} className="stage-mark" style={{ "--at": beat(i + 1), order: i + 1 }} />)}
      <div className="stage-pin">
        <div className="stage-view" data-stage-view />
        <header ref={(element) => { texts.current[0] = element; }} className="folds-text folds-text--open" data-cue={cue(0)} style={{ "--on": 1 }}>
          <h1 className="display">{title}</h1>
          <p className="lead">{intro}</p>
        </header>
        <p className="folds-group" data-cue={`${beat(0.76).toFixed(4)} ${beat(6.24).toFixed(4)} 0.018`}>{labels.daily}</p>
        <p className="folds-group" data-cue={`${beat(6.76).toFixed(4)} ${beat(8.24).toFixed(4)} 0.018`}>{labels.self}</p>
        {services.map((service, i) => (
          <article key={service.id} ref={(element) => { texts.current[i + 1] = element; }} className="folds-text" data-cue={cue(i + 1)} style={{ order: i + 1 }}>
            {/* eslint-disable-next-line @next/next/no-img-element -- chỉ hiện ở bản tĩnh, bản có chuyển động không tải */}
            <img className="folds-still" src={`/fx/paper/${i + 1}.webp`} alt="" width={900} height={760} loading="lazy" />
            <div>
              <h2 className="title">{service.name}</h2>
              <p className="folds-lead">{service.description}</p>
              <dl className="folds-facts">
                <div><dt>{labels.scope}</dt><dd>{service.scope}</dd></div>
                <div><dt>{labels.process}</dt><dd>{service.process}</dd></div>
              </dl>
              <p className="folds-go">
                {service.own && <Link className="btn" href={service.own.href}>{service.own.label}<Arrow /></Link>}
                <Link className={service.own ? "go" : "btn"} href={service.contact}>{labels.discuss}<Arrow /></Link>
              </p>
            </div>
          </article>
        ))}
        <div ref={(element) => { texts.current[9] = element; }} className="folds-text folds-text--end" data-cue={cue(9)} style={{ order: 20 }}>
          <h2 className="display">{closing.title}</h2>
          <p className="folds-go"><Link className="btn" href={closing.href}>{closing.cta}<Arrow /></Link></p>
        </div>
      </div>
    </section>
  );
}
