import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { PageScrollFx } from "@/src/components/scroll/PageScrollFx";
import { company } from "@/src/config/company";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";

const servicesZh = {
  "advertising-strategy": ["广告策略", "基于每家企业的传播目标、受众与可用资源，规划务实的广告方向。", "传播目标、受众界定、渠道方向与务实优先事项。", "梳理需求、统一目标、制定方向并交付建议。"],
  "brand-communication": ["品牌传播", "帮助企业在各传播渠道中呈现一致、清晰且专业的品牌信息。", "核心信息、传播语调、内容协同与渠道一致性。", "梳理信息、建立传播框架、提供内容指引并完成统一。"],
  "creative-content": ["创意内容", "开发适合企业活动与品牌形象的内容概念和传播素材。", "内容概念、活动文案、展示素材与符合品牌的内容。", "内容需求、概念开发、撰写、优化与交付。"],
  "digital-advertising-support": ["数字广告支持", "协助准备、协调并改善数字平台上的广告活动。", "活动准备、内容协调、素材就绪与活动复盘。", "梳理需求、制定准备计划、协调执行并提出优化建议。"],
  "communication-design": ["传播设计", "为广告、营销活动与企业展示制作视觉传播素材。", "活动视觉、传播版式、数字素材与企业展示材料。", "设计需求、视觉方向、制作、反馈与最终文件。"],
  "campaign-coordination": ["营销活动协调", "支持广告活动从前期规划、执行到活动后复盘。", "规划协调、时间线统一、传播材料与复盘支持。", "规划、协调、执行支持、进度复盘与总结。"],
  "digital-product-operations": ["数字产品运营 — CocoDrama", "运营 CocoDrama，为东南亚观众带来正版内容与本地化观看体验的短剧产品。", "产品体验、内容发行协调、本地化支持、订阅访问与广告解锁剧集。", "内容与产品规划、本地化协调、发行准备、平台运营与持续复盘。"],
  "hy-garden-workspace": ["Hỷ Garden 咖啡工作空间", "将 Hỷ Garden 运营为咖啡店和友好的工作空间，并根据适用情况提供工作或聚会的场地租用安排。", "咖啡服务、适合工作的环境，以及视空位和预约性质而定的场地租用安排。", "告知期望日期、人数和使用目的；团队将确认空位并安排合适的场地。"],
} as const;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  return pageMetadata(
    locale,
    "/services",
    locale === "en" ? "Services & Operating Areas | TRIEU HY MEDIA" : locale === "zh" ? "服务与运营领域 | TRIEU HY MEDIA" : locale === "ko" ? "서비스 및 운영 분야 | TRIEU HY MEDIA" : "Dịch vụ & Mảng hoạt động | TRIEU HY MEDIA",
    locale === "en"
      ? "Explore advertising strategy, brand communication, creative content, CocoDrama digital product operations and Hy Garden workspace operations by TRIEU HY MEDIA."
      : locale === "zh" ? "了解 TRIEU HY MEDIA 的广告策略、品牌传播、创意内容、CocoDrama 数字产品运营与 Hỷ Garden 工作空间运营。" : locale === "ko" ? "TRIEU HY MEDIA의 광고 전략, 브랜드 커뮤니케이션, 창의적 콘텐츠, CocoDrama 및 Hỷ Garden 운영 분야를 살펴보세요." : "Khám phá các mảng hoạt động của TRIEU HY MEDIA: chiến lược quảng cáo, truyền thông thương hiệu, nội dung sáng tạo, CocoDrama và Hỷ Garden.",
  );
}

