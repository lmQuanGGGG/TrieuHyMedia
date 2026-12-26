import Image from "next/image";
import Link from "next/link";
import { company } from "@/src/config/company";
import { getContent, type Locale } from "@/src/content/site";
import { legalLinks, mainLinks } from "./links";

export function Footer({ locale }: { locale: Locale }) {
  const t = getContent(locale);
  const links = [...mainLinks(locale, t.nav).slice(1), { label: t.nav.contact, href: `/${locale}/contact` }];
  return (
    <footer className="foot dark" lang={locale} data-tone="dark">
      <div className="wrap">
        <div className="foot-grid">
          <div className="foot-name">
            <Image className="foot-logo" src="/logos/trieu-hy-media.webp" alt="TRIỆU HỶ MEDIA" width={560} height={183} unoptimized />
            <p>{company.legalNameEn}</p>
            {company.showVietnameseLegalName && <p lang="vi">{company.legalNameVi}</p>}
            <p>{t.labels.businessId}: {company.businessId}</p>
          </div>
          <nav className="foot-links foot-links--two" aria-label={t.footer.company}>
            <h2>{t.footer.company}</h2>
            {links.map(({ label, href }) => <Link key={href} href={href}>{label}</Link>)}
          </nav>
          <nav className="foot-links" aria-label={t.footer.legal}>
            <h2>{t.footer.legal}</h2>
            {legalLinks(locale).map(({ label, href }) => <Link key={href} href={href}>{label}</Link>)}
          </nav>
          <address>
            <h2>{t.nav.contact}</h2>
            <p>{locale === "vi" ? company.addressVi : company.addressEn}</p>
            {company.showPhone && <a href={company.phoneHref}>{locale === "vi" ? company.phoneDisplay : company.phoneInternational}</a>}
            <a href={`mailto:${company.email}`}>{company.email}</a>
          </address>
        </div>
        <div className="foot-end">
          <span>© {new Date().getFullYear()} {company.legalNameEn}. {t.footer.rights}</span>
          <span>{company.website.replace("https://", "")}</span>
        </div>
      </div>
    </footer>
  );
}
