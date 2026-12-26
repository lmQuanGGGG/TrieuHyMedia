import type { Locale, SiteContent } from "@/src/content/site";

const news: Record<Locale, string> = { en: "News", vi: "Tin tức", zh: "新闻", ko: "소식" };
const careers: Record<Locale, string> = { en: "Careers", vi: "Tuyển dụng", zh: "加入我们", ko: "채용" };
const privacy: Record<Locale, string> = { en: "Privacy Policy", vi: "Chính sách bảo mật", zh: "隐私政策", ko: "개인정보 처리방침" };
const terms: Record<Locale, string> = { en: "Terms of Use", vi: "Điều khoản sử dụng", zh: "使用条款", ko: "이용약관" };

/** Các trang của website theo đúng thứ tự trên thanh trên. */
export const mainLinks = (locale: Locale, nav: SiteContent["nav"]) => [
  { label: nav.home, href: `/${locale}` },
  { label: nav.about, href: `/${locale}#about` },
  { label: nav.services, href: `/${locale}/services` },
  { label: nav.garden, href: `/${locale}/hy-garden` },
  { label: nav.cocodrama, href: `/${locale}/cocodrama` },
  { label: nav.workshop, href: `/${locale}/workshop` },
  { label: news[locale], href: `/${locale}/news` },
  { label: careers[locale], href: `/${locale}/careers` },
];

export const legalLinks = (locale: Locale) => [
  { label: privacy[locale], href: `/${locale}/privacy-policy` },
  { label: terms[locale], href: `/${locale}/terms-of-use` },
];