/** Chữ riêng của bố cục mới (dải dịch vụ chạy ngang, hai mảng vận hành, lời kết). */
const copy = {
  vi: {
    stripLabel: "Mảng truyền thông",
    stripTitle: "Sáu việc chúng tôi làm mỗi ngày",
    stripHint: "Cuộn để xem từng mảng",
    featuredLabel: "Hai mảng tự vận hành",
    featuredTitle: "Không chỉ làm cho khách hàng",
    keywords: ["Chiến lược", "Thương hiệu", "Nội dung", "Quảng cáo số", "Thiết kế", "Chiến dịch", "Phim ngắn", "Không gian làm việc"],
    closingTitle: "Có một dự án đang chờ bắt đầu?",
    closingCta: "Trò chuyện với chúng tôi",
  },
  en: {
    stripLabel: "Communication services",
    stripTitle: "Six things we do every day",
    stripHint: "Scroll to see each service",
    featuredLabel: "Two areas we run ourselves",
    featuredTitle: "Not only for clients",
    keywords: ["Strategy", "Brand", "Content", "Digital ads", "Design", "Campaigns", "Short drama", "Workspace"],
    closingTitle: "Have a project waiting to begin?",
    closingCta: "Talk with us",
  },
  zh: {
    stripLabel: "传播服务",
    stripTitle: "我们每天在做的六件事",
    stripHint: "向下滚动查看每项服务",
    featuredLabel: "两项自主运营业务",
    featuredTitle: "不只是为客户服务",
    keywords: ["策略", "品牌", "内容", "数字广告", "设计", "营销活动", "短剧", "工作空间"],
    closingTitle: "有一个等待启动的项目？",
    closingCta: "与我们聊聊",
  },
  ko: {
    stripLabel: "커뮤니케이션 서비스",
    stripTitle: "매일 하는 여섯 가지 일",
    stripHint: "스크롤해서 각 분야 보기",
    featuredLabel: "직접 운영하는 두 분야",
    featuredTitle: "고객을 위한 일만은 아닙니다",
    keywords: ["전략", "브랜드", "콘텐츠", "디지털 광고", "디자인", "캠페인", "숏드라마", "워크스페이스"],
    closingTitle: "시작을 기다리는 프로젝트가 있나요?",
    closingCta: "상담하기",
  },
} as const;

type Service = (typeof company.services)[number];

/** Tên, mô tả, phạm vi, quy trình của một dịch vụ theo ngôn ngữ (zh có bản dịch riêng, ko dùng tiếng Việt như trước). */
function serviceText(service: Service, locale: Locale) {
  const zh = servicesZh[service.id as keyof typeof servicesZh];
  if (locale === "zh" && zh) return { name: zh[0], description: zh[1], scope: zh[2], process: zh[3] };
  if (locale === "en") return { name: service.nameEn, description: service.descriptionEn, scope: service.scopeEn, process: service.processEn };
  return { name: service.nameVi, description: service.descriptionVi, scope: service.scopeVi, process: service.processVi };
}

/** Ảnh thật của công ty: app CocoDrama, buổi workshop, văn phòng. */
const heroDeck = [
  { src: "/cocodrama/app-home-vi.webp", w: 920, h: 1870 },
  { src: "/news/ai-workshop-session.jpg", w: 941, h: 1672 },
  { src: "/hy-garden/trieu-hy-office.jpg", w: 1448, h: 1086 },
] as const;

const featuredMedia: Record<string, { src: string; href: string; brand: string; screens?: string[] }> = {
  "digital-product-operations": { src: "/cocodrama/app-player-vi.webp", href: "/cocodrama", brand: "CocoDrama", screens: ["/cocodrama/app-home-vi.webp", "/cocodrama/app-player-vi.webp", "/cocodrama/app-profile-vi.webp"] },
  "hy-garden-workspace": { src: "/hy-garden/front-yard.jpg", href: "/hy-garden", brand: "Hỷ Garden" },
};

