"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";

/** Tiêu đề chữ cọ được viết dần. Bỏ qua các tiêu đề đã có hiệu ứng riêng (gõ chữ, tách chữ sẵn). */
const BRUSH_WRITE_SELECTOR = [
  "main h1:not(.legal-layout *, .recap27 *, .td20 *)",
  "main h2:not(.legal-layout *, .recap19-story-heading, .td20 *)",
  ".lion-record h3",
  ".ws-person-name",
  ".ws-frame--phase h3",
  ".sv-card-title",
].join(", ");

/**
 * Bọc từng chữ của các text node tĩnh trong <span class={className}>.
 * Chỉ chạy với phần tử không có thẻ con động; trả về null nếu không tách được.
 */
function splitWords(root: HTMLElement, className = "bw-word"): HTMLElement[] | null {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const textNodes: Text[] = [];
  while (walker.nextNode()) {
    const node = walker.currentNode as Text;
    if (node.data.trim()) textNodes.push(node);
  }
  if (!textNodes.length || root.querySelector(".bw-word, .sw-word, [class*='word'], [class*='char'], [class*='cursor']")) return null;

  let index = 0;
  const words: HTMLElement[] = [];
  textNodes.forEach((node) => {
    const fragment = document.createDocumentFragment();
    node.data.split(/(\s+)/).forEach((part) => {
      if (!part) return;
      if (/^\s+$/.test(part)) {
        fragment.append(part);
        return;
      }
      const span = document.createElement("span");
      span.className = className;
      span.style.setProperty("--bw-i", String(index++));
      span.textContent = part;
      words.push(span);
      fragment.append(span);
    });
    node.replaceWith(fragment);
  });
  return words;
}

/** Đoạn mở đầu được "gõ" ra theo cuộn: chữ mờ sáng dần lên theo tiến trình cuộn. */
const SCROLL_WORDS_SELECTOR = [
  ".recap27-lead",
  ".recap19-hero-bottom p",
  ".ws-hero-sub",
  ".ws-head p",
  ".ws-strip-side p:not(.ws-strip-counter)",
  ".sv-hero-intro",
  ".sv-panel-desc",
  ".cr-intro",
  ".cr-goal-text",
  ".cr-apply",
  ".cc-intro",
  ".cc-statement",
  ".hg-intro",
  ".page-intro",
  ".careers-intro",
  ".coco-hero-copy > p",
  ".hy-hero-copy > p",
  ".hero-copy > p",
  "main .body-large",
].join(", ");

