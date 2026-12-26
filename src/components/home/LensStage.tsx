"use client";

import { useMemo, type ReactNode } from "react";
import type { CameraData } from "@/src/fx/camera/scene";
import type { LensData } from "@/src/fx/lens/scene";
import type { Frame, Make } from "@/src/fx/stage";
import { useStage } from "@/src/fx/useStage";

type Data = LensData & CameraData;
// Màn hình ngang chiếu dãy khung hình dựng bằng Blender; màn hình dọc dùng ống kính vẽ trực tiếp cho tới khi có bộ khung dọc.
const make = (): Promise<Make<Data>> => (window.innerWidth / window.innerHeight < 0.8
  ? import("@/src/fx/lens/scene").then((module) => module.default)
  : import("@/src/fx/camera/scene").then((module) => module.default));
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

/** Mở trang chủ: ống kính quay mặt lại, lá khẩu mở ra ảnh thật của đội, rồi ảnh thu về cạnh phần giới thiệu. */
export function LensStage({ head, intro, about, photoAlt }: Props) {
  const data = useMemo<Data>(() => ({
    folder: "/fx/camera/v1",
    room: "/fx/lens/phong.webp",
    back: "/fx/lens/phong-mo.webp",
    photo: "/fx/lens/doi.webp",
    hold: [0.5, 0.42],
    engraved: "TRIEU HY MEDIA",
    font: "Archivo, sans-serif",
    paper: [0.957, 0.957, 0.937],
    // Khung ảnh lúc cuối do CSS của trang quyết định; cảnh chỉ đo lại rồi thu ảnh về đúng chỗ đó.
    frame(width, height) {
      const photo = document.querySelector<HTMLElement>(".lens-photo"), pin = photo?.closest<HTMLElement>(".stage-pin");
      if (!photo || !pin) return [0.5, 0.2, 0.44, 0.6];
      const box = photo.getBoundingClientRect(), base = pin.getBoundingClientRect();
      return [(box.left - base.left) / width, (box.top - base.top) / height, box.width / width, box.height / height];
    },
  }), []);
  const root = useStage<Data>({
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
          <picture>
            <source media="(max-aspect-ratio: 4/5)" srcSet="/fx/lens/mo-doc.webp" />
            <img className="stage-still" src="/fx/camera/v1/mo.webp" alt="" fetchPriority="high" />
          </picture>
        </div>
        <div className="lens-head" data-cue="-1 0.12 0.075" style={{ "--on": 1 }}>{head}</div>
        <div className="lens-intro" data-cue="0.27 0.49 0.05">{intro}</div>
        <div className="lens-about" data-cue="0.945 2 0.045">
          <div className="lens-text">{about}</div>
          {/* eslint-disable-next-line @next/next/no-img-element -- cùng một tệp với tấm ảnh trong cảnh nên không tải hai lần */}
          <img className="lens-photo" src="/fx/lens/doi.webp" alt={photoAlt} width={1672} height={941} loading="lazy" />
        </div>
      </div>
    </section>
  );
}
