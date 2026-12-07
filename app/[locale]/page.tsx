import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import type { CSSProperties } from "react";
import { CompanyDetails } from "@/src/components/CompanyDetails";
import { PageScrollFx } from "@/src/components/scroll/PageScrollFx";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  return pageMetadata(
    locale,
    "",
    locale === "en" ? "TRIEU HY MEDIA | Advertising Company in Da Nang" : locale === "zh" ? "TRIEU HY MEDIA | 岘港广告公司" : locale === "ko" ? "TRIEU HY MEDIA | 다낭 광고 회사" : "TRIEU HY MEDIA | Công ty quảng cáo tại Đà Nẵng",
    locale === "en"
      ? "TRIEU HY MEDIA is an advertising company in Da Nang, Vietnam, providing brand communication, digital product and workspace operations."
      : locale === "zh" ? "TRIEU HY MEDIA 是一家位于越南岘港的广告公司，提供品牌传播、数字产品与工作空间运营服务。" : locale === "ko" ? "TRIEU HY MEDIA는 베트남 다낭에 기반을 둔 광고 회사로 브랜드 커뮤니케이션, 디지털 제품, 워크스페이스 운영 서비스를 제공합니다." : "TRIEU HY MEDIA là công ty quảng cáo tại Đà Nẵng, cung cấp giải pháp truyền thông thương hiệu, sản phẩm số và vận hành không gian làm việc.",
  );
}

/** Năm mảng của công ty, mỗi mảng một ảnh: workshop, team sáng tạo, sếp tại buổi workshop (giữa, phóng kín màn hình), sự kiện văn hoá, app CocoDrama. */
const heroDeck = [
  "/news/ai-workshop-session.jpg",
  "/home/team-briefing.jpg",
  "/news/workshop-2709/ideas.webp",
  "/news/lion-performance.jpg",
  "/cocodrama/app-home-vi.webp",
];

