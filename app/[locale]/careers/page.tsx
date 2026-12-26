import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { FanStage } from "@/src/components/careers/FanStage";
import { FilterStage } from "@/src/components/careers/FilterStage";
import { LevelStage } from "@/src/components/careers/LevelStage";
import { PassStage } from "@/src/components/careers/PassStage";
import { SetStage } from "@/src/components/careers/SetStage";
import { company } from "@/src/config/company";
import { isLocale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";
import { words } from "./words";
import "./careers.css";

const APPLY = "https://forms.gle/H7SkqwSHmoAFN5kq7";

/** Ba màu của mỗi thương hiệu, cùng thứ tự với lời tả trong `words`. */
const CHIPS = [["#123A32", "#FBFBF8", "#C6572B"], ["#4C7A46", "#FBFBF8", "#B98956"], ["#0E2338", "#1F7F7C", "#E56F58"], ["#B2382E", "#F4ECDD", "#2C2A28"]] as const;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  const t = words[locale];
  return pageMetadata(locale, "/careers", `${t.pageTitle} | ${company.brandName}`, t.intro);
}

export default async function CareersPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  const t = words[locale];

  return (
    <div className="careers-page">
      <SetStage
        open={{ by: t.eyebrow, title: [t.titleA, t.titleB], intro: t.intro, quick: t.quick, apply: t.cta, href: APPLY }}
        team={{ title: t.teamTitle, note: t.teamNote }}
        qualities={t.qualities}
        goal={{ label: t.goalLabel, text: t.goal }}
      />
      <LevelStage title={t.scoreTitle} note={t.scoreNote} hint={t.scoreHint} headers={t.headers} rows={t.rows} />
      <FanStage
        title={t.paletteTitle}
        intro={t.paletteIntro}
        palette={t.palette}
        brandsTitle={t.brandHeading}
        brands={t.brands.map(([name, colors, text], i) => ({ name, colors, text, chips: CHIPS[i] }))}
      />
      <FilterStage title={t.photoTitle} text={t.photoCopy} />
      <PassStage
        title={t.applyLabel}
        text={t.apply}
        cta={t.cta}
        href={APPLY}
        card={{ photo: "/careers-hero-creator.jpg", alt: t.imageAlt, by: t.eyebrow, caption: t.photoCaption, jobs: t.quick }}
      />
    </div>
  );
}
