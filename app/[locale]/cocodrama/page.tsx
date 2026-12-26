import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Arrow } from "@/src/components/Arrow";
import { FacadeStage } from "@/src/components/cocodrama/FacadeStage";
import { PhonesStage } from "@/src/components/cocodrama/PhonesStage";
import { Prompter } from "@/src/components/cocodrama/Prompter";
import { SubtitleStage } from "@/src/components/cocodrama/SubtitleStage";
import { getCocodramaContent } from "@/src/content/cocodrama";
import { isLocale, type Locale } from "@/src/content/site";
import { keep } from "@/src/lib/keep";
import { pageMetadata } from "@/src/lib/metadata";
import "./cocodrama.css";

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

/** Phần khung phim chiếu lên ô cửa đầu tiên: trái, trên, phải, dưới. */
const CROP = [0.14, 0.055, 0.905, 0.625] as const;

/** Chú thích năm màn hình, theo đúng thứ tự máy đứng trong cảnh. */
const captions = {
  en: ["Home and recommendations", "Popular short dramas", "Vertical player", "Explore", "User profile"],
  vi: ["Trang chủ và đề xuất phim", "Phim ngắn phổ biến", "Trình xem dọc", "Khám phá", "Hồ sơ người dùng"],
  zh: ["首页与内容推荐", "热门短剧", "竖屏观看", "探索", "用户个人资料"],
  ko: ["홈 및 추천", "인기 숏드라마", "세로형 시청", "탐색", "사용자 프로필"],
} as const satisfies Record<Locale, readonly string[]>;

export default async function CocodramaPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getCocodramaContent(locale);
  const ways = [
    { platform: "Android", name: t.googlePlay, action: t.downloadApp, href: "https://play.google.com/store/apps/details?id=com.cocodrama.shorts.www&pli=1", qr: "/cocodrama/google-play-qr.png", alt: t.googleQrAlt, size: 320 },
    { platform: "iOS", name: t.appleStore, action: t.downloadApp, href: "https://apps.apple.com/vn/app/coco-drama/id6794604033?l=vi", qr: "/cocodrama/app-store-qr.png", alt: t.appleQrAlt, size: 370 },
    { platform: "Web", name: t.webApp, action: t.openWeb, href: "https://cocodrama.trieuhymedia.net/#/https://play.google.com/store/apps/details?id=com.cocodrama.shorts.www&pcampaignid=web_share", qr: "/cocodrama/web-qr.png", alt: t.webQrAlt, size: 320 },
  ];

  return (
    <>
      <FacadeStage
        film="/fx/coco/phim.webp"
        crop={CROP}
        waysTitle={t.accessTitle}
        ways={t.accessItems}
        head={(
          <>
            <p className="night-app">
              <Image src="/cocodrama/app-icon.png" alt="" width={56} height={56} priority />
              <span><strong>CocoDrama</strong><small>{t.eyebrow}</small></span>
            </p>
            <h1 className="title">{keep(t.title)}</h1>
            <p className="lead">{t.intro}</p>
            <ul className="night-facts">{t.heroFacts.map((fact) => <li key={fact}>{fact}</li>)}</ul>
            <a className="btn" href="#download">{t.downloadApp}<Arrow /></a>
          </>
        )}
      />

      <section className="get" id="download" aria-labelledby="download-title">
        <div className="wrap">
          <div className="get-head">
            <h2 className="title" id="download-title">{t.downloadTitle}</h2>
            <p className="lead quiet">{t.downloadIntro}</p>
          </div>
          <ul className="get-list">
            {ways.map((way) => (
              <li key={way.platform}>
                <Image className="get-qr" src={way.qr} alt={way.alt} width={way.size} height={way.size} />
                <div>
                  <p className="quiet">{way.platform}</p>
                  <h3 className="subtitle">{way.name}</h3>
                  <a className="btn" href={way.href} target="_blank" rel="noreferrer">{way.action}<Arrow /></a>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <PhonesStage title={t.productTitle} intro={t.productIntro} captions={captions[locale]} alts={[t.imageLabels[1], t.imageLabels[2], t.imageLabels[3], t.imageLabels[3], t.imageLabels[4]]} />

      <Prompter title={t.overviewTitle} text={t.overview} />

      <SubtitleStage title={t.localizationTitle} intro={t.localizationIntro} languages={t.languages} markets={t.markets} />

      <section className="pay">
        <div className="wrap pay-grid">
          <div>
            <h2 className="subtitle">{t.paymentsTitle}</h2>
            <p>{t.payments}</p>
            <p className="small quiet">{t.paymentNote}</p>
          </div>
          <div className="pay-talk">
            <h2 className="title">{keep(t.ctaTitle, "hợp tác", "nội dung số")}</h2>
            <Link className="btn" href={`/${locale}/contact`}>{t.cta}<Arrow /></Link>
          </div>
        </div>
      </section>
    </>
  );
}
