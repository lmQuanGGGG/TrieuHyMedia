"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import type { Locale, SiteContent } from "@/src/content/site";
import { mainLinks } from "./links";

type Props = { locale: Locale; nav: SiteContent["nav"] };

const languages = [
  { code: "en", short: "EN", full: "English" },
  { code: "vi", short: "VI", full: "Tiếng Việt" },
  { code: "zh", short: "中文", full: "简体中文" },
  { code: "ko", short: "한국어", full: "한국어" },
] as const;

/**
 * Thanh trên trong suốt, tự đổi màu theo mảng nằm dưới nó (`data-tone` của từng khu), lướt lên khi cuộn xuống và quay lại khi cuộn ngược.
 * Các thuộc tính data-* ghi thẳng vào phần tử để cuộn trang không làm React vẽ lại.
 */
export function Header({ locale, nav }: Props) {
  const [open, setOpen] = useState(false);
  const pathname = usePathname();
  const bar = useRef<HTMLElement>(null), sheet = useRef<HTMLDivElement>(null), button = useRef<HTMLButtonElement>(null);
  const links = mainLinks(locale, nav);
  const localeHref = (target: Locale) => pathname.replace(/^\/(en|vi|zh|ko)/, `/${target}`);
  const current = (href: string) => (!href.includes("#") && pathname === href ? "page" as const : undefined);

  useEffect(() => {
    document.documentElement.lang = locale;
  }, [locale]);

  useEffect(() => {
    const element = bar.current;
    if (!element) return;
    let request = 0, before = window.scrollY, turned = before, away = false;
    const update = () => {
      request = 0;
      const y = window.scrollY, line = element.offsetHeight / 2;
      let tone = "light";
      for (const part of document.querySelectorAll<HTMLElement>("[data-tone]:not(.bar)")) {
        const { top, bottom } = part.getBoundingClientRect();
        if (top <= line && bottom > line) tone = part.dataset.tone ?? "light";
      }
      if ((y > before) !== (before > turned)) turned = before;
      if (y < 80 || turned - y > 24) away = false;
      else if (y - turned > 60) away = true;
      before = y;
      element.dataset.tone = tone;
      element.toggleAttribute("data-away", away);
      element.toggleAttribute("data-solid", y > 80 && !away);
    };
    const wake = () => {
      if (!request) request = requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", wake, { passive: true });
    window.addEventListener("resize", wake);
    // Vài cảnh tự đổi tông khi đang cuộn chậm lại; nhìn lại sau khi cuộn dừng.
    window.addEventListener("scrollend", wake);
    return () => {
      cancelAnimationFrame(request);
      window.removeEventListener("scroll", wake);
      window.removeEventListener("resize", wake);
      window.removeEventListener("scrollend", wake);
    };
  }, [pathname]);

  // Bấm lại đúng liên kết neo đang nằm trên địa chỉ (ví dụ "Giới thiệu" sau khi đã cuộn đi) thì Next bỏ qua; tự đưa về chỗ đó.
  useEffect(() => {
    const again = (event: MouseEvent) => {
      const link = event.target instanceof Element ? event.target.closest<HTMLAnchorElement>("a[href*='#']") : null;
      if (link?.hash && link.hash === location.hash && link.pathname === location.pathname) document.getElementById(link.hash.slice(1))?.scrollIntoView();
    };
    document.addEventListener("click", again);
    return () => document.removeEventListener("click", again);
  }, []);

  useEffect(() => {
    if (!open) return;
    const wide = window.matchMedia("(min-width: 1220px)"), close = () => setOpen(false);
    document.body.classList.add("is-locked");
    const key = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        close();
        button.current?.focus();
      }
      if (event.key !== "Tab") return;
      // Giữ phím Tab trong tấm menu và nút đóng.
      const stops = [button.current, ...(sheet.current?.querySelectorAll<HTMLElement>("a") ?? [])].filter((stop) => stop !== null);
      const last = stops.length - 1, at = stops.indexOf(document.activeElement as HTMLElement);
      if (at === (event.shiftKey ? 0 : last) || at < 0) {
        event.preventDefault();
        stops[event.shiftKey ? last : 0].focus();
      }
    };
    window.addEventListener("keydown", key);
    wide.addEventListener("change", close);
    return () => {
      document.body.classList.remove("is-locked");
      window.removeEventListener("keydown", key);
      wide.removeEventListener("change", close);
    };
  }, [open]);

  return (
    <>
      <header ref={bar} className="bar" lang={locale} style={open ? { color: "var(--paper)" } : undefined}>
        <div className="bar-in">
          <Link href={`/${locale}`} className="bar-logo" aria-label={`TRIEU HY MEDIA — ${nav.home}`} onClick={() => setOpen(false)}>
            <Image src="/logos/trieu-hy-media.webp" alt="TRIỆU HỶ MEDIA" width={560} height={183} priority unoptimized />
          </Link>
          <nav className="bar-nav" aria-label="Primary navigation">
            {links.map(({ label, href }) => <Link key={href} href={href} aria-current={current(href)}>{label}</Link>)}
          </nav>
          <div className="bar-lang" role="group" aria-label="Language selection">
            {languages.map(({ code, short }) => code === locale
              ? <span key={code} aria-current="true">{short}</span>
              : <Link key={code} href={localeHref(code)} hrefLang={code} lang={code}>{short}</Link>)}
          </div>
          <Link href={`/${locale}/contact`} className="btn bar-cta">{nav.contactUs}</Link>
          <button ref={button} type="button" className="bar-menu" aria-expanded={open} aria-controls="mobile-navigation" onClick={() => setOpen((value) => !value)}>
            <span>{open ? nav.close : nav.menu}</span><i aria-hidden="true" />
          </button>
        </div>
      </header>
      <div ref={sheet} id="mobile-navigation" className="sheet" lang={locale} data-open={open || undefined}>
        <nav className="sheet-links" aria-label="Mobile navigation">
          {links.map(({ label, href }) => <Link key={href} href={href} aria-current={current(href)} onClick={() => setOpen(false)}>{label}</Link>)}
        </nav>
        <div className="sheet-lang" role="group" aria-label="Language selection">
          {languages.map(({ code, full }) => code === locale
            ? <span key={code} aria-current="true">{full}</span>
            : <Link key={code} href={localeHref(code)} hrefLang={code} lang={code} onClick={() => setOpen(false)}>{full}</Link>)}
        </div>
        <Link href={`/${locale}/contact`} className="btn btn--paper" onClick={() => setOpen(false)}>{nav.contactUs}</Link>
      </div>
    </>
  );
}
