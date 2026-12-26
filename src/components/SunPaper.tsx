"use client";

import type { ReactNode } from "react";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/sunlit/scene").then((m) => m.default);

/** Tờ giấy có nắng cửa sổ đi qua, làm nền cho các trang chữ dài. Nền chỉ là ánh sáng loang nên vẽ ở cỡ nhỏ là đủ. */
export function SunPaper({ children }: { children: ReactNode }) {
  const root = useStage<null>({ make, data: null, pixels: 6e5 });
  return (
    <article ref={root} className="sunlit" data-tone="light">
      <div className="stage-pin sunlit-light" aria-hidden="true"><div className="stage-view" data-stage-view /></div>
      {children}
    </article>
  );
}
