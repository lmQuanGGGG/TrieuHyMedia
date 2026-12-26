"use client";

import { mix } from "@/src/fx/ease";
import type { Frame } from "@/src/fx/stage";
import { useStage } from "@/src/fx/useStage";

/** Câu phụ đề có thật trong trình xem của CocoDrama, đặt theo đúng thứ tự năm ngôn ngữ của ứng dụng. */
const LINES = [["vi", "Anh sẽ thay đổi!"], ["th", "ผมจะเปลี่ยนตัวเอง!"], ["id", "Aku akan berubah!"], ["ms", "Saya akan berubah!"], ["en", "I will change!"]] as const;

type Props = { title: string; intro: string; languages: readonly string[]; markets: readonly string[] };

/** Một khung phim đứng yên, dòng phụ đề đổi qua năm thứ tiếng. */
export function SubtitleStage({ title, intro, languages, markets }: Props) {
  const share = 1 / LINES.length;
  const root = useStage<null>({
    data: null,
    onFrame: ({ p }: Frame) => root.current?.style.setProperty("--push", mix(1.07, 1, p).toFixed(4)),
  });

  return (
    <section ref={root} className="stage subs dark" data-tone="dark" style={{ "--travel": 300 }}>
      <div className="stage-pin">
        <div className="subs-film" aria-hidden="true" />
        <div className="subs-head">
          <h2 className="title">{title}</h2>
          <p className="lead">{intro}</p>
        </div>
        <ol className="subs-lines">
          {LINES.map(([lang, line], i) => {
            const cue = `${i === 0 ? -1 : (i * share).toFixed(3)} ${i === LINES.length - 1 ? 2 : ((i + 1) * share).toFixed(3)} 0.012`;
            return (
              <li key={lang} data-cue={cue} style={i === 0 ? { "--on": 1 } : undefined}>
                <span className="subs-line" lang={lang}>{line}</span>
                <span className="subs-where"><b>{languages[i]}</b> {markets[i]}</span>
              </li>
            );
          })}
        </ol>
      </div>
    </section>
  );
}
