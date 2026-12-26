"use client";

import { useEffect, useState, type RefObject } from "react";

type Props = { film: RefObject<HTMLVideoElement | null>; on: string; off: string; className?: string };

function switchSound(video: HTMLVideoElement) {
  const loud = video.muted;
  for (const other of document.querySelectorAll("video")) other.muted = true;
  video.muted = !loud;
  if (loud) video.play().catch(() => undefined);
}

/** Nút bật tắt tiếng của một đoạn phim. Mỗi lúc chỉ một phim có tiếng; phim bị cảnh cuộn dừng lại thì nút tự về trạng thái tắt. */
export function SoundButton({ film, on, off, className = "" }: Props) {
  const [loud, setLoud] = useState(false);
  useEffect(() => {
    const video = film.current;
    if (!video) return;
    const read = () => setLoud(!video.muted && video.volume > 0);
    video.addEventListener("volumechange", read);
    return () => video.removeEventListener("volumechange", read);
  }, [film]);
  return (
    <button type="button" className={`sound ${className}`} aria-pressed={loud} onClick={() => { if (film.current) switchSound(film.current); }}>
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M4 9.5v5h3.4L12 18.6V5.4L7.4 9.5H4z" fill="currentColor" />
        {loud ? <path d="M15.6 9a4.2 4.2 0 0 1 0 6M18.2 6.4a8 8 0 0 1 0 11.2" /> : <path d="m16 9.6 4.8 4.8m0-4.8L16 14.4" />}
      </svg>
      {loud ? off : on}
    </button>
  );
}
