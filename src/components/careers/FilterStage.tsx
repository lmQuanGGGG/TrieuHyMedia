"use client";

import { useMemo } from "react";
import { Still } from "@/src/components/Still";
import type { FilterData } from "@/src/fx/filter/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/filter/scene").then((m) => m.default);

const PHOTOS: FilterData = {
  wide: { src: "/careers-shoot.webp", focus: [0.9, 0.3], lift: 1.16 },
  tall: { src: "/careers-team-moment.webp", focus: [0.8, 0.5], lift: 1.7 },
};

/** Lời dặn cách quay, đặt trên một tấm ảnh nắng: tấm kính lọc lạnh che trước ống kính được rút ra, màu thật hiện lại. */
export function FilterStage({ title, text }: { title: string; text: string }) {
  const root = useStage<FilterData>({ make, data: useMemo(() => PHOTOS, []) });
  return (
    <section ref={root} className="stage sunny dark" data-tone="dark" style={{ "--travel": 150 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/filter/cho" shapes={[[56, 62], [60, 69], [70, 72], [74, 79.9], [120, 120], [144, 144], [160, 160], [177, 205], [206]]} hold={["90% 30%", "80% 50%"]} flat={[PHOTOS.wide.src, PHOTOS.tall.src]} />
        </div>
        <div className="sunny-text">
          <h2 className="title">{title}</h2>
          <p className="lead">{text}</p>
        </div>
      </div>
    </section>
  );
}
