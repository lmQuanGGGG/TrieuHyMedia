"use client";

import { useEffect, useRef, type ReactNode } from "react";

const clamp = (n: number) => Math.max(0, Math.min(1, n));

/** 00:00:12:05 — timecode kiểu máy quay (giờ:phút:giây:khung hình, 25 fps). */
function timecode(seconds: number) {
  const frames = Math.floor((seconds % 1) * 25);
  const s = Math.floor(seconds);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${pad(Math.floor(s / 3600))}:${pad(Math.floor(s / 60) % 60)}:${pad(s % 60)}:${pad(frames)}`;
}

/**
 * Bộ hiệu ứng cuộn dùng chung (trang khóa học, dịch vụ, tuyển dụng, CocoDrama, Hỷ Garden),
 * gắn theo data-attribute để phần markup vẫn render ở server:
 * - [data-ws-hero]     : section ghim, CSS của từng trang đọc tiến trình --p (0 → 1)
 * - [data-ws-strip]    : dải phim chạy ngang khi cuộn dọc (track = [data-ws-track]), lặp vòng liền mạch;
 *                        thêm data-ws-center để khung đang xem nằm giữa màn hình
 * - [data-ws-parallax] : ảnh trượt nhẹ ngược chiều cuộn
 * - [data-ws-marquee]  : dòng chữ chạy ngang liên tục (data-dir = 1 | -1 đổi chiều)
 * - [data-ws-ticket]   : tiến trình đi vào màn hình --tp (0 → 1), vd. tấm vé xoay thẳng dần
 */
export function PageScrollFx({ children, className }: { children: ReactNode; className?: string }) {
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const page = root.current;
    if (!page) return;
    const motion = window.matchMedia("(prefers-reduced-motion: no-preference)");
    const hero = page.querySelector<HTMLElement>("[data-ws-hero]");
    const strip = page.querySelector<HTMLElement>("[data-ws-strip]");
    const track = page.querySelector<HTMLElement>("[data-ws-track]");
    const counter = page.querySelector<HTMLElement>("[data-ws-counter]");
    const frames = Array.from(page.querySelectorAll<HTMLElement>("[data-ws-frame]"));
    const parallax = Array.from(page.querySelectorAll<HTMLElement>("[data-ws-parallax]"));
    const marquees = Array.from(page.querySelectorAll<HTMLElement>("[data-ws-marquee]"));
    const tickets = Array.from(page.querySelectorAll<HTMLElement>("[data-ws-ticket]"));
    let raf = 0;
    let travel = 0;
    let startOffset = 0;
    let pinned = false;
    // Khung đang hiển thị trên dải: bản gốc + các bản sao để lặp vòng
    let loopFrames: HTMLElement[] = frames;
    let stripClones: HTMLElement[] = [];

    const clearLoop = () => {
      stripClones.forEach((node) => node.remove());
      stripClones = [];
      loopFrames = frames;
    };

    const cloneSet = () => frames.map((frame) => {
      const copy = frame.cloneNode(true) as HTMLElement;
      copy.setAttribute("aria-hidden", "true");
      copy.setAttribute("data-ws-clone", "");
      copy.querySelectorAll("[id]").forEach((el) => el.removeAttribute("id"));
      copy.removeAttribute("id");
      // Bản sao không được theo dõi hiệu ứng viết chữ: hiện sẵn toàn bộ chữ.
      copy.querySelectorAll<HTMLElement>(".bw-word").forEach((word) => word.parentElement?.classList.add("bw-on"));
      copy.querySelectorAll<HTMLElement>(".sw-word").forEach((word) => word.classList.add("is-lit"));
      return copy;
    });

    /** Nhân bản các khung ra hai phía để dải chạy vòng tròn, không bao giờ hở đầu hay cuối. */
    const buildLoop = () => {
      if (!strip || !track || frames.length === 0) return;
      clearLoop();
      const first = frames[0];
      const vw = window.innerWidth;
      const anchor = strip.hasAttribute("data-ws-center") ? vw / 2 - first.offsetWidth / 2 : first.offsetLeft;

      const probe = cloneSet();
      probe.forEach((node) => track.appendChild(node));
      stripClones.push(...probe);
      const setWidth = probe[0].offsetLeft - first.offsetLeft;
      if (setWidth <= 0) return;

      const copies = Math.ceil(vw / setWidth) + 1;
      for (let i = 1; i < copies; i += 1) {
        const after = cloneSet();
        after.forEach((node) => track.appendChild(node));
        stripClones.push(...after);
      }
      for (let i = 0; i < copies; i += 1) {
        const before = cloneSet();
        const batch = document.createDocumentFragment();
        before.forEach((node) => batch.appendChild(node));
        track.insertBefore(batch, track.firstChild);
        stripClones.push(...before);
      }
      loopFrames = Array.from(track.querySelectorAll<HTMLElement>("[data-ws-frame]"));
      travel = setWidth;
      startOffset = first.offsetLeft - anchor;
    };

    const render = () => {
      raf = 0;
      const vh = window.innerHeight;

      if (hero) {
        const p = clamp(-hero.getBoundingClientRect().top / Math.max(hero.offsetHeight - vh, 1));
        hero.style.setProperty("--p", p.toFixed(4));
      }

      if (strip && track) {
        if (pinned) {
          const p = clamp(-strip.getBoundingClientRect().top / Math.max(strip.offsetHeight - vh, 1));
          track.style.transform = `translate3d(${(-(startOffset + p * travel)).toFixed(1)}px, 0, 0)`;
          strip.style.setProperty("--sp", p.toFixed(4));
        }
        // Buổi đang nằm giữa màn hình
        const mid = window.innerWidth / 2;
        let active = loopFrames[0];
        let best = Infinity;
        loopFrames.forEach((frame) => {
          const r = frame.getBoundingClientRect();
          const offset = (r.left + r.width / 2 - mid) / window.innerWidth;
          const d = Math.abs(offset) * window.innerWidth;
          if (d < best) { best = d; active = frame; }
          // Độ lệch khỏi tâm màn hình (-1 … 1) cho hiệu ứng xếp thẻ 3D
          const clamped = Math.max(-1, Math.min(1, offset * 2));
          frame.style.setProperty("--d", clamped.toFixed(3));
          frame.style.setProperty("--ad", Math.abs(clamped).toFixed(3));
        });
        if (counter && active?.dataset.wsFrame) counter.textContent = active.dataset.wsFrame;
        loopFrames.forEach((frame) => frame.classList.toggle("is-active", frame === active));
      }

      parallax.forEach((el) => {
        const r = el.parentElement?.getBoundingClientRect();
        if (!r) return;
        const offset = (r.top + r.height / 2 - vh / 2) / vh;
        el.style.transform = `translate3d(0, ${(offset * -12).toFixed(2)}%, 0) scale(1.18)`;
      });

      tickets.forEach((ticket) => {
        const r = ticket.getBoundingClientRect();
        ticket.style.setProperty("--tp", clamp((vh - r.top) / (vh * 0.7)).toFixed(4));
      });
    };

    const schedule = () => {
      if (!motion.matches) return;
      if (!raf) raf = requestAnimationFrame(render);
    };

    const measure = () => {
      page.classList.toggle("ws-motion", motion.matches);
      pinned = motion.matches && window.innerWidth > 760 && !!strip && !!track;
      if (strip && track) {
        if (pinned) {
          // Chạy hết một vòng dải rồi nối liền về khung 01.
          track.style.removeProperty("transform");
          buildLoop();
          strip.style.height = `${travel + window.innerHeight}px`;
        } else {
          strip.style.removeProperty("height");
          track.style.removeProperty("transform");
          clearLoop();
        }
      }
      if (!motion.matches) {
        parallax.forEach((el) => el.style.removeProperty("transform"));
        hero?.style.removeProperty("--p");
        tickets.forEach((el) => el.style.removeProperty("--tp"));
        return;
      }
      schedule();
    };

    // Chỉ phát video khi đang nhìn thấy; timecode chạy theo video.
    const videos = Array.from(page.querySelectorAll<HTMLVideoElement>("video[data-ws-video]"));
    const players = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const video = entry.target as HTMLVideoElement;
        if (entry.isIntersecting) video.play().catch(() => undefined);
        else video.pause();
      });
    }, { threshold: 0.2 });
    videos.forEach((video) => players.observe(video));
    const stamps = videos.map((video) => {
      const label = page.querySelector<HTMLElement>(`[data-ws-timecode="${video.dataset.wsVideo}"]`);
      const tick = () => { if (label) label.textContent = timecode(video.currentTime); };
      video.addEventListener("timeupdate", tick);
      return () => video.removeEventListener("timeupdate", tick);
    });

    // Dòng chữ chạy liên tục: nhân đôi nội dung một lần rồi trượt CSS từ 0 → -50% (liền mạch).
    const clones: Element[] = [];
    marquees.forEach((row) => {
      Array.from(row.children).forEach((child) => {
        const copy = child.cloneNode(true) as Element;
        copy.setAttribute("aria-hidden", "true");
        row.appendChild(copy);
        clones.push(copy);
      });
      row.style.setProperty("--marquee-dur", `${Math.max(row.scrollWidth / 2 / 70, 18).toFixed(1)}s`);
      row.classList.add("is-running");
    });

    measure();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", measure);
    motion.addEventListener("change", measure);
    return () => {
      cancelAnimationFrame(raf);
      clearLoop();
      clones.forEach((node) => node.remove());
      marquees.forEach((row) => row.classList.remove("is-running"));
      players.disconnect();
      stamps.forEach((off) => off());
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", measure);
      motion.removeEventListener("change", measure);
    };
  }, []);

  return (
    <div ref={root} className={className ? `ws ${className}` : "ws"}>
      {children}
    </div>
  );
}
