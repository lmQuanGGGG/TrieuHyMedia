"use client";

import { useEffect, useRef } from "react";
import { SoundButton } from "@/src/components/SoundButton";

type Props = { src: string; poster: string; label: string; soundOn: string; soundOff: string };

/** Phim ngắn quay trong lớp. Chỉ tải và chạy (không tiếng) khi vào màn hình; ai bật giảm chuyển động thì tự bấm phát. */
export function ClassFilm({ src, poster, label, soundOn, soundOff }: Props) {
  const film = useRef<HTMLVideoElement>(null);
  useEffect(() => {
    const video = film.current;
    if (!video || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const seen = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) video.play().catch(() => undefined);
      else video.pause();
    }, { threshold: 0.25 });
    video.controls = false;
    seen.observe(video);
    return () => seen.disconnect();
  }, []);
  return (
    <>
      <figure className="teach-shot">
        <video ref={film} src={src} poster={poster} aria-label={label} muted loop playsInline controls preload="none" />
      </figure>
      <p>{label}</p>
      <SoundButton film={film} on={soundOn} off={soundOff} />
    </>
  );
}
