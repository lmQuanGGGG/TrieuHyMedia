"use client";

import { Fragment, useEffect, useRef, useState, type CSSProperties } from "react";
import type { Locale } from "@/src/content/site";
import { teacherDay2011 } from "@/src/content/teacherDay2011";

const assets = "/news/2011/";
const heroCards = ["ai-film", "nature-artists", "tri-an"] as const;
type VideoId = (typeof heroCards)[number];
/** Ảnh trên thẻ xoè ở hero: 2 thẻ đầu là bìa thiệp tri ân, thẻ cuối là khung hình video. */
const heroCovers: Record<VideoId, { src: string; bg?: string }> = {
  "ai-film": { src: "cover-vulee.jpg", bg: "#131d22" },
  "nature-artists": { src: "cover-sarah.jpg", bg: "#3b1b2c" },
  "tri-an": { src: "tri-an.jpg" },
};
const clamp = (n: number) => Math.max(0, Math.min(1, n));

/** Vòng khẩu độ vàng, lấy cảm hứng từ thiệp gửi thầy Vu Lee. */
function Aperture({ className }: { className?: string }) {
  const blades = Array.from({ length: 8 }, (_, i) => i * 45);
  const ticks = Array.from({ length: 60 }, (_, i) => i * 6);
  return (
    <svg className={className} viewBox="0 0 200 200" aria-hidden="true">
      <circle cx="100" cy="100" r="96" fill="none" stroke="currentColor" strokeWidth=".6" opacity=".55" />
      <circle cx="100" cy="100" r="84" fill="none" stroke="currentColor" strokeWidth=".4" opacity=".4" />
      {ticks.map((a) => (
        <line key={a} x1="100" y1="4" x2="100" y2={a % 30 === 0 ? 14 : 9} stroke="currentColor" strokeWidth=".6" opacity=".6" transform={`rotate(${a} 100 100)`} />
      ))}
      {blades.map((a) => (
        <path key={a} d="M100 100 L100 30 Q132 44 148 78 Z" fill="none" stroke="currentColor" strokeWidth=".7" opacity=".7" transform={`rotate(${a} 100 100)`} />
      ))}
    </svg>
  );
}

/** Những đường sóng mảnh, lấy cảm hứng từ thiệp gửi cô Sarah. */
function Waves({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 200 200" aria-hidden="true">
      {Array.from({ length: 11 }, (_, i) => (
        <path
          key={i}
          d={`M${18 + i * 3} 170 C ${40 + i * 4} ${70 - i * 3}, ${120 + i * 2} ${20 + i * 2}, ${176 - i * 2} ${96 + i * 4}`}
          fill="none"
          stroke="currentColor"
          strokeWidth=".7"
          opacity={0.35 + i * 0.05}
          pathLength={1}
        />
      ))}
    </svg>
  );
}

function Words({ text, className }: { text: string; className?: string }) {
  return (
    <span className={className} aria-label={text}>
      {text.split(" ").map((word, i) => (
        <Fragment key={i}>
          {i > 0 && " "}
          <span className="td20-word" style={{ "--i": i } as CSSProperties} aria-hidden="true">
            {word}
          </span>
        </Fragment>
      ))}
    </span>
  );
}

/** Một vế câu đối: chữ xếp dọc, mỗi dòng một chữ (tiếng Việt/Anh) hoặc một ký tự (Hán/Hàn). */
function Scroll({ text, side }: { text: string; side: "left" | "right" }) {
  const glyphs = text.includes(" ") ? text.split(" ") : Array.from(text);
  return (
    <div className={`td20-couplet-hang td20-couplet-hang--${side}`} data-reveal-td>
      {/* clip-path đặt ở thẻ con: nếu đặt trên phần tử được observe, Chrome coi diện tích = 0 và không bao giờ kích hoạt */}
      <p className="td20-couplet" aria-label={text}>
        {glyphs.map((glyph, i) => (
          <span key={i} aria-hidden="true">
            {glyph}
          </span>
        ))}
      </p>
    </div>
  );
}

