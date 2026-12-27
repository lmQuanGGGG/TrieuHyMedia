"use client";

import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import { Still } from "@/src/components/Still";
import type { Locale } from "@/src/content/site";
import { COUNT, END, INTRO, lesson, OPEN, spoken } from "@/src/fx/edit/beats";
import type { EditData } from "@/src/fx/edit/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/edit/scene").then((m) => m.default);

type Session = { sessionNumber: string; title: string; tag: string; items: readonly string[]; tools: readonly string[] };
type Phase = { phaseNumber: string; phaseTitle: string; sessions: readonly Session[] };
type Props = {
  locale: Locale;
  open: { by: string; title: string; headline: string; price?: { now: string; was: string; help: string }; register: string; browse: string };
  intro: { title: string; text: string };
  phases: readonly Phase[];
  labels: { phase: string; session: string };
  close: { line: string; stats: readonly { value: string; label: string }[]; register: string };
};

/** Trang kịch bản và dòng chữ cuối phim trên màn hình, tả đúng cảnh quay sẽ thành hình ở mấy buổi sau. */
const FILM: Record<Locale, Omit<EditData, "play">> = {
  vi: {
    script: ["CẢNH 1. NỘI. PHÒNG DỰNG PHIM - ĐÊM", "", "Đèn chao rọi xuống bàn gỗ dài.", "Bốn người cúi trên bốn máy tính.", "Ngoài kính, vườn lên đèn.", "", "Máy quay đẩy chậm vào giữa bàn."],
    credit: "Kịch bản, đạo diễn, dựng phim: bạn",
  },
  en: {
    script: ["SCENE 1. INT. EDITING ROOM - NIGHT", "", "Lamps over a long wooden table.", "Four people at four laptops.", "Outside, the garden lights come on.", "", "The camera slowly pushes in."],
    credit: "Written, directed and edited by you",
  },
  zh: {
    script: ["第1场 内景 剪辑室 夜", "", "吊灯照着长长的木桌。", "四个人埋头在四台电脑前。", "玻璃外，花园的灯亮了。", "", "镜头缓缓推向桌子中央。"],
    credit: "编剧、导演、剪辑：你",
  },
  ko: {
    script: ["장면 1. 실내. 편집실 - 밤", "", "펜던트 조명이 긴 나무 책상을 비춘다.", "네 사람이 노트북 앞에 앉아 있다.", "유리창 너머 정원에 불이 켜진다.", "", "카메라가 천천히 책상으로 다가간다."],
    credit: "각본, 연출, 편집: 당신",
  },
};

const cue = ([from, to]: readonly [number, number], fade: number) => `${from.toFixed(4)} ${to.toFixed(4)} ${fade}`;

/** Phòng dựng phim ban đêm: trên màn hình, một cảnh quay lớn dần qua mười lăm buổi, từ trang kịch bản tới ảnh tốt nghiệp. */
export function EditStage({ locale, open, intro, phases, labels, close }: Props) {
  const line = useRef<HTMLElement>(null);
  const data = useMemo<EditData>(() => ({ ...FILM[locale], play: (at) => line.current?.style.setProperty("--play", at.toFixed(3)) }), [locale]);
  const root = useStage<EditData>({ make, data });
  const starts = phases.map((_, i) => phases.slice(0, i).reduce((sum, { sessions }) => sum + sessions.length, 0));

  return (
    <section ref={root} className="stage edit dark" data-tone="dark" style={{ "--travel": 980 }}>
      <span id="curriculum" className="stage-mark" style={{ "--at": INTRO[0] + 0.014, order: 1 }} />
      {phases.map((phase, i) => <span key={phase.phaseNumber} id={`phase-${i + 1}`} className="stage-mark" style={{ "--at": lesson(starts[i]) + 0.012, order: 2 + i * 2 }} />)}
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/edit/cho" shapes={[[56, 62], [60, 69], [70, 79.9], [144, 144], [160]]} hold={["65% 50%", "50% 47.5%"]} flat={["/fx/edit/mo.webp", "/fx/edit/mo-doc.webp"]} first />
        </div>

        <header className="edit-text edit-open" data-cue={cue(OPEN, 0.014)} style={{ "--on": 1 }}>
          <p className="edit-by">{open.by}</p>
          <h1 className="display">{open.title}</h1>
          <p className="lead">{open.headline}</p>
          {open.price && (
            <p className="edit-price">
              <strong>{open.price.now}</strong> <del>{open.price.was}</del>
              <span>{open.price.help}</span>
            </p>
          )}
          <p className="edit-go">
            <a className="btn" href="#register">{open.register}<Arrow /></a>
            <a className="go" href="#curriculum">{open.browse}</a>
          </p>
        </header>

        <div className="edit-text edit-intro" data-cue={cue(INTRO, 0.012)} style={{ order: 1 }}>
          <h2 className="title">{whole(intro.title)}</h2>
          <p className="lead">{intro.text}</p>
        </div>

        {phases.map((phase, i) => (
          <section key={phase.phaseNumber} className="edit-phase" style={{ order: 3 + i * 2 }}>
            <h3 className="edit-phase-name" data-cue={cue([lesson(starts[i]) + 0.001, lesson(starts[i] + phase.sessions.length) - 0.001], 0.008)}>
              <span>{labels.phase} {Number(phase.phaseNumber)}</span> {phase.phaseTitle}
            </h3>
            {phase.sessions.map((one, k) => (
              <article key={one.sessionNumber} className="edit-text edit-lesson" data-cue={cue(spoken(starts[i] + k), 0.008)}>
                {/* eslint-disable-next-line @next/next/no-img-element -- chỉ hiện ở bản tĩnh, bản có chuyển động không tải */}
                <img className="edit-still" src={`/fx/edit/${starts[i] + k + 1}.webp`} alt="" width={800} height={450} loading="lazy" />
                <p className="edit-no">{locale === "zh" ? `第 ${Number(one.sessionNumber)} 节` : `${labels.session} ${Number(one.sessionNumber)}`} <span>{one.tag}</span></p>
                <h4 className="subtitle">{whole(one.title, "Veo 3", "Seedance 2.0", "Voice AI")}</h4>
                <ul>{one.items.map((item) => <li key={item}>{item}</li>)}</ul>
                <p className="edit-tools">{one.tools.join(" · ")}</p>
              </article>
            ))}
          </section>
        ))}

        <nav ref={line} className="edit-line" aria-label={intro.title} data-cue={cue([lesson(0), lesson(COUNT)], 0.008)}>
          {phases.map((phase, i) => (
            <a key={phase.phaseNumber} href={`#phase-${i + 1}`} style={{ "--from": starts[i], "--many": phase.sessions.length }}>
              <span>{phase.phaseTitle}</span>
              <i aria-hidden="true" />
            </a>
          ))}
        </nav>

        <div className="edit-text edit-end" data-cue={cue(END, 0.014)} style={{ order: 20 }}>
          <h2 className="title">{whole(close.line)}</h2>
          <dl>
            {close.stats.map(({ value, label }) => (
              <div key={label}><dt>{label}</dt><dd>{Number(value)}</dd></div>
            ))}
          </dl>
          <a className="btn" href="#register">{close.register}<Arrow /></a>
        </div>
      </div>
    </section>
  );
}
