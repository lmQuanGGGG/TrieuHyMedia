import type { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";
import { Arrow } from "@/src/components/Arrow";
import { ClassFilm } from "@/src/components/workshop/ClassFilm";
import { EditStage } from "@/src/components/workshop/EditStage";
import { TicketStage } from "@/src/components/workshop/TicketStage";
import { WaysStage } from "@/src/components/workshop/WaysStage";
import { WorkshopRegisterForm } from "@/src/components/workshop/WorkshopRegisterForm";
import { novemberStories } from "@/src/content/novemberStories";
import { company } from "@/src/config/company";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { whole } from "@/src/lib/keep";
import { pageMetadata } from "@/src/lib/metadata";
import { words } from "./words";
import "./workshop.css";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  const t = getContent(locale).workshopPage;
  const title = `${t.title} | ${company.brandName}`;
  const description = `${t.headline}. ${t.description}`;
  const metadata = pageMetadata(locale, "/workshop", title, description);

  return {
    ...metadata,
    openGraph: {
      type: "website",
      siteName: company.brandName,
      title,
      description,
      url: `https://trieuhymedia.net/${locale}/workshop`,
      locale: locale === "vi" ? "vi_VN" : locale === "zh" ? "zh_CN" : locale === "ko" ? "ko_KR" : "en_US",
      images: [{ url: "/workshop/vulee-speaker.jpg", width: 1200, height: 800, alt: t.title }],
    },
    twitter: { card: "summary_large_image", title, description, images: ["/workshop/vulee-speaker.jpg"] },
  };
}

export default async function WorkshopPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = getContent(locale).workshopPage, w = words[locale], fee = t.tuition;

  return (
    <div className="workshop-page">
      <EditStage
        locale={locale}
        open={{ by: t.collaboration, title: t.title, headline: t.headline, price: { now: fee.discountPrice, was: fee.originalPrice, help: fee.scholarshipSupport }, register: t.ctaRegister, browse: t.curriculumTitle }}
        intro={{ title: t.curriculumTitle, text: w.curriculumSubtitle }}
        phases={t.phases}
        labels={{ phase: w.phasePrefix, session: w.sessionPrefix }}
        close={{ line: w.heroLine, stats: t.stats, register: t.ctaRegister }}
      />
      <WaysStage title={w.careerTitle} intro={w.careerSubtitle} pay={w.incomeCaption} ways={t.careerOptions} />

      <section className="case" data-tone="dark" aria-labelledby="genres">
        <div className="wrap case-in">
          <h2 id="genres" className="title">{whole(w.genresTitle)}</h2>
          {([[w.genresPromo, t.filmGenres.promo], [w.genresModern, t.filmGenres.modern], [w.genresCommercial, t.filmGenres.commercial]] as const).map(([name, list]) => (
            <ul key={name} className="case-group">
              <li className="tape tape--name" style={{ "--i": 0 }}><h3>{name}</h3></li>
              {list.map((genre, i) => <li key={genre} className="tape" style={{ "--i": i + 1 }}><span>{genre}</span></li>)}
            </ul>
          ))}
          <p className="lead case-note"><strong>{w.philosophyPrefix}</strong> {t.cocoPhilosophy}</p>
        </div>
      </section>

      <section className="teach" data-tone="light" aria-labelledby="teachers">
        <div className="wrap">
          <header className="teach-head">
            <h2 id="teachers" className="title">{w.instructorEyebrow}</h2>
            <p className="lead">{w.instructorSubtitle}</p>
          </header>
          <div className="teach-row">
            {t.instructors.map(({ name, title, image, bio }) => (
              <article key={name} className="teach-one">
                <figure className="teach-shot">
                  <Image src={image} alt={name} width={940} height={1176} sizes="(max-width: 640px) 92vw, (max-width: 960px) 46vw, 30vw" />
                  <figcaption className="teach-name"><h3>{name}</h3><p>{title}</p></figcaption>
                </figure>
                <p>{bio}</p>
              </article>
            ))}
            <div className="teach-one">
              <ClassFilm src="/news/2011/ai-film.mp4#t=7" poster="/news/2011/ai-film.jpg" label={w.gallery1} soundOn={novemberStories[locale].soundOn} soundOff={novemberStories[locale].soundOff} />
            </div>
          </div>
        </div>
      </section>

      <TicketStage
        title={w.pricingTitle}
        intro={w.pricingIntro}
        main={{
          kicker: `${t.courseSubtitle} · ${fee.discountPriceLabel}`,
          name: t.title,
          now: fee.discountPrice,
          was: fee.originalPrice,
          note: w.saveNote,
          facts: [{ label: fee.durationLabel, value: fee.duration }, { label: fee.locationLabel, value: fee.location }],
          listTitle: fee.outcomesTitle,
          list: fee.outcomes,
          go: fee.cta,
        }}
        stub={{
          kicker: fee.scholarshipTitle,
          support: fee.scholarshipSupport,
          note: fee.scholarshipNote,
          perks: [
            { title: w.scholarshipPerk1Title, text: w.scholarshipPerk1Desc },
            { title: w.scholarshipPerk2Title, text: w.scholarshipPerk2Desc },
            { title: w.scholarshipPerk3Title, text: w.scholarshipPerk3Desc },
          ],
        }}
      />

      <section id="register" className="join" data-tone="light">
        <div className="wrap join-grid">
          <div className="call">
            <header className="call-head">
              <h2 className="title">{t.ctaRegister}</h2>
              <p className="lead">{w.registerSubtitle}</p>
            </header>
            <WorkshopRegisterForm locale={locale} formUrl={t.formUrl} />
          </div>
          <div>
            <figure className="join-photo">
              <Image src="/hy-garden/coffee-workspace.jpg" alt={w.gallery2} width={1448} height={1086} sizes="(max-width: 900px) 92vw, 38vw" />
              <figcaption>{w.gallery2}</figcaption>
            </figure>
            <div className="join-place">
              <h3 className="subtitle">{w.venueTitle}</h3>
              {t.venues.map(({ name, address }) => <p key={name}><strong>{name}</strong><br />{address}</p>)}
              <p>{w.hotlineLabel} <a href="tel:0961499943">{t.hotline}</a></p>
            </div>
            <div className="join-scan">
              {/* eslint-disable-next-line @next/next/no-img-element -- mã QR giữ nguyên từng điểm ảnh để máy quét đọc được */}
              <img src="/workshop/google-form-registration-qr.png" alt="Google Form QR Code" width={264} height={264} loading="lazy" />
              <div>
                <p>{t.scanQr}</p>
                <small>{w.qrNote}</small>
                <a className="go" href={t.formUrl} target="_blank" rel="noreferrer">{t.openInNewTab}</a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="start dark" data-tone="dark">
        <div className="wrap start-in">
          <h2 className="title">{whole(w.closingTitle)}</h2>
          <a className="btn" href="#register">{t.ctaRegister}<Arrow /></a>
        </div>
        <div className="start-tracks" aria-hidden="true"><i /></div>
      </section>
    </div>
  );
}
