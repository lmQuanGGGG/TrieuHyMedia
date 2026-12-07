import type { Metadata } from "next";
import type { CSSProperties } from "react";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { PageScrollFx } from "@/src/components/scroll/PageScrollFx";
import { getCocodramaContent } from "@/src/content/cocodrama";
import { isLocale, type Locale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  return pageMetadata(
    locale,
    "/cocodrama",
    locale === "en" ? "CocoDrama | Short-Form Streaming by TRIEU HY MEDIA" : locale === "zh" ? "CocoDrama | TRIEU HY MEDIA 短剧应用" : locale === "ko" ? "CocoDrama | TRIEU HY MEDIA의 숏폼 스트리밍" : "CocoDrama | Ứng dụng phim ngắn của TRIEU HY MEDIA",
    locale === "en"
      ? "CocoDrama is a localized short-form streaming application for Vietnam, Thailand, Indonesia, Malaysia and Singapore."
      : locale === "zh" ? "CocoDrama 是一款面向越南、泰国、印度尼西亚、马来西亚和新加坡进行本地化的短剧应用。" : locale === "ko" ? "CocoDrama는 베트남, 태국, 인도네시아, 말레이시아, 싱가포르를 위해 현지화한 숏폼 드라마 애플리케이션입니다." : "CocoDrama là ứng dụng phim ngắn được bản địa hóa cho Việt Nam, Thái Lan, Indonesia, Malaysia và Singapore.",
  );
}

