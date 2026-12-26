import type { Metadata } from "next";
import { TableStage, type Story } from "@/src/components/news/TableStage";
import { CardsStage } from "@/src/components/news/CardsStage";
import { PaintStage } from "@/src/components/news/PaintStage";
import { BathStage } from "@/src/components/news/BathStage";
import { FlashStage } from "@/src/components/news/FlashStage";
import { novemberStories } from "@/src/content/novemberStories";
import { teacherDay2011 } from "@/src/content/teacherDay2011";
import { LineStage } from "@/src/components/news/LineStage";
import { DrumStage } from "@/src/components/news/DrumStage";
import { AlbumStage } from "@/src/components/news/AlbumStage";
import { workshopRecap } from "@/src/content/workshopRecap";
import { workshopRecap19 } from "@/src/content/workshopRecap19";
import { notFound } from "next/navigation";
import { isLocale, type Locale } from "@/src/content/site";
import { company } from "@/src/config/company";
import { pageMetadata } from "@/src/lib/metadata";
import "./news.css";

const copy = {
  vi: { pageTitle: "Tin tức & câu chuyện", read: "Xem chuyện này", watch: "Xem phim lớp học" },
  en: { pageTitle: "News & stories", read: "See this story", watch: "Watch the class film" },
  zh: { pageTitle: "新闻与故事", read: "看这个故事", watch: "看课堂影片" },
  ko: { pageTitle: "뉴스와 이야기", read: "이 이야기 보기", watch: "수업 영상 보기" },
} as const;

/** Bảy chuyện trên trang, mới nhất trước; tên và nhãn lấy từ nội dung của từng khu. */
function stories(locale: Locale): Story[] {
  const thanks = teacherDay2011[locale], november = novemberStories[locale], late = workshopRecap[locale], early = workshopRecap19[locale], recap = late.label.split("/ ")[1];
  return [
    { id: "td20", date: "20.11.2026", label: thanks.kicker, title: thanks.title.join(locale === "zh" ? "" : " ") },
    ...november.stories.map(({ id, date, label, title }) => ({ id: `tin-${id}`, date, label, title })),
    { id: "workshop-2709", date: "27.09.2026", label: recap, title: late.title.join(": ") },
    { id: "mualan-festive", date: "20.09.2026", label: early.lionEyebrow, title: early.lionTitle },
    { id: "workshop-1909", date: early.date, label: recap, title: early.title.join(": ") },
  ];
}

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  const t = copy[locale];
  return pageMetadata(locale, "/news", `${t.pageTitle} | ${company.brandName}`, teacherDay2011[locale].lead);
}

export default async function NewsPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  const november = novemberStories[locale];

  return (
    <div className="news-page">
      <TableStage title={copy[locale].pageTitle} stories={stories(locale)} read={copy[locale].read} />
      <CardsStage copy={teacherDay2011[locale]} />
      <PaintStage story={november.stories[0]} soundOn={november.soundOn} soundOff={november.soundOff} />
      <BathStage story={november.stories[1]} />
      <FlashStage story={november.stories[2]} watch={copy[locale].watch} />
      <LineStage copy={workshopRecap[locale]} date="27.09.2026" soundOn={november.soundOn} soundOff={november.soundOff} />
      <DrumStage copy={workshopRecap19[locale]} date="20.09.2026" before={workshopRecap[locale].archive} />
      <AlbumStage copy={workshopRecap19[locale]} locale={locale} />
    </div>
  );
}
