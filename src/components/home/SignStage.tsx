"use client";

import Link from "next/link";
import { Arrow } from "@/src/components/Arrow";
import { Still } from "@/src/components/Still";
import type { SignData } from "@/src/fx/sign/scene";
import { useStage } from "@/src/fx/useStage";
import { whole } from "@/src/lib/keep";

const make = () => import("@/src/fx/sign/scene").then((module) => module.default);

/** Tấm biển trên ảnh và chín ô đèn của nó. Ô tên công ty sáng thứ hai, ngay sau dải phim. */
const SIGN: SignData = {
  photo: "/fx/sign/bien.webp",
  board: [0.154, 0.266, 0.846, 0.808],
  cells: [
    [0.176, 0.402, 0.302, 0.68],
    [0.308, 0.405, 0.703, 0.70],
    [0.187, 0.297, 0.458, 0.396],
    [0.462, 0.297, 0.705, 0.396],
    [0.711, 0.297, 0.812, 0.508],
    [0.704, 0.515, 0.824, 0.782],
    [0.505, 0.712, 0.69, 0.77],
    [0.31, 0.712, 0.505, 0.77],
    [0.187, 0.685, 0.302, 0.77],
  ],
};

/** Kết trang: tấm biển thật của công ty sáng đèn từng ô, kèm lời mời liên hệ. */
export function SignStage({ title, text, cta, href }: { title: string; text: string; cta: string; href: string }) {
  const root = useStage<SignData>({ make, data: SIGN });

  return (
    <section ref={root} className="stage sign dark" data-tone="dark" style={{ "--travel": 170 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/sign/cho" shapes={[[45, 69], [70, 79.9], [80, 120], [121, 159], [160]]} hold={["66.5% 50%", "50% 31%"]} flat={[SIGN.photo]} alt="TRIEU HY MEDIA" />
        </div>
        <div className="sign-text">
          <h2 className="title">{whole(title)}</h2>
          <p>{text}</p>
          <Link href={href} className="btn">{cta}<Arrow /></Link>
        </div>
      </div>
    </section>
  );
}
