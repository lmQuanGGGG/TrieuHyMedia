"use client";

import { useEffect, useRef, useState, type CSSProperties } from "react";
import type { Locale } from "@/src/content/site";
import { novemberGalleries, novemberStories } from "@/src/content/novemberStories";

const assets = "/news/2011-11/";

/** Ba tin tháng 11, mỗi tin một video dọc hoặc một bộ ảnh; chỉ phát video đang nhìn thấy, mỗi lúc chỉ một video có tiếng. */
export function NovemberStories({ locale }: { locale: Locale }) {
  const t = novemberStories[locale];
  const root = useRef<HTMLDivElement>(null);
  const [sound, setSound] = useState<string | null>(null);

  useEffect(() => {
    const videos = root.current?.querySelectorAll<HTMLVideoElement>("video[data-video]");
    if (!videos) return;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const players = new IntersectionObserver(
      (entries) => entries.forEach((entry) => {
        const video = entry.target as HTMLVideoElement;
        if (entry.isIntersecting && !reduced) video.play().catch(() => undefined);
        else if (!entry.isIntersecting) video.pause();
      }),
      { threshold: 0.35 },
    );
    videos.forEach((video) => players.observe(video));
    return () => players.disconnect();
  }, []);

  // Hiện dần chữ, khung video và từng ảnh khi vào khung; ảnh lớn trôi nhẹ theo cuộn. Tắt hết khi người dùng chọn giảm chuyển động.
  useEffect(() => {
    const el = root.current;
    if (!el) return;
    const media = window.matchMedia("(prefers-reduced-motion: no-preference)");
    const galleries = Array.from(el.querySelectorAll<HTMLElement>(".nvs-gallery"));
    let frame = 0;

    const reveal = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          reveal.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -12% 0px", threshold: 0.15 });
    el.querySelectorAll("[data-reveal]").forEach((item) => reveal.observe(item));

    const render = () => {
      frame = 0;
      const viewport = window.innerHeight;
      galleries.forEach((gallery) => {
        const box = gallery.getBoundingClientRect();
        const progress = (viewport - box.top) / (viewport + box.height);
        gallery.style.setProperty("--p", Math.min(1, Math.max(0, progress)).toFixed(3));
      });
    };
    const schedule = () => {
      if (media.matches && !frame) frame = requestAnimationFrame(render);
    };
    const sync = () => {
      el.classList.toggle("nvs-motion", media.matches);
      schedule();
    };

    sync();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    media.addEventListener("change", sync);
    return () => {
      reveal.disconnect();
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
      media.removeEventListener("change", sync);
    };
  }, []);

  useEffect(() => {
    root.current?.querySelectorAll<HTMLVideoElement>("video[data-video]").forEach((video) => {
      const on = video.dataset.video === sound;
      video.muted = !on;
      if (on) video.play().catch(() => undefined);
    });
  }, [sound]);

  return (
    <div ref={root} className="nvs">
      {t.stories.map((story, index) => {
        const gallery = novemberGalleries[story.id];
        return (
        <section key={story.id} id={`tin-${story.id}`} className={`nvs-story${index % 2 ? " nvs-story--flip" : ""}${gallery ? " nvs-story--gallery" : ""}`} aria-labelledby={`nvs-${story.id}`}>
          <div className="site-container nvs-grid">
            <div className="nvs-copy" data-reveal>
              <p className="nvs-meta">
                <time dateTime={story.date.split(".").reverse().join("-")}>{story.date}</time>
                <span>{story.label}</span>
              </p>
              <h2 id={`nvs-${story.id}`}>{story.title}</h2>
              <p className="nvs-body">{story.body}</p>
            </div>
            {gallery ? (
              <figure className="nvs-gallery" data-reveal>
                {gallery.map((name, photo) => (
                  <span key={name} className="nvs-shot" style={{ "--i": photo } as CSSProperties}>
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={`${assets}${story.id}/${name}.webp`}
                      alt={photo === 0 ? story.label : ""}
                      loading="lazy"
                      decoding="async"
                    />
                  </span>
                ))}
              </figure>
            ) : (
            <figure className="nvs-phone" data-reveal>
              <video data-video={story.id} muted loop playsInline preload="metadata" poster={`${assets}${story.id}.jpg`} aria-label={story.label}>
                <source src={`${assets}${story.id}.mp4`} type="video/mp4" />
              </video>
              <button
                type="button"
                className="nvs-sound"
                aria-pressed={sound === story.id}
                onClick={() => setSound((current) => (current === story.id ? null : story.id))}
              >
                {sound === story.id ? t.soundOff : t.soundOn}
              </button>
            </figure>
            )}
          </div>
        </section>
        );
      })}
    </div>
  );
}
