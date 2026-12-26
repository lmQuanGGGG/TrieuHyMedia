import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { PaperStage } from "@/src/components/services/PaperStage";
import { company } from "@/src/config/company";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";
import "./services.css";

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

/** Chữ riêng của bố cục: nhóm dịch vụ, từ in trên từng hình giấy (theo thứ tự company.services), lời kết. */
const copy = {
  vi: {
    daily: "Sáu việc chúng tôi làm mỗi ngày",
    self: "Hai mảng tự vận hành",
    words: ["Chiến lược", "Thương hiệu", "Nội dung", "Quảng cáo số", "Thiết kế", "Chiến dịch", "Phim ngắn", "Không gian làm việc"],
    closingTitle: "Có một dự án đang chờ bắt đầu?",
    closingCta: "Trò chuyện với chúng tôi",
  },
  en: {
    daily: "Six things we do every day",
    self: "Two areas we run ourselves",
    words: ["Strategy", "Brand", "Content", "Digital ads", "Design", "Campaigns", "Short drama", "Workspace"],
    closingTitle: "Have a project waiting to begin?",
    closingCta: "Talk with us",
  },
  zh: {
    daily: "我们每天在做的六件事",
    self: "两项自主运营业务",
    words: ["策略", "品牌", "内容", "数字广告", "设计", "营销活动", "短剧", "工作空间"],
    closingTitle: "有一个等待启动的项目？",
    closingCta: "与我们聊聊",
  },
  ko: {
    daily: "매일 하는 여섯 가지 일",
    self: "직접 운영하는 두 분야",
    words: ["전략", "브랜드", "콘텐츠", "디지털 광고", "디자인", "캠페인", "숏드라마", "워크스페이스"],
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

/** Hai mảng công ty tự vận hành, có trang riêng. */
const own: Record<string, { label: string; href: string }> = {
  "digital-product-operations": { label: "CocoDrama", href: "/cocodrama" },
  "hy-garden-workspace": { label: "Hỷ Garden", href: "/hy-garden" },
};

export default async function ServicesPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getContent(locale).servicesPage, c = copy[locale];

  return (
    <PaperStage
      title={t.title}
      intro={t.intro}
      services={company.services.map((service) => ({
        id: service.id,
        ...serviceText(service, locale),
        own: own[service.id] && { label: own[service.id].label, href: `/${locale}${own[service.id].href}` },
        contact: `/${locale}/contact?service=${service.id}`,
      }))}
      words={c.words}
      film={locale === "vi" ? "/fx/curtain/xem-vi.webp" : "/fx/curtain/xem.webp"}
      labels={{ scope: t.scope, process: t.process, discuss: t.discuss, daily: c.daily, self: c.self }}
      closing={{ title: c.closingTitle, cta: c.closingCta, href: `/${locale}/contact` }}
    />
  );
}
