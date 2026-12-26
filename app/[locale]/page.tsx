import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Arrow } from "@/src/components/Arrow";
import { CompanyDetails } from "@/src/components/CompanyDetails";
import { FocusStage } from "@/src/components/home/FocusStage";
import { GlassStage } from "@/src/components/home/GlassStage";
import { LensStage } from "@/src/components/home/LensStage";
import { RoomStage } from "@/src/components/home/RoomStage";
import { SignStage } from "@/src/components/home/SignStage";
import { SlateStage } from "@/src/components/home/SlateStage";
import { StoryboardStage } from "@/src/components/home/StoryboardStage";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { keep } from "@/src/lib/keep";
import { pageMetadata } from "@/src/lib/metadata";
import "./home.css";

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

/** Bốn góc Hỷ Garden nhìn qua kính, kèm vị trí tên góc trong nội dung và điểm phải giữ khi cắt ảnh. */
const gardenViews = [
  { name: 2, photo: "/fx/glass/front-yard.webp", hold: [0.5, 0.5] },
  { name: 1, photo: "/fx/glass/coffee-workspace.webp", hold: [0.5, 0.5] },
  { name: 3, photo: "/fx/glass/upstairs-workspace.webp", hold: [0.5, 0.5] },
  { name: 0, photo: "/fx/glass/trieu-hy-office.webp", hold: [0.5, 0.5] },
] as const;

/** Phim và màn hình thật của CocoDrama: bản tiếng Việt cho trang tiếng Việt, bản quốc tế cho các tiếng còn lại. */
const cocoReel = {
  vi: { film: "/fx/coco/phim-vi.webp", screens: ["/fx/coco/xem-vi.webp", "/fx/coco/chu-vi.webp", "/fx/coco/xem.webp"] },
  world: { film: "/fx/coco/phim.webp", screens: ["/fx/coco/xem.webp", "/fx/coco/chu.webp", "/fx/coco/pho-bien.webp"] },
} as const;

export default async function HomePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getContent(locale);

  return (
    <>
      <LensStage
        head={<>
          <p className="lens-kicker">{t.home.eyebrow}</p>
          <h1 className="display">
            {locale === "vi" ? <>Giải pháp quảng{"\u00a0"}cáo <em>từ sự rõ{"\u00a0"}ràng</em></> : locale === "zh" ? <>以清晰思路 <em>打造创意广告</em></> : t.home.headline}
          </h1>
          <div className="lens-buttons">
            <Link href={`/${locale}/services`} className="btn">{t.home.explore}<Arrow /></Link>
            <Link href={`/${locale}/contact`} className="btn btn--line">{t.nav.contactUs}</Link>
          </div>
        </>}
        intro={<p>{t.home.intro}</p>}
        about={<>
          <h2 className="title">{keep(t.home.overviewTitle, "Trieu Hy Media", "Triệu Hỷ Media")}</h2>
          <p>{t.home.overview}</p>
          <p className="quiet">{t.home.overviewDetail}</p>
        </>}
        photoAlt={t.home.overviewImage}
      />
      <StoryboardStage title={t.home.approachTitle} steps={t.home.approach} />
      <GlassStage
        eyebrow={t.home.hyGarden.eyebrow}
        title={t.home.hyGarden.title}
        description={t.home.hyGarden.description}
        note={t.home.hyGarden.note}
        cta={t.home.hyGarden.cta}
        href={`/${locale}/hy-garden`}
        views={gardenViews.map(({ name, photo, hold }) => ({ label: t.home.hyGarden.labels[name], photo, hold }))}
      />
      <RoomStage {...t.home.cocodrama} {...(locale === "vi" ? cocoReel.vi : cocoReel.world)} href={`/${locale}/cocodrama`} />
      <SlateStage
        collaboration={t.workshopPage.collaboration}
        title={t.workshopPage.title}
        subtitle={t.workshopPage.courseSubtitle}
        headline={t.workshopPage.headline}
        description={t.workshopPage.description}
        stats={t.workshopPage.stats}
        price={t.workshopPage.tuition.discountPrice}
        oldPrice={t.workshopPage.tuition.originalPrice}
        support={t.workshopPage.tuition.scholarshipSupport}
        register={{ label: t.workshopPage.ctaRegister, href: `/${locale}/workshop` }}
        tuition={{ label: t.workshopPage.tuition.title, href: `/${locale}/workshop#tuition` }}
      />
      <FocusStage title={t.home.principlesTitle} words={t.home.principles} />
      <section className="firm" data-tone="light">
        <div className="wrap">
          <h2 className="title">{t.home.companyTitle}</h2>
          <CompanyDetails locale={locale} />
        </div>
      </section>
      <SignStage title={t.home.ctaTitle} text={t.home.ctaText} cta={t.home.cta} href={`/${locale}/contact`} />
    </>
  );
}
