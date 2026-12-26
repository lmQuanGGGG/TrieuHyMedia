import type { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";
import { Arrow } from "@/src/components/Arrow";
import { ContactForm } from "@/src/components/ContactForm";
import { PostStage } from "@/src/components/contact/PostStage";
import { company } from "@/src/config/company";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";
import "./contact.css";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  return pageMetadata(
    locale,
    "/contact",
    locale === "en" ? `Contact | ${company.legalNameEn}` : locale === "zh" ? `联系我们 | ${company.legalNameEn}` : locale === "ko" ? `문의 | ${company.legalNameEn}` : `Liên hệ | ${company.legalNameVi}`,
    locale === "en"
      ? "Contact TRIEU HY MEDIA in Da Nang for advertising, brand communication, CocoDrama and Hy Garden workspace inquiries."
      : locale === "zh" ? "联系位于岘港的 TRIEU HY MEDIA，咨询广告、品牌传播、CocoDrama 和 Hỷ Garden 工作空间。" : locale === "ko" ? "광고, 브랜드 커뮤니케이션, CocoDrama 및 Hỷ Garden 워크스페이스에 관해 다낭의 TRIEU HY MEDIA로 문의하세요." : "Liên hệ TRIEU HY MEDIA tại Đà Nẵng về quảng cáo, truyền thông thương hiệu, CocoDrama và Hỷ Garden.",
  );
}

export default async function ContactPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getContent(locale);
  const mapsQuery = "77 Thanh Lương 8, Phường Hòa Xuân, Thành phố Đà Nẵng, Việt Nam";
  const mapsLanguage = locale === "zh" ? "zh-CN" : locale;
  const mapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(mapsQuery)}&hl=${mapsLanguage}`;
  const mapsEmbedUrl = `https://www.google.com/maps?q=${encodeURIComponent(mapsQuery)}&output=embed&hl=${mapsLanguage}`;
  const [plate] = company.addressVi.split(","), [number, ...street] = plate.split(" "), address = locale === "vi" ? company.addressVi : company.addressEn, phone = locale === "vi" ? company.phoneDisplay : company.phoneInternational;
  const { name, company: firm, email, phone: call, subject, message } = t.contactPage.fields;
  return (
    <>
      <PostStage
        eyebrow={t.contactPage.eyebrow} title={t.contactPage.title} intro={t.contactPage.intro}
        number={number} street={street.join(" ").toLocaleUpperCase("vi")} name={company.brandName}
        head={[address, phone, company.email]} fields={[name, firm, email, call, subject, message]}
      />
      <section className="letter" data-tone="light">
        <div className="wrap letter-grid">
          <div className="letter-form">
            <h2 className="title">{t.contactPage.formTitle}</h2>
            <p className="letter-intro">{t.contactPage.formIntro}</p>
            <ContactForm locale={locale} />
          </div>
          <aside className="letter-side">
            <figure className="letter-photo">
              <Image src="/fx/post/cafe.webp" alt={locale === "en" ? "Hy Garden coffee workspace" : locale === "zh" ? "Hỷ Garden 咖啡工作空间" : locale === "ko" ? "Hỷ Garden 커피 워크스페이스" : "Không gian coffee workspace Hỷ Garden"} width={1000} height={750} unoptimized />
              <svg viewBox="0 0 40 110" aria-hidden="true"><path d="M28 30v54a9 9 0 0 1-18 0V18a13 13 0 0 1 26 0v70" /></svg>
            </figure>
            <h2 className="subtitle">{t.contactPage.details}</h2>
            <address className="letter-details">
              <strong>{company.legalNameEn}</strong>
              <span>{company.legalNameVi}</span>
              <span>{t.labels.businessId}: {company.businessId}</span>
              <span>{t.labels.representative}: {locale === "vi" ? company.representativeVi : company.representativeEn} — {company.representativeTitle}</span>
              <span>{address}</span>
              <a href={company.phoneHref}>{phone}</a>
              <a href={`mailto:${company.email}`}>{company.email}</a>
              <a href={company.website}>{company.website}</a>
            </address>
            <a className="go" href={mapsUrl} target="_blank" rel="noreferrer">{t.contactPage.map}<Arrow /></a>
          </aside>
        </div>
        <div className="letter-map">
          <iframe title={t.contactPage.map} src={mapsEmbedUrl} loading="lazy" referrerPolicy="no-referrer-when-downgrade" />
        </div>
      </section>
    </>
  );
}
