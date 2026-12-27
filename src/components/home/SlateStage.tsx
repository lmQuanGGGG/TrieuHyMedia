"use client";

import Link from "next/link";
import { useMemo } from "react";
import { Arrow } from "@/src/components/Arrow";
import { Still } from "@/src/components/Still";
import { CLAP } from "@/src/fx/slate/beats";
import type { SlateData } from "@/src/fx/slate/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/slate/scene").then((module) => module.default);

type Props = {
  collaboration: string;
  title: string;
  subtitle: string;
  headline: string;
  description: string;
  stats: readonly { value: string; label: string }[];
  price: string;
  oldPrice: string;
  support: string;
  register: { label: string; href: string };
  tuition: { label: string; href: string };
};

/** Khoá học làm phim AI: thông tin in trên bảng cờ-lắp; gõ xong thì máy lấy nét vào buổi học thật. */
export function SlateStage({ collaboration, title, subtitle, headline, description, stats, price, oldPrice, support, register, tuition }: Props) {
  const data = useMemo<SlateData>(() => ({
    photo: "/fx/slate/giang.webp",
    folder: "/fx/slate/v2",
    hold: { wide: [0, 0.3], tall: [0.5, 0.4] },
    face: () => document.querySelector<HTMLElement>(".slate-face"),
  }), []);
  const root = useStage<SlateData>({ make, data });

  return (
    <section ref={root} className="stage slate dark" data-tone="dark" style={{ "--travel": 330 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/slate/cho" shapes={[[66, 69], [79, 79.9], [147, 159], [160, 181], [182, 205], [206]]} hold={["0% 32%", "50% 45%"]} flat={["/fx/slate/giang.webp"]} />
        </div>
        <div className="slate-face">
          <div className="slate-top">
            <p className="slate-by">{collaboration}</p>
            <h2 className="slate-name">{title}</h2>
          </div>
          <ul className="slate-stats">
            {stats.map(({ value, label }) => <li key={label}><strong>{value}</strong><span>{whole(label)}</span></li>)}
          </ul>
          <p className="slate-sub"><span>{whole(subtitle)}</span></p>
        </div>
        <div className="slate-text" data-cue={`${CLAP + 0.09} 2 0.07`}>
          <p className="subtitle">{whole(headline)}</p>
          <p className="slate-more">{description}</p>
          <p className="slate-price"><strong>{price}</strong><del>{oldPrice}</del><span>{support}</span></p>
          <div className="slate-buttons">
            <Link href={register.href} className="btn">{register.label}<Arrow /></Link>
            <Link href={tuition.href} className="btn btn--line">{tuition.label}</Link>
          </div>
        </div>
      </div>
    </section>
  );
}
