"use client";

import { useMemo, type ReactNode } from "react";
import { Still } from "@/src/components/Still";
import type { CameraData } from "@/src/fx/camera/scene";
import type { Frame } from "@/src/fx/stage";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/camera/scene").then((module) => module.default);
const TRAVEL = 360;

type Props = {
  /** Tiêu đề và nút, nằm cạnh ống kính lúc mở trang. */
  head: ReactNode;
  /** Lời giới thiệu, hiện khi ống kính quay mặt lại. */
  intro: ReactNode;
  /** Phần giới thiệu công ty, nằm cạnh tấm ảnh lúc nó thu về khung. */
  about: ReactNode;
  photoAlt: string;
};

/** Mở trang chủ: vòng ra trước mặt máy quay, tiến vào ống kính, lá khẩu mở ra ảnh thật của đội, rồi ảnh thu về cạnh phần giới thiệu. */
export function LensStage({ head, intro, about, photoAlt }: Props) {
  const data = useMemo<CameraData>(() => ({
    folder: "/fx/camera/v1",
    photo: "/fx/camera/v1/doi.webp",
    hold: [0.5, 0.42],
    paper: [0.957, 0.957, 0.937],
    // Khung ảnh lúc cuối do CSS của trang quyết định; cảnh chỉ đo lại rồi thu ảnh về đúng chỗ đó.
    frame(width, height) {
      const photo = document.querySelector<HTMLElement>(".lens-photo"), pin = photo?.closest<HTMLElement>(".stage-pin");
      if (!photo || !pin) return [0.5, 0.2, 0.44, 0.6];
      const box = photo.getBoundingClientRect(), base = pin.getBoundingClientRect();
      return [(box.left - base.left) / width, (box.top - base.top) / height, box.width / width, box.height / height];
    },
  }), []);
  const root = useStage<CameraData>({
    make,
    data,
    onFrame: ({ p }: Frame) => {
      const tone = p > 0.73 ? "light" : "dark";
      if (root.current && root.current.dataset.tone !== tone) root.current.dataset.tone = tone;
    },
  });

  return (
    <section ref={root} className="stage lens" data-tone="dark" style={{ "--travel": TRAVEL }}>
      <span id="about" className="stage-mark" />
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/camera/v1/cho" shapes={[[56, 69], [70, 79.9], [144, 144], [160]]} hold={["35% 62%", "50% 62%"]} flat={["/fx/camera/v1/mo.webp", "/fx/camera/v1/mo-doc.webp"]} first />
        </div>
        <div className="lens-head" data-cue="-1 0.12 0.075" style={{ "--on": 1 }}>{head}</div>
        <div className="lens-intro" data-cue="0.27 0.49 0.05">{intro}</div>
        <div className="lens-about" data-cue="0.945 2 0.045">
          <div className="lens-text">{about}</div>
          {/* eslint-disable-next-line @next/next/no-img-element -- cùng một tệp với tấm ảnh trong cảnh nên không tải hai lần */}
          <img className="lens-photo" src="/fx/camera/v1/doi.webp" alt={photoAlt} width={1672} height={941} loading="lazy" />
        </div>
      </div>
    </section>
  );
}