export default async function ServicesPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getContent(locale);
  const c = copy[locale];
  const featured = company.services.filter((service) => service.id in featuredMedia);
  const services = company.services.filter((service) => !(service.id in featuredMedia));

  return (
    <PageScrollFx className="sv">
      {/* 1. HERO: ba tấm ảnh xếp chồng, cuộn thì xoè ra ba phía */}
      <section className="sv-hero" data-ws-hero>
        <div className="sv-hero-stage">
          <div className="site-container sv-hero-copy">
            <span className="eyebrow">{t.servicesPage.eyebrow}</span>
            <h1 className="ws-title">{t.servicesPage.title}</h1>
            <p className="sv-hero-intro">{t.servicesPage.intro}</p>
          </div>
          <div className="sv-deck" aria-hidden="true">
            {heroDeck.map((img, i) => (
              <figure key={img.src} className={`sv-deck-card sv-deck-card--${i}`}>
                <Image src={img.src} alt="" width={img.w} height={img.h} priority={i === 0} unoptimized />
              </figure>
            ))}
          </div>
        </div>
      </section>

      {/* 2. SÁU DỊCH VỤ: dải ngang chạy theo cuộn dọc */}
      <section className="ws-strip sv-strip" data-ws-strip>
        <div className="ws-strip-sticky">
          <div className="site-container ws-strip-head">
            <div>
              <span className="eyebrow">{c.stripLabel}</span>
              <h2 className="ws-h2">{c.stripTitle}</h2>
            </div>
            <div className="ws-strip-side">
              <p>{t.servicesPage.visualTitle}</p>
              <p className="ws-strip-counter">
                <b data-ws-counter>01</b> / {String(services.length).padStart(2, "0")} <span>· {c.stripHint}</span>
              </p>
            </div>
          </div>
          <div className="ws-film">
            <ol className="ws-track" data-ws-track>
              {services.map((service, i) => {
                const text = serviceText(service, locale);
                const no = String(i + 1).padStart(2, "0");
                return (
                  <li key={service.id} id={service.id} className="ws-frame sv-card" data-ws-frame={no}>
                    <span className="ws-frame-no">{no}</span>
                    <h3 className="sv-card-title">{text.name}</h3>
                    <p className="sv-card-desc">{text.description}</p>
                    <dl className="sv-card-meta">
                      <dt>{t.servicesPage.scope}</dt>
                      <dd>{text.scope}</dd>
                      <dt>{t.servicesPage.process}</dt>
                      <dd>{text.process}</dd>
                    </dl>
                    <Link className="sv-card-link" href={`/${locale}/contact?service=${service.id}`}>
                      {t.servicesPage.discuss} <span className="ui-arrow" aria-hidden="true" />
                    </Link>
                  </li>
                );
              })}
            </ol>
          </div>
        </div>
      </section>

      {/* 3. HAI MẢNG TỰ VẬN HÀNH: ảnh lớn trượt parallax, chữ bên cạnh */}
      <section className="ws-section sv-featured">
        <div className="site-container">
          <div className="ws-head">
            <span className="eyebrow">{c.featuredLabel}</span>
            <h2 className="ws-h2">{c.featuredTitle}</h2>
          </div>
          <div className="sv-panels">
            {featured.map((service) => {
              const text = serviceText(service, locale);
              const media = featuredMedia[service.id];
              return (
                <article key={service.id} id={service.id} className="sv-panel" data-reveal>
                  <figure className={media.screens ? "sv-panel-photo sv-panel-photo--phones" : "sv-panel-photo"}>
                    {media.screens ? (
                      media.screens.map((screen, i) => (
                        <Image key={screen} className={`sv-phone sv-phone--${i}`} src={screen} alt={i === 1 ? text.name : ""} width={920} height={1870} unoptimized />
                      ))
                    ) : (
                      <Image data-ws-parallax src={media.src} alt={text.name} width={1200} height={1500} unoptimized />
                    )}
                  </figure>
                  <div className="sv-panel-copy">
                    <h3 className="ws-person-name">{media.brand}</h3>
                    <p className="sv-panel-desc">{text.description}</p>
                    <p className="sv-panel-scope"><strong>{t.servicesPage.scope}</strong>{text.scope}</p>
                    <div className="ws-actions">
                      <Link className="ws-button ws-button--solid" href={`/${locale}${media.href}`}>{media.brand} <span className="ui-arrow" aria-hidden="true" /></Link>
                      <Link className="ws-button" href={`/${locale}/contact?service=${service.id}`}>{t.servicesPage.discuss}</Link>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      </section>

      {/* 4. TỪ KHOÁ chạy ngang hai chiều */}
      <section className="ws-genres sv-keywords" aria-hidden="true">
        {[1, -1].map((dir) => (
          <div key={dir} className="ws-marquee-row">
            <p className="ws-marquee" data-ws-marquee data-dir={dir}>
              {[...c.keywords, ...c.keywords].map((word, i) => <span key={i}>{word}</span>)}
            </p>
          </div>
        ))}
      </section>

      {/* 5. LỜI KẾT */}
      <section className="ws-closing">
        <div className="site-container">
          <h2 className="ws-h2" data-reveal>{c.closingTitle}</h2>
          <Link className="ws-button ws-button--solid sv-closing-cta" href={`/${locale}/contact`}>{c.closingCta}</Link>
        </div>
      </section>
    </PageScrollFx>
  );
}
