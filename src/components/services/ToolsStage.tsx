"use client";

import Link from "next/link";
import { useMemo, useRef } from "react";
import { Arrow } from "@/src/components/Arrow";
import { beat, spoken } from "@/src/fx/tools/beats";
import type { ToolsData } from "@/src/fx/tools/scene";
import { useStage } from "@/src/fx/useStage";
import { keep, whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/tools/scene").then((m) => m.default);

export type ToolsService = {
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
  services: readonly ToolsService[];
  labels: { scope: string; process: string; discuss: string; daily: string; self: string };
  closing: { title: string; cta: string; href: string };
};

const cue = (i: number) => `${spoken(i).map((at) => at.toFixed(4)).join(" ")} 0.012`;

/** Một kệ gỗ dài, mỗi món đồ nghề là một dịch vụ. Máy quay trượt dọc kệ, chữ đứng ngay trên mặt kệ; tới cuối kệ còn một chỗ trống. */
export function ToolsStage({ title, intro, services, labels, closing }: Props) {
  const texts = useRef<(HTMLElement | null)[]>([]);
  const data = useMemo<ToolsData>(() => ({ top: (i) => (texts.current[i]?.offsetTop ?? 0) / window.innerHeight || 0.55 }), []);
  const root = useStage<ToolsData>({ make, data });

  return (
    <section ref={root} className="stage tools" data-tone="light" style={{ "--travel": 940 }}>
      {services.map((service, i) => <span key={service.id} id={service.id} className="stage-mark" style={{ "--at": beat(i + 1), order: i + 1 }} />)}
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/tools/mo-doc.webp" />
            <img className="stage-still" src="/fx/tools/mo.webp" alt="" fetchPriority="high" />
          </picture>
        </div>
        <header ref={(element) => { texts.current[0] = element; }} className="tools-text tools-text--open" data-cue={cue(0)} style={{ "--on": 1 }}>
          <h1 className="display">{title}</h1>
          <p className="lead">{intro}</p>
        </header>
        {services.map((service, i) => (
          <article key={service.id} ref={(element) => { texts.current[i + 1] = element; }} className="tools-text" data-cue={cue(i + 1)} style={{ order: i + 1 }}>
            {/* eslint-disable-next-line @next/next/no-img-element -- chỉ hiện ở bản tĩnh, bản có chuyển động không tải */}
            <img className="tools-still" src={`/fx/tools/${i + 1}.webp`} alt="" width={960} height={720} loading="lazy" />
            <div>
              <p className="tools-group">{service.own ? labels.self : labels.daily}</p>
              <h2 className="title">{whole(keep(service.name))}</h2>
              <p className="tools-lead">{service.description}</p>
              <dl className="tools-facts">
                <div><dt>{labels.scope}</dt><dd>{service.scope}</dd></div>
                <div><dt>{labels.process}</dt><dd>{service.process}</dd></div>
              </dl>
              <p className="tools-go">
                {service.own && <Link className="btn" href={service.own.href}>{service.own.label}<Arrow /></Link>}
                <Link className={service.own ? "go" : "btn"} href={service.contact}>{labels.discuss}<Arrow /></Link>
              </p>
            </div>
          </article>
        ))}
        <div ref={(element) => { texts.current[9] = element; }} className="tools-text tools-text--end" data-cue={cue(services.length + 1)} style={{ order: 20 }}>
          <h2 className="display">{whole(keep(closing.title, "một dự án", "đang chờ", "bắt đầu"))}</h2>
          <p className="tools-go"><Link className="btn" href={closing.href}>{closing.cta}<Arrow /></Link></p>
        </div>
      </div>
    </section>
  );
}