export default async function CocodramaPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getCocodramaContent(locale);

  const label = {
    languages: locale === "en" ? "Languages" : locale === "zh" ? "语言" : locale === "ko" ? "언어" : "Ngôn ngữ",
    markets: locale === "en" ? "Markets" : locale === "zh" ? "市场" : locale === "ko" ? "시장" : "Thị trường",
    scroll: locale === "en" ? "Scroll through the app" : locale === "zh" ? "滚动浏览应用" : locale === "ko" ? "스크롤해서 앱 둘러보기" : "Cuộn để xem từng màn hình",
  };
  const screens = [
    { src: "/cocodrama/app-home-vi.webp", alt: t.imageLabels[1], width: 920, height: 1870 },
    { src: "/cocodrama/app-player-vi.webp", alt: t.imageLabels[3], width: 920, height: 1870 },
    { src: "/cocodrama/app-popular.png", alt: t.imageLabels[2], width: 1206, height: 2622 },
    { src: "/cocodrama/app-explore.png", alt: t.imageLabels[3], width: 1206, height: 2622 },
    { src: "/cocodrama/app-profile-vi.webp", alt: t.imageLabels[4], width: 920, height: 1870 },
  ];

  return (
    <PageScrollFx className={`cc locale--${locale}`}>
      {/* 1. HERO: ba màn hình điện thoại xếp sát nhau, cuộn thì xoè ra và màn giữa tiến lên */}
      <section className="cc-hero" data-ws-hero>
        <div className="cc-hero-stage">
          <div className="site-container cc-hero-grid">
            <div className="cc-hero-copy">
              <div className="cc-lockup">
                <Image src="/cocodrama/app-icon.png" alt="CocoDrama" width={630} height={630} priority unoptimized />
                <span className="cc-lockup-text">
                  <strong>CocoDrama</strong>
                  <small>{t.eyebrow}</small>
                </span>
              </div>
              <h1 className="ws-title">{t.title}</h1>
              <p className="cc-intro">{t.intro}</p>
              <ul className="cc-facts">{t.heroFacts.map((fact) => <li key={fact}>{fact}</li>)}</ul>
            </div>
            <div className="cc-phones" role="img" aria-label={t.imageLabels[1]}>
              <div className="cc-phone cc-phone--left"><Image src="/cocodrama/app-popular.png" alt="" width={1206} height={2622} priority unoptimized /></div>
              <div className="cc-phone cc-phone--right"><Image src="/cocodrama/app-explore.png" alt="" width={1206} height={2622} priority unoptimized /></div>
              <div className="cc-phone cc-phone--center"><Image src="/cocodrama/app-home.png" alt="" width={1206} height={2622} priority unoptimized /></div>
            </div>
          </div>
        </div>
      </section>

      <section className="coco-download cc-download" aria-labelledby="coco-download-title">
        <div className="site-container coco-download-grid">
          <div className="coco-download-heading">
            <span className="eyebrow">CocoDrama</span>
            <h2 id="coco-download-title">{t.downloadTitle}</h2>
            <p>{t.downloadIntro}</p>
          </div>
          <div className="coco-download-options">
            <article className="coco-download-card">
              <div className="coco-download-copy">
                <span className="coco-download-platform">Android</span>
                <h3>{t.googlePlay}</h3>
                <a href="https://play.google.com/store/apps/details?id=com.cocodrama.shorts.www&pli=1" className="button-primary" target="_blank" rel="noreferrer">{t.downloadApp}</a>
              </div>
              <Image src="/cocodrama/google-play-qr.png" alt={t.googleQrAlt} width={320} height={320} />
            </article>
            <article className="coco-download-card">
              <div className="coco-download-copy">
                <span className="coco-download-platform">Web</span>
                <h3>{t.webApp}</h3>
                <a href="https://cocodrama.trieuhymedia.net/#/https://play.google.com/store/apps/details?id=com.cocodrama.shorts.www&pcampaignid=web_share" className="button-primary" target="_blank" rel="noreferrer">{t.openWeb}</a>
              </div>
              <Image src="/cocodrama/web-qr.png" alt={t.webQrAlt} width={320} height={320} />
            </article>
            <article className="coco-download-card">
              <div className="coco-download-copy">
                <span className="coco-download-platform">iOS</span>
                <h3>{t.appleStore}</h3>
                <a href="https://apps.apple.com/vn/app/coco-drama/id6794604033?l=vi" className="button-primary" target="_blank" rel="noreferrer">{t.downloadApp}</a>
              </div>
              <Image src="/cocodrama/app-store-qr.png" alt={t.appleQrAlt} width={370} height={370} />
            </article>
          </div>
        </div>
      </section>

      {/* 2. TUYÊN BỐ: chữ được gõ ra theo cuộn */}
      <section className="ws-section cc-statement-wrap">
        <div className="site-container">
          <span className="eyebrow">{t.overviewTitle}</span>
          <p className="cc-statement">{t.overview}</p>
        </div>
      </section>

      {/* 3. CÁCH XEM: ba thẻ xếp chồng, cuộn tới thẻ sau trượt lên che thẻ trước */}
      <section className="ws-section cc-access">
        <div className="site-container cc-access-grid">
          <div className="cc-access-head">
            <span className="eyebrow">CocoDrama</span>
            <h2 className="ws-h2">{t.accessTitle}</h2>
          </div>
          <ol className="cc-stack">
            {t.accessItems.map(([title, description], index) => (
              <li key={title} className="cc-stack-card" style={{ "--i": index } as CSSProperties}>
                <span className="ws-frame-no">0{index + 1}</span>
                <h3 className="sv-card-title">{title}</h3>
                <p>{description}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* 4. BẢN ĐỊA HÓA: ngôn ngữ và thị trường chạy ngang ngược chiều */}
      <section className="ws-genres cc-local">
        <div className="site-container ws-head">
          <span className="eyebrow">{label.markets} · {label.languages}</span>
          <h2 className="ws-h2">{t.localizationTitle}</h2>
          <p>{t.localizationIntro}</p>
        </div>
        {[
          { label: label.languages, items: t.languages, dir: 1 },
          { label: label.markets, items: t.markets, dir: -1 },
        ].map((row) => (
          <div key={row.label} className="ws-marquee-row">
            <span className="ws-marquee-label">{row.label}</span>
            <p className="ws-marquee" data-ws-marquee data-dir={row.dir}>
              {[...row.items, ...row.items, ...row.items].map((item, i) => <span key={i}>{item}</span>)}
            </p>
          </div>
        ))}
      </section>

      {/* 5. SẢN PHẨM: các màn hình ứng dụng chạy ngang theo cuộn */}
      <section className="ws-strip cc-strip" data-ws-strip data-ws-center>
        <div className="ws-strip-sticky">
          <div className="site-container ws-strip-head">
            <div>
              <span className="eyebrow">CocoDrama</span>
              <h2 className="ws-h2">{t.productTitle}</h2>
            </div>
            <div className="ws-strip-side">
              <p>{t.productIntro}</p>
              <p className="ws-strip-counter"><b data-ws-counter>01</b> / 0{screens.length} <span>· {label.scroll}</span></p>
            </div>
          </div>
          <div className="ws-film">
            <ol className="ws-track" data-ws-track>
              {screens.map((screen, i) => (
                <li key={screen.src} className="ws-frame cc-shot" data-ws-frame={`0${i + 1}`}>
                  <Image src={screen.src} alt={screen.alt} width={screen.width} height={screen.height} unoptimized />
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>

      {/* 6. GÓI VÀ THANH TOÁN */}
      <section className="ws-section cc-pay">
        <div className="site-container cc-pay-grid">
          <h2 className="ws-h2">{t.paymentsTitle}</h2>
          <div>
            <p className="sv-panel-desc">{t.payments}</p>
            <p className="cc-pay-note">{t.paymentNote}</p>
          </div>
        </div>
      </section>

      {/* 7. LỜI KẾT */}
      <section className="ws-closing">
        <div className="site-container">
          <h2 className="ws-h2" data-reveal>{t.ctaTitle}</h2>
          <Link href={`/${locale}/contact`} className="ws-button ws-button--solid sv-closing-cta">{t.cta}</Link>
        </div>
      </section>
    </PageScrollFx>
  );
}
