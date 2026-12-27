"use client";

import { useMemo, useRef } from "react";
import { Still } from "@/src/components/Still";
import type { PostData } from "@/src/fx/post/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/post/scene").then((m) => m.default);

type Props = { eyebrow: string; title: string; intro: string; number: string; street: string; name: string; head: readonly string[]; fields: readonly string[] };

/** Đầu trang liên hệ: tường vôi vàng, biển số nhà và hộp thư. Lá thư trượt ra, bung thành tờ giấy phủ kín khung để phần điền thông tin nằm ngay trên đó. */
export function PostStage({ eyebrow, title, intro, number, street, name, head, fields }: Props) {
  const words = useRef<HTMLDivElement>(null);
  const data = useMemo<PostData>(() => ({ words: () => words.current, number, street, name, head, fields }), [number, street, name, head, fields]);
  const root = useStage<PostData>({ make, data });

  return (
    <section ref={root} className="stage post" data-tone="light" style={{ "--travel": 260 }}>
      <div className="stage-pin">
        <div ref={words} className="post-words">
          <p className="post-eyebrow">{eyebrow}</p>
          <h1 className="display">{whole(title)}</h1>
          <p className="lead">{intro}</p>
        </div>
        <div className="stage-view" data-stage-view>
          <Still at="/fx/post/cho" shapes={[[66, 69], [79, 79.9], [80, 119], [120, 139], [140, 154], [160, 160], [182, 182], [206, 206], [270]]} hold={["73.5% 50%", "50% 50%"]} flat={["/fx/post/mo.webp", "/fx/post/mo-doc.webp"]} first />
        </div>
      </div>
    </section>
  );
}
