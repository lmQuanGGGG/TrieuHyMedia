"use client";

import { useMemo, type ReactNode } from "react";
import { Still } from "@/src/components/Still";
import { WAYS } from "@/src/fx/facade/beats";
import type { FacadeData } from "@/src/fx/facade/scene";
import { useStage } from "@/src/fx/useStage";

const make = () => import("@/src/fx/facade/scene").then((m) => m.default);

type Props = {
  head: ReactNode;
  waysTitle: string;
  ways: readonly (readonly [string, string])[];
  film: string;
  crop: FacadeData["crop"];
};

/** Khu nhà đêm: ô cửa cận cảnh là lời chào, 15 ô sáng là 15 tập miễn phí, cả toà nhà kéo rèm là gói đăng ký, ô mở rèm sau cùng là xem bằng quảng cáo. */
export function FacadeStage({ head, waysTitle, ways, film, crop }: Props) {
  const data = useMemo<FacadeData>(() => ({ film, crop, tiles: "/fx/facade/o-cua.webp", skip: 10 }), [film, crop]);
  const root = useStage<FacadeData>({ make, data, pixels: 2.4e6 });

  return (
    <section ref={root} className="stage night dark" data-tone="dark" style={{ "--travel": 520 }}>
      <div className="stage-pin">
        <div className="stage-view" data-stage-view>
          <Still at="/fx/facade/cho" shapes={[[66, 69], [79, 79.9], [144, 144], [160, 160], [182, 182], [206, 206], [270]]} flat={["/fx/facade/mo.webp", "/fx/facade/mo-doc.webp"]} first />
        </div>
        <div className="night-head" data-cue="-1 0.11 0.05" style={{ "--on": 1 }}>{head}</div>
        <div className="night-ways">
          <h2 className="night-label" data-cue={`${WAYS[0][0]} 2 0.03`}>{waysTitle}</h2>
          <ol>
            {ways.map(([title, text], i) => (
              <li key={title} data-cue={`${WAYS[i][0]} ${WAYS[i][1]} 0.03`}>
                <h3 className="title">{title}</h3>
                <p>{text}</p>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