export function TeacherDay2011({ locale, serifClassName }: { locale: Locale; serifClassName?: string }) {
  const t = teacherDay2011[locale];
  const root = useRef<HTMLElement>(null);
  const [theme, setTheme] = useState<"navy" | "plum" | "cream">("navy");
  const [sound, setSound] = useState<VideoId | null>(null);

  // Tiến trình cuộn: hero ghim (xoè thẻ), từng chương (nghiêng điện thoại), đoạn kết (mở khung video).
  useEffect(() => {
    const article = root.current;
    if (!article) return;
    const media = window.matchMedia("(prefers-reduced-motion: no-preference)");
    const hero = article.querySelector<HTMLElement>(".td20-hero");
    const chapters = Array.from(article.querySelectorAll<HTMLElement>(".td20-chapter"));
    const finale = article.querySelector<HTMLElement>(".td20-finale");
    let frame = 0;
    let target = 0;
    let current = 0;
    let last = 0;

    const render = (time: number) => {
      frame = 0;
      const dt = Math.min(time - (last || time - 16), 64);
      last = time;
      current += (target - current) * (1 - Math.exp(-dt / 90));
      if (Math.abs(target - current) < 0.0005) current = target;
      hero?.style.setProperty("--p", current.toFixed(4));

      const vh = window.innerHeight;
      chapters.forEach((chapter) => {
        const rect = chapter.getBoundingClientRect();
        chapter.style.setProperty("--cp", clamp((vh - rect.top) / (rect.height + vh)).toFixed(4));
      });
      if (finale) {
        const rect = finale.getBoundingClientRect();
        finale.style.setProperty("--fp", clamp((vh * 0.9 - rect.top) / (vh * 0.75)).toFixed(4));
      }
      if (current !== target) frame = requestAnimationFrame(render);
    };

    const schedule = () => {
      if (!media.matches) return;
      if (hero) target = clamp(-hero.getBoundingClientRect().top / Math.max(hero.offsetHeight - window.innerHeight, 1));
      if (!frame) { last = 0; frame = requestAnimationFrame(render); }
    };

    const sync = () => {
      article.classList.toggle("td20-motion", media.matches);
      if (!media.matches) {
        cancelAnimationFrame(frame);
        frame = 0;
        [hero, finale, ...chapters].forEach((el) => el?.style.removeProperty("--p"));
      }
      schedule();
    };

    sync();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    media.addEventListener("change", sync);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
      media.removeEventListener("change", sync);
    };
  }, []);

  // Hiện chữ khi vào khung, đổi màu nền theo chương, chỉ phát video đang nhìn thấy.
  useEffect(() => {
    const article = root.current;
    if (!article) return;

    const reveal = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          reveal.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -12% 0px", threshold: 0.15 });
    article.querySelectorAll("[data-reveal-td]").forEach((el) => reveal.observe(el));

    const themes = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const next = (entry.target as HTMLElement).dataset.theme;
        if (entry.isIntersecting && (next === "navy" || next === "plum" || next === "cream")) setTheme(next);
      });
    }, { rootMargin: "-48% 0px -48% 0px" });
    article.querySelectorAll("[data-theme]").forEach((el) => themes.observe(el));

    const players = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const video = entry.target as HTMLVideoElement;
        if (entry.isIntersecting) {
          video.play().catch(() => undefined);
        } else {
          video.pause();
        }
      });
    }, { threshold: 0.35 });
    article.querySelectorAll("video").forEach((el) => players.observe(el));

    return () => {
      reveal.disconnect();
      themes.disconnect();
      players.disconnect();
    };
  }, [locale]);

  // Chỉ một video có tiếng tại một thời điểm.
  useEffect(() => {
    root.current?.querySelectorAll<HTMLVideoElement>("video[data-video]").forEach((video) => {
      const on = video.dataset.video === sound;
      video.muted = !on;
      if (on) {
        video.play().catch(() => undefined);
      }
    });
  }, [sound]);

  const goTo = (id: VideoId) => {
    root.current?.querySelector(`#td20-${id}`)?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const player = (id: VideoId, label: string) => (
    <div className="td20-phone">
      <video data-video={id} muted loop playsInline preload="metadata" poster={`${assets}${id}.jpg`} aria-label={label}>
        <source src={`${assets}${id}.mp4`} type="video/mp4" />
      </video>
      <button
        type="button"
        className="td20-sound"
        aria-pressed={sound === id}
        onClick={() => setSound((value) => (value === id ? null : id))}
      >
        <span className="td20-sound-bars" aria-hidden="true"><i /><i /><i /></span>
        {sound === id ? t.soundOff : t.soundOn}
      </button>
    </div>
  );

  return (
    <article ref={root} className={`td20 ${serifClassName ?? ""}`} data-active-theme={theme} aria-labelledby="td20-title">
      {/* 1. HERO GHIM: tiêu đề, rồi ba thẻ video xoè ra khi cuộn */}
      <section className="td20-hero" data-theme="navy">
        <div className="td20-hero-stage">
          <Aperture className="td20-hero-aperture" />
          <span className="td20-spark td20-spark--a" aria-hidden="true">✦</span>
          <span className="td20-spark td20-spark--b" aria-hidden="true">✦</span>
          <span className="td20-spark td20-spark--c" aria-hidden="true">✦</span>

          <div className="td20-hero-copy">
            <p className="td20-kicker">
              <span>{t.kicker}</span>
              <span aria-hidden="true">/</span>
              <time dateTime="2026-11-20">20.11.2026</time>
            </p>
            <h1 id="td20-title" aria-label={`${t.title[0]} ${t.title[1]}`}>
              {t.title.map((line, row) => (
                <span key={line} className={`td20-title-line td20-title-line--${row}`} aria-hidden="true">
                  {Array.from(line).map((char, i) => (
                    <span key={i} className="td20-char" style={{ "--i": i + row * 6 } as CSSProperties}>
                      {char === " " ? " " : char}
                    </span>
                  ))}
                </span>
              ))}
            </h1>
            <p className="td20-lead">{t.lead}</p>
          </div>

          <div className="td20-fan">
            {heroCards.map((id, i) => (
              <button
                key={id}
                type="button"
                className="td20-fan-card"
                style={{ "--k": i - 1 } as CSSProperties}
                onClick={() => goTo(id)}
                aria-label={t.cards[i]}
              >
                <span
                  className={`td20-fan-image${heroCovers[id].bg ? " td20-fan-image--cover" : ""}`}
                  style={{ backgroundImage: `url(${assets}${heroCovers[id].src})`, "--cover-bg": heroCovers[id].bg } as CSSProperties}
                />
                <span className="td20-fan-label">
                  <b>0{i + 1}</b>
                  {t.cards[i]}
                </span>
              </button>
            ))}
          </div>

          <span className="td20-scroll" aria-hidden="true">{t.scroll} ↓</span>
        </div>
      </section>

      {/* 2. HAI CHƯƠNG: thầy Vu Lee (navy) và cô Sarah (plum) */}
      {t.chapters.map((chapter, i) => (
        <section
          key={chapter.id}
          id={`td20-${chapter.id}`}
          className={`td20-chapter td20-chapter--${chapter.id}`}
          data-theme={i === 0 ? "navy" : "plum"}
        >
          <div className="site-container td20-chapter-grid">
            <div className="td20-chapter-media">
              <div className="td20-phone-wrap">
                {i === 0 ? <Aperture className="td20-ornament" /> : <Waves className="td20-ornament" />}
                {player(chapter.id, `${chapter.teacher} · ${chapter.subject}`)}
              </div>
            </div>
            <div className="td20-chapter-copy">
              <span className="td20-index" data-reveal-td aria-hidden="true">0{i + 1}</span>
              <p className="td20-eyebrow" data-reveal-td>{chapter.subject}</p>
              <h2 className="td20-teacher" data-reveal-td>{chapter.teacher}</h2>
              <h3 className="td20-chapter-title" data-reveal-td>
                <Words text={chapter.title} />
              </h3>
              <p className="td20-body" data-reveal-td>{chapter.body}</p>
              <blockquote className="td20-quote" data-reveal-td>
                <p>“{chapter.quote}”</p>
              </blockquote>
            </div>
          </div>
        </section>
      ))}

      {/* 3. ĐOẠN KẾT: khung video mở ra, nền sáng như mặt trong tấm thiệp */}
      <section id="td20-tri-an" className="td20-finale" data-theme="cream">
        <div className="site-container td20-finale-inner">
          <p className="td20-eyebrow" data-reveal-td>{t.finaleLabel}</p>
          <h2 className="td20-finale-title" data-reveal-td>
            <Words text={t.finaleTitle} />
          </h2>
          <div className="td20-finale-stage">
            <Scroll text={t.couplet[0]} side="left" />
            <div className="td20-finale-frame">
              <span className="td20-finale-glow" style={{ backgroundImage: `url(${assets}tri-an.jpg)` }} aria-hidden="true" />
              {player("tri-an", t.finaleTitle)}
            </div>
            <Scroll text={t.couplet[1]} side="right" />
          </div>
          <p className="td20-body td20-finale-body" data-reveal-td>{t.finaleBody}</p>
          <div className="td20-sign" data-reveal-td>
            <em>{t.signOff}</em>
            <strong>Hỷ Garden</strong>
            <svg viewBox="0 0 240 24" aria-hidden="true">
              <path d="M4 16 C 60 4, 120 22, 180 10 S 232 8, 236 12" pathLength={1} />
            </svg>
          </div>
        </div>
      </section>
    </article>
  );
}
