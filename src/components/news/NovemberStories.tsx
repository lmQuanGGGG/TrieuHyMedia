"use client";

import { useEffect, useRef, useState } from "react";
import type { Locale } from "@/src/content/site";
import { novemberStories } from "@/src/content/novemberStories";

const assets = "/news/2011-11/";

/** Ba tin tháng 11, mỗi tin một video dọc; chỉ phát video đang nhìn thấy, mỗi lúc chỉ một video có tiếng. */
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

  useEffect(() => {
    root.current?.querySelectorAll<HTMLVideoElement>("video[data-video]").forEach((video) => {
      const on = video.dataset.video === sound;
      video.muted = !on;
      if (on) video.play().catch(() => undefined);
    });
  }, [sound]);

  return (
    <div ref={root} className="nvs">
      {t.stories.map((story, index) => (
        <section key={story.id} id={`tin-${story.id}`} className={`nvs-story${index % 2 ? " nvs-story--flip" : ""}`} aria-labelledby={`nvs-${story.id}`}>
          <div className="site-container nvs-grid">
            <div className="nvs-copy" data-reveal>
              <p className="nvs-meta">
                <time dateTime={story.date.split(".").reverse().join("-")}>{story.date}</time>
                <span>{story.label}</span>
              </p>
              <h2 id={`nvs-${story.id}`}>{story.title}</h2>
              <p className="nvs-body">{story.body}</p>
            </div>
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
          </div>
        </section>
      ))}
    </div>
  );
}