export function MotionEffects() {
  const pathname = usePathname();

  useEffect(() => {
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const selector = [
      "[data-reveal]",
      ".hero-copy",
      ".split-section > *",
      ".garden-intro > *",
      ".garden-gallery",
      ".section-heading-row > *",
      ".service-row",
      ".approach-list > li",
      ".approach-content > h2",
      ".principles-grid > *",
      ".company-row",
      ".cocodrama-preview-copy",
      ".cocodrama-phone-stage",
      ".page-hero-grid > div",
      ".editorial-section",
      ".about-gallery-grid",
      ".services-visual-grid",
      ".service-detail",
      ".contact-layout > div",
      ".legal-layout > *",
      ".coco-hero-copy",
      ".coco-device-scene",
      ".coco-access-grid article",
      ".coco-localization-grid > *",
      ".coco-language-list > div",
      ".coco-product-gallery figure",
      ".closing-cta > .site-container",
      ".footer-grid > *",
    ].join(", ");
    const revealElements = Array.from(new Set(document.querySelectorAll<HTMLElement>(selector)));

    if (reducedMotion) {
      revealElements.forEach((element) => element.classList.add("reveal-visible"));
      return;
    }

    revealElements.forEach((element) => {
      element.classList.add("reveal-item");
      const siblings = Array.from(element.parentElement?.children ?? []);
      const index = siblings.indexOf(element);
      element.style.setProperty("--reveal-delay", `${Math.min(Math.max(index, 0) * 65, 260)}ms`);
      if (element.parentElement?.matches(".split-section, .garden-intro, .section-heading-row, .contact-layout, .coco-localization-grid, .page-hero-grid")) {
        element.classList.add(index % 2 === 0 ? "reveal-left" : "reveal-right");
      }
    });
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("reveal-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -9% 0px" },
    );
    revealElements.forEach((element) => observer.observe(element));

    // Tiêu đề chữ cọ hiện dần từng chữ như đang viết.
    const writeObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("bw-on");
            writeObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.2, rootMargin: "0px 0px -8% 0px" },
    );
    document.querySelectorAll<HTMLElement>(BRUSH_WRITE_SELECTOR).forEach((heading) => {
      if (heading.dataset.bwReady || heading.closest("form, [data-no-write]")) return;
      if (!splitWords(heading)) return;
      heading.dataset.bwReady = "1";
      writeObserver.observe(heading);
    });

    // Gõ chữ theo cuộn: mỗi đoạn có khoảng cuộn riêng [start, end] tính theo vị trí trên trang.
    type Typed = { words: HTMLElement[]; start: number; end: number; lit: number };
    const typed: Typed[] = [];
    document.querySelectorAll<HTMLElement>(SCROLL_WORDS_SELECTOR).forEach((block) => {
      if (block.dataset.swReady || block.closest("form, [data-no-write]")) return;
      const words = splitWords(block, "sw-word");
      if (!words?.length) return;
      block.dataset.swReady = "1";
      typed.push({ words, start: 0, end: 1, lit: -1 });
    });
    const typedBlocks = typed.map((item) => item.words[0].parentElement?.closest<HTMLElement>("[data-sw-ready]") ?? item.words[0]);
    const measureTyped = () => {
      const vh = window.innerHeight;
      typed.forEach((item, i) => {
        const top = typedBlocks[i].getBoundingClientRect().top + window.scrollY;
        item.start = Math.max(top - vh * 0.95, 0);
        item.end = Math.max(top - vh * 0.6, item.start + vh * 0.25);
      });
    };
    let typeFrame = 0;
    const renderTyped = () => {
      typeFrame = 0;
      const y = window.scrollY;
      typed.forEach((item) => {
        const p = Math.min(Math.max((y - item.start) / (item.end - item.start), 0), 1);
        const lit = Math.round(p * item.words.length);
        if (lit === item.lit) return;
        item.words.forEach((word, index) => word.classList.toggle("is-lit", index < lit));
        item.lit = lit;
      });
    };
    const scheduleTyped = () => { if (!typeFrame) typeFrame = requestAnimationFrame(renderTyped); };
    const remeasureTyped = () => { measureTyped(); scheduleTyped(); };
    if (typed.length) {
      measureTyped();
      renderTyped();
      window.addEventListener("scroll", scheduleTyped, { passive: true });
      window.addEventListener("resize", remeasureTyped);
      window.addEventListener("load", remeasureTyped);
    }

    // Trang chủ: các nguyên tắc sáng lên lần lượt theo cuộn.
    const principleLists = Array.from(document.querySelectorAll<HTMLElement>(".principles"));
    const principleObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.querySelectorAll("li").forEach((li, index) => {
          window.setTimeout(() => li.classList.add("is-lit"), 180 + index * 220);
        });
        principleObserver.unobserve(entry.target);
      });
    }, { threshold: 0.35 });
    principleLists.forEach((list) => {
      list.classList.add("is-scripted");
      principleObserver.observe(list);
    });

    const tiltElements = Array.from(document.querySelectorAll<HTMLElement>("[data-tilt]"));
    const cleanups = tiltElements.map((element) => {
      const move = (event: PointerEvent) => {
        const rect = element.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width;
        const y = (event.clientY - rect.top) / rect.height;
        element.style.setProperty("--tilt-x", `${(0.5 - y) * 5}deg`);
        element.style.setProperty("--tilt-y", `${(x - 0.5) * 6}deg`);
        element.style.setProperty("--pointer-x", `${x * 100}%`);
        element.style.setProperty("--pointer-y", `${y * 100}%`);
      };
      const leave = () => {
        element.style.setProperty("--tilt-x", "0deg");
        element.style.setProperty("--tilt-y", "0deg");
        element.style.setProperty("--pointer-x", "50%");
        element.style.setProperty("--pointer-y", "50%");
      };
      element.addEventListener("pointermove", move);
      element.addEventListener("pointerleave", leave);
      return () => {
        element.removeEventListener("pointermove", move);
        element.removeEventListener("pointerleave", leave);
      };
    });

    return () => {
      observer.disconnect();
      writeObserver.disconnect();
      principleObserver.disconnect();
      cancelAnimationFrame(typeFrame);
      window.removeEventListener("scroll", scheduleTyped);
      window.removeEventListener("resize", remeasureTyped);
      window.removeEventListener("load", remeasureTyped);
      cleanups.forEach((cleanup) => cleanup());
    };
  }, [pathname]);

  return null;
}