export default async function HomePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getContent(locale);

  return (
    <>
      {/* HERO: tiêu đề cọ + năm ảnh thật xoè ra; cuộn tiếp thì ảnh giữa phóng kín màn hình */}
      <PageScrollFx className="hm">
        <section className="hm-hero" data-ws-hero>
          <div className="hm-stage">
            <div className="site-container hm-head">
              <span className="eyebrow">{t.home.eyebrow}</span>
              <h1 className="ws-title hm-title">
                {locale === "vi" ? <>Giải pháp quảng cáo <em>từ sự rõ ràng</em></> : locale === "zh" ? <>以清晰思路 <em>打造创意广告</em></> : t.home.headline}
              </h1>
              <div className="hm-actions">
                <Link href={`/${locale}/services`} className="ws-button ws-button--solid">{t.home.explore} <span className="ui-arrow" aria-hidden="true" /></Link>
                <Link href={`/${locale}/contact`} className="ws-button">{t.nav.contactUs}</Link>
              </div>
            </div>
            <div className="hm-deck">
              {heroDeck.map((src, i) => (
                <figure key={src} className={`hm-card hm-card--${i}`} style={{ "--k": i - 2 } as CSSProperties}>
                  <Image src={src} alt={i === 2 ? t.home.overviewImage : ""} width={900} height={1200} priority={i === 2} unoptimized />
                  {i === 2 && <figcaption className="hm-card-copy"><p>{t.home.intro}</p></figcaption>}
                </figure>
              ))}
            </div>
          </div>
        </section>
      </PageScrollFx>

      <section className="garden-section rule">
        <div className="site-container garden-intro">
          <div>
            <span className="eyebrow">{t.home.hyGarden.eyebrow}</span>
            <h2 className="section-title">{t.home.hyGarden.title}</h2>
          </div>
          <div>
            <p className="body-large">{t.home.hyGarden.description}</p>
            <p className="garden-note">{t.home.hyGarden.note}</p>
            <Link className="button-primary garden-cta" href={`/${locale}/hy-garden`}>{t.home.hyGarden.cta}</Link>
          </div>
        </div>
        <div className="site-container garden-gallery">
          <figure className="garden-photo garden-photo--main" data-tilt data-reveal>
            <Image src="/hy-garden/trieu-hy-office.jpg" alt={t.home.hyGarden.labels[0]} width={1448} height={1086} unoptimized />
            <figcaption>{t.home.hyGarden.labels[0]}</figcaption>
          </figure>
          <figure className="garden-photo" data-tilt data-reveal>
            <Image src="/hy-garden/coffee-workspace.jpg" alt={t.home.hyGarden.labels[1]} width={1448} height={1086} unoptimized />
            <figcaption>{t.home.hyGarden.labels[1]}</figcaption>
          </figure>
          <figure className="garden-photo" data-tilt data-reveal>
            <Image src="/hy-garden/front-yard.jpg" alt={t.home.hyGarden.labels[2]} width={1448} height={1086} unoptimized />
            <figcaption>{t.home.hyGarden.labels[2]}</figcaption>
          </figure>
          <figure className="garden-photo" data-tilt data-reveal>
            <Image src="/hy-garden/upstairs-workspace.jpg" alt={t.home.hyGarden.labels[3]} width={1448} height={1086} unoptimized />
            <figcaption>{t.home.hyGarden.labels[3]}</figcaption>
          </figure>
        </div>
      </section>

      <section className="cocodrama-preview">
        <div className="cocodrama-preview-glow" aria-hidden="true" />
        <div className="site-container cocodrama-preview-grid">
          <div className="cocodrama-preview-copy">
            <span className="eyebrow">{t.home.cocodrama.eyebrow}</span>
            <div className="cocodrama-brand-line">
              <Image src="/cocodrama/app-icon.png" alt="" width={630} height={630} unoptimized />
              <span>COCODRAMA</span>
            </div>
            <h2>{t.home.cocodrama.title}</h2>
            <p>{t.home.cocodrama.description}</p>
            <Link className="button-primary cocodrama-button" href={`/${locale}/cocodrama`}>{t.home.cocodrama.cta}</Link>
          </div>
          <div className="cocodrama-phone-stage" aria-hidden="true">
            <div className="cocodrama-phone cocodrama-phone--back"><Image src="/cocodrama/app-popular.png" alt="" width={1206} height={2622} unoptimized /></div>
            <div className="cocodrama-phone cocodrama-phone--front"><Image src="/cocodrama/app-home.png" alt="" width={1206} height={2622} unoptimized /></div>
          </div>
        </div>
      </section>

      {/* Workshop AI Highlight Banner */}
      <section className="section-space rule workshop-preview-section">
        <div className="site-container split-section">
          <div>
            <span className="eyebrow">{t.workshopPage.collaboration}</span>
            <h2 className="section-title">{t.workshopPage.title}</h2>
            {"courseSubtitle" in t.workshopPage && (
              <p className="workshop-preview-subtitle">{t.workshopPage.courseSubtitle}</p>
            )}
          </div>
          <div>
            <p className="body-large">{t.workshopPage.headline}</p>
            <p className="workshop-preview-desc">{t.workshopPage.description}</p>
            {"tuition" in t.workshopPage && (
              <p className="workshop-preview-price">
                <strong>{t.workshopPage.tuition.discountPrice}</strong>
                <del>{t.workshopPage.tuition.originalPrice}</del>
                <span>{t.workshopPage.tuition.scholarshipSupport}</span>
              </p>
            )}
            <ul className="workshop-fact-list">
              {t.workshopPage.stats.map((stat) => (
                <li key={stat.label}><strong>{stat.value}</strong><span>{stat.label}</span></li>
              ))}
            </ul>
            <div className="workshop-preview-actions">
              <Link href={`/${locale}/workshop`} className="button-primary">
                {t.workshopPage.ctaRegister}
              </Link>
              <Link href={`/${locale}/workshop#tuition`} className="button-secondary">
                {t.workshopPage.tuition.title}
              </Link>
            </div>
          </div>
        </div>
      </section>

      <section className="section-space rule home-about-section" id="about">
        <div className="site-container split-section">
          <div><h2 className="section-title">{t.home.overviewTitle}</h2></div>
          <div>
            <p className="body-large">{t.home.overview}</p>
            <p className="home-about-detail">{t.home.overviewDetail}</p>
          </div>
        </div>
      </section>

      <section className="section-space approach-section">
        <div className="approach-background" aria-hidden="true">
          <Image src="/process-editorial.jpg" alt="" fill sizes="100vw" unoptimized />
        </div>
        <div className="site-container approach-content">
          <h2 className="section-title">{t.home.approachTitle}</h2>
          <ol className="approach-list">
            {t.home.approach.map(([title, text]) => (
              <li key={title}><h3>{title}</h3><p>{text}</p></li>
            ))}
          </ol>
        </div>
      </section>

      <section className="principles rule">
        <div className="site-container principles-grid">
          <h2>{t.home.principlesTitle}</h2>
          <ul>{t.home.principles.map((principle) => <li key={principle}>{principle}</li>)}</ul>
        </div>
      </section>

      <section className="section-space">
        <div className="site-container">
          <div className="section-heading-row"><div><h2 className="section-title">{t.home.companyTitle}</h2></div></div>
          <CompanyDetails locale={locale} />
        </div>
      </section>

      <section className="closing-cta">
        <div className="site-container">
          <h2>{t.home.ctaTitle}</h2>
          <p>{t.home.ctaText}</p>
          <Link href={`/${locale}/contact`} className="button-primary">{t.home.cta}</Link>
        </div>
      </section>
    </>
  );
}
