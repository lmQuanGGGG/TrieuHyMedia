"use client";

import Link from "next/link";
import { useMemo } from "react";
import { Arrow } from "@/src/components/Arrow";
import type { SignData } from "@/src/fx/sign/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/sign/scene").then((module) => module.default);

/** Kết trang: tấm biển thật của công ty sáng đèn từng ô, kèm lời mời liên hệ. */
export function SignStage({ title, text, cta, href }: { title: string; text: string; cta: string; href: string }) {
  const data = useMemo<SignData>(() => ({ photo: "/fx/sign/bien.webp" }), []);
  const root = useStage<SignData>({ make, data });

  return (
    <section ref={root} className="stage sign dark" data-tone="dark" style={{ "--travel": 170 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          {/* eslint-disable-next-line @next/next/no-img-element -- ảnh chờ, cùng tệp với ảnh trong cảnh */}
          <img className="stage-still sign-still" src="/fx/sign/bien.webp" alt="TRIEU HY MEDIA" loading="lazy" />
        </div>
        <div className="sign-text">
          <h2 className="title">{title}</h2>
          <p>{text}</p>
          <Link href={href} className="btn">{cta}<Arrow /></Link>
        </div>
      </div>
    </section>
  );
}
