import type { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";
import { WorkshopScrollFx } from "@/src/components/workshop/WorkshopScrollFx";
import { brushFont } from "@/src/lib/fonts";
import { WorkshopRegisterForm } from "@/src/components/workshop/WorkshopRegisterForm";
import { company } from "@/src/config/company";
import { getContent, isLocale, type Locale } from "@/src/content/site";
import { pageMetadata } from "@/src/lib/metadata";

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
  const t = getContent(locale).workshopPage;

  const qrCodeUrl = "/workshop/google-form-registration-qr.png";

  const phases = "phases" in t ? t.phases : [];
  const careerOptions = "careerOptions" in t ? t.careerOptions : [];
  const filmGenres = "filmGenres" in t ? t.filmGenres : null;
  const stats = "stats" in t ? t.stats : [];
  const venues = "venues" in t ? t.venues : [];
  const instructors = "instructors" in t ? t.instructors : [];

  const tuition = "tuition" in t ? t.tuition : null;

  const i18n = {
    vi: {
      instructorEyebrow: "Người đứng lớp",
      instructorTitle: "Vũ Lee & Hoà Nguyễn",
      instructorSubtitle: "Đạo diễn Vũ Lee trực tiếp đứng lớp. Khách mời Hoà Nguyễn (kênh Hulk Nón Lá) chia sẻ cách kể chuyện bằng hình ảnh.",
      gallery1: "Một buổi học AI Film Maker",
      gallery2: "Góc học và thực hành ở Hỷ Garden",
      curriculumEyebrow: "Chương trình học",
      curriculumSubtitle: "15 buổi, 4 giai đoạn. Học tới đâu làm tới đó, cuối khóa có một bộ phim của riêng bạn.",
      phasePrefix: "Giai đoạn",
      sessionPrefix: "Buổi",
      careerEyebrow: "Sau khóa học",
      careerTitle: "Học xong, làm gì tiếp?",
      careerSubtitle: "Phim làm ra có thể phát hành và có thu nhập ngay.",
      incomeCaption: "Thu nhập dự kiến",
      genresTitle: "Thể loại đang cần phim",
      genresPromo: "Quảng bá & văn hóa",
      genresModern: "Hiện đại & kịch tính",
      genresCommercial: "Thương mại & doanh nghiệp",
      philosophyPrefix: "Coco Drama:",
      pricingEyebrow: "Học phí",
      pricingTitle: "Một tấm vé vào nghề",
      pricingIntro: "Học phí rõ ràng, có học bổng Coco Drama cho người đăng ký sớm.",
      saveNote: "Giảm 5.000.000đ cho khóa khai giảng đầu tiên.",
      scholarshipLevelLabel: "Mức hỗ trợ",
      scholarshipPerk1Title: "Tài trợ credit AI để thực hành",
      scholarshipPerk1Desc: "Credit trên các công cụ như Veo 3, Seedance 2.0 để làm bài.",
      scholarshipPerk2Title: "Phát hành phim trên Coco Drama",
      scholarshipPerk2Desc: "Phim tốt nghiệp đạt chuẩn được chiếu tới khán giả Đông Nam Á.",
      scholarshipPerk3Title: "Có thù lao khi sản xuất",
      scholarshipPerk3Desc: "Từ 500k mỗi source 4 phút đến 15 triệu mỗi bộ phim ngắn hoàn chỉnh.",
      venueEyebrow: "Địa điểm",
      venueTitle: "Học ở Hỷ Garden",
      hotlineLabel: "Hotline",
      registerSubtitle: "Để lại thông tin, Hỷ sẽ gọi lại báo lịch khai giảng và mức ưu đãi.",
      qrNote: "Quét bằng camera điện thoại để mở form.",
      closingTitle: "Bộ phim đầu tiên của bạn bắt đầu từ đây.",
      heroLine: "15 buổi. Một bộ phim của riêng bạn.",
      stripHint: "Cuộn để xem từng buổi",
    },
    en: {
      instructorEyebrow: "Lead Instructor & Director",
      instructorTitle: "Vu Lee & Hoà Nguyễn",
      instructorSubtitle: "Directly led by AI Film Director Vu Lee in official partnership with Trieu Hy Media and Guest Creator Hoa Nguyen (Hulk Non La).",
      gallery1: "AI Film Production Live Studio & Conference Hall",
      gallery2: "Creative Workspace & Practice Studio at Hy Garden",
      curriculumEyebrow: "Curriculum Roadmap",
      curriculumSubtitle: "An intensive 15-session studio-grade pipeline combining concise theory, hands-on software mastery, and production of ready-to-release films.",
      phasePrefix: "Phase",
      sessionPrefix: "Session",
      careerEyebrow: "Career & Monetization",
      careerTitle: "3 Career Pathways Post-Graduation",
      careerSubtitle: "Our primary mission is empowering creators to produce commercial-grade films and generate immediate income post-graduation.",
      incomeCaption: "Estimated Earnings / Fee",
      genresTitle: "Priority Genres & Commercial Formats",
      genresPromo: "Cultural & Tourism Showcase",
      genresModern: "Modern Drama & Sci-Fi",
      genresCommercial: "Commercial & Brand Video (TVC)",
      philosophyPrefix: "Coco Drama Philosophy:",
      pricingEyebrow: "Tuition & Scholarship",
      pricingTitle: "Tuition Policy & Coco Drama Scholarship",
      pricingIntro: "Transparent tuition policy combined with the Coco Drama Scholarship program empowering next-generation AI creators.",
      saveNote: "Special early-bird discount saving 5,000,000 VND for the opening masterclass cohort.",
      scholarshipLevelLabel: "Scholarship Support Value",
      scholarshipPerk1Title: "Sponsored AI Studio Credits",
      scholarshipPerk1Desc: "Access computational assets & credits for cutting-edge AI models (Veo 3, Seedance 2.0...).",
      scholarshipPerk2Title: "Commercial Distribution on Coco Drama",
      scholarshipPerk2Desc: "Qualifying graduation films get distributed directly across Southeast Asian streaming audiences.",
      scholarshipPerk3Title: "Production Fee Monetization",
      scholarshipPerk3Desc: "Paid production contracts: from 500k VND/4-min source to 15M VND for a full series.",
      venueEyebrow: t.venueTitle ?? "Venue & Inquiries",
      venueTitle: "Training Venue & Direct Contact",
      hotlineLabel: "Direct Admissions & Support Hotline",
      registerSubtitle: "Submit your registration to receive admissions guidance, schedule confirmation, and early-bird tuition benefits.",
      qrNote: "Scan QR code with your phone camera to open the official registration form instantly.",
      closingTitle: "Your first film starts here.",
      heroLine: "15 sessions. One film of your own.",
      stripHint: "Scroll through each session",
    },
    zh: {
      instructorEyebrow: "主讲导师与特邀嘉宾",
      instructorTitle: "Vu Lee 导演与 Hoà Nguyễn",
      instructorSubtitle: "由 AI 电影导演 Vu Lee 亲自执教，联合 Triệu Hỷ Media 官方及特邀嘉宾 Hoà Nguyễn 倾力打造。",
      gallery1: "实战 AI 影视制作大师课现场",
      gallery2: "Hỷ Garden 线下实训与创作空间",
      curriculumEyebrow: "特训课程体系",
      curriculumSubtitle: "15 节高强度实战课，融合精炼理论与上机实操，确保学员产出可直接发行的毕业大作。",
      phasePrefix: "阶段",
      sessionPrefix: "第",
      careerEyebrow: "就业与商业变现",
      careerTitle: "毕业后 3 大商业合作方向",
      careerSubtitle: "课程核心目标是帮助学员产出具备商业发行价值的优质作品，毕业后快速实现商业变现。",
      incomeCaption: "预期收益 / 制作报酬",
      genresTitle: "重点发行与商业定制片种",
      genresPromo: "文旅宣传与历史文化",
      genresModern: "现代都市与悬疑科幻",
      genresCommercial: "商业定制与企业 TVC",
      philosophyPrefix: "Coco Drama 核心理念：",
      pricingEyebrow: "学费与奖学金",
      pricingTitle: "特惠学费与 Coco Drama 奖学金计划",
      pricingIntro: "公开透明的特训学费体系，协同 Coco Drama 官方奖学金计划扶持新一代 AI 影视创作者。",
      saveNote: "首期开班学员立减 5,000,000 越南盾特惠福利。",
      scholarshipLevelLabel: "学费资助额度",
      scholarshipPerk1Title: "资助实战 AI 算力额度",
      scholarshipPerk1Desc: "提供前沿 AI 模型（Veo 3、Seedance 2.0 等）官方实操算力与制作资源。",
      scholarshipPerk2Title: "Coco Drama 官方直发",
      scholarshipPerk2Desc: "达到发行标准的毕业成片将直接上线 Coco Drama 平台面向东南亚海量观众播出。",
      scholarshipPerk3Title: "商业制作付费报酬",
      scholarshipPerk3Desc: "签约商业制作：从 500k 越盾/4分钟 source 到 1500万 越盾/部完整短剧。",
      venueEyebrow: t.venueTitle ?? "培训地点",
      venueTitle: "培训地点与联系方式",
      hotlineLabel: "招生咨询与官方热线",
      registerSubtitle: "提交报名申请，获取开班时间安排与早鸟学费优惠详情。",
      qrNote: "使用手机相机扫描二维码，快速打开官方移动端报名表单。",
      closingTitle: "你的第一部影片，从这里开始。",
      heroLine: "15 节课，一部属于你的影片。",
      stripHint: "滚动查看每节课",
    },
    ko: {
      instructorEyebrow: "전문 강사진 & 디렉터",
      instructorTitle: "Vu Lee & Hoà Nguyễn",
      instructorSubtitle: "AI 영화 디렉터 Vu Lee 직강 및 Triệu Hỷ Media 공식 협력, 특별 게스트 Hoà Nguyễn 동행.",
      gallery1: "실전 AI 영화 제작 워크숍 현장",
      gallery2: "Hỷ Garden 워크스페이스 실습 공간",
      curriculumEyebrow: "커리큘럼 체계",
      curriculumSubtitle: "15회 실전 세션으로 압축된 파이프라인. 이론과 실습을 거쳐 즉시 배급 가능한 작품을 완성합니다.",
      phasePrefix: "단계",
      sessionPrefix: "세션",
      careerEyebrow: "진로 및 수익 창출",
      careerTitle: "수료 후 3가지 진로 및 협업 기회",
      careerSubtitle: "수료 후 즉시 배급 및 실질적인 수익 창출이 가능한 상업용 포트폴리오 완성을 목표로 합니다.",
      incomeCaption: "예상 수익 / 제작료",
      genresTitle: "공식 배급 및 상업 제작 우선 장르",
      genresPromo: "문화·관광 홍보",
      genresModern: "현대 드라마·미스터리",
      genresCommercial: "상업 광고 & 기업 TVC",
      philosophyPrefix: "Coco Drama 철학:",
      pricingEyebrow: "수강료 및 장학 혜택",
      pricingTitle: "수강료 정책 및 Coco Drama 장학 프로그램",
      pricingIntro: "차세대 AI 영화 창작자를 위한 투명한 수강료 정책과 Coco Drama 공식 장학 지원 프로그램.",
      saveNote: "첫 개강 기수 조기 등록 시 5,000,000 VND 즉시 할인 혜택.",
      scholarshipLevelLabel: "장학 지원 규모",
      scholarshipPerk1Title: "실전 AI 제작 크레딧 지원",
      scholarshipPerk1Desc: "최신 AI 모델(Veo 3, Seedance 2.0 등) 실습용 제작 리소스 및 크레딧 지원.",
      scholarshipPerk2Title: "Coco Drama 공식 배급",
      scholarshipPerk2Desc: "기준을 충족한 수료작은 동남아 관객 대상 Coco Drama 플랫폼에 공식 배급.",
      scholarshipPerk3Title: "상업 제작 유료 계약 기회",
      scholarshipPerk3Desc: "유료 제작 기회: 4분 source당 50만 VND ~ 완편 시리즈당 1,500만 VND.",
      venueEyebrow: t.venueTitle ?? "교육 장소",
      venueTitle: "교육 장소 & 문의처",
      hotlineLabel: "입학 상담 및 공식 핫라인",
      registerSubtitle: "신청서를 작성하시면 개강 일정 및 얼리버드 수강 혜택을 상세히 안내해 드립니다.",
      qrNote: "스마트폰 카메라로 QR 코드를 스캔하여 간편하게 신청하세요.",
      closingTitle: "당신의 첫 영화는 여기서 시작됩니다.",
      heroLine: "15번의 수업, 나만의 영화 한 편.",
      stripHint: "스크롤하여 수업 보기",
    },
  }[locale] || {
    instructorEyebrow: "Đội ngũ Giảng viên",
    instructorTitle: "Vu Lee & Hoà Nguyễn",
    instructorSubtitle: "",
    gallery1: "AI Studio",
    gallery2: "Hy Garden",
    curriculumEyebrow: "Lộ trình",
    curriculumSubtitle: "",
    phasePrefix: "Giai đoạn",
    sessionPrefix: "Buổi",
    careerEyebrow: "Cơ hội nghề nghiệp",
    careerTitle: "Hướng phát triển",
    careerSubtitle: "",
    incomeCaption: "Thu nhập",
    genresTitle: "Thể loại phim",
    genresPromo: "Quảng bá",
    genresModern: "Hiện đại",
    genresCommercial: "Thương mại",
    philosophyPrefix: "Triết lý:",
    pricingEyebrow: "Học Phí & Học Bổng",
    pricingTitle: "Học Phí Ưu Đãi & Học Bổng Coco Drama",
    pricingIntro: "Chính sách học phí và học bổng hỗ trợ học viên.",
    saveNote: "Ưu đãi khai giảng đặc biệt",
    scholarshipLevelLabel: "Mức hỗ trợ",
    scholarshipPerk1Title: "Tài trợ Credit AI",
    scholarshipPerk1Desc: "Cấp tài nguyên thực hành.",
    scholarshipPerk2Title: "Phát hành trên Coco Drama",
    scholarshipPerk2Desc: "Phát hành phim đến khán giả.",
    scholarshipPerk3Title: "Thù lao sản xuất",
    scholarshipPerk3Desc: "Hợp tác sản xuất có trả phí.",
    venueEyebrow: "Địa điểm",
    venueTitle: "Địa điểm đào tạo",
    hotlineLabel: "Hotline",
    registerSubtitle: "Đăng ký ngay",
    qrNote: "Quét mã QR",
    closingTitle: "Bắt đầu ngay",
    heroLine: "15 buổi. Một bộ phim của riêng bạn.",
    stripHint: "Cuộn để xem từng buổi",
  };

  const tc = tuition;
  const repeat = (list: readonly string[]) => [...list, ...list];

  return (
    <WorkshopScrollFx>
      <div className={brushFont.variable}>
        {/* 1. HERO: khung ngắm máy quay chiếu lớp học thật, cuộn thì phóng to kín màn hình */}
        <section className="ws-hero" data-ws-hero>
          <div className="ws-hero-stage">
            <div className="ws-hero-copy">
              <span className="eyebrow">{t.collaboration ?? "Triệu Hỷ Media × Vũ Lee | Coco Drama"}</span>
              <h1 className="ws-title">
                {/* từ cuối tô màu nhấn */}
                {t.title.split(" ").slice(0, -1).join(" ")} <em>{t.title.split(" ").slice(-1)[0]}</em>
              </h1>
              <p className="ws-hero-sub">{t.headline}</p>
              {tc && (
                <p className="ws-hero-price">
                  <strong>{tc.discountPrice}</strong>
                  <del>{tc.originalPrice}</del>
                  <span>{tc.scholarshipSupport}</span>
                </p>
              )}
              <div className="ws-actions">
                <a href="#register" className="ws-button ws-button--solid">{t.ctaRegister}</a>
                <a href="#curriculum" className="ws-button">{t.curriculumTitle}</a>
              </div>
            </div>

            <figure className="ws-viewfinder">
              <video data-ws-video="hero" muted loop playsInline autoPlay preload="metadata" poster="/news/2011/ai-film.jpg" aria-label={i18n.gallery1}>
                <source src="/news/2011/ai-film.mp4" type="video/mp4" />
              </video>
              <span className="ws-vf-corner ws-vf-corner--tl" aria-hidden="true" />
              <span className="ws-vf-corner ws-vf-corner--tr" aria-hidden="true" />
              <span className="ws-vf-corner ws-vf-corner--bl" aria-hidden="true" />
              <span className="ws-vf-corner ws-vf-corner--br" aria-hidden="true" />
              <span className="ws-vf-rec" aria-hidden="true"><i />REC</span>
              <span className="ws-vf-tc" data-ws-timecode="hero" aria-hidden="true">00:00:00:00</span>
              <figcaption className="ws-vf-line">{i18n.heroLine}</figcaption>
            </figure>
          </div>
        </section>

        {stats.length > 0 && (
          <ul className="site-container ws-stats">
            {stats.map((s) => (
              <li key={s.label} data-reveal>
                <strong>{s.value}</strong>
                <span>{s.label}</span>
              </li>
            ))}
          </ul>
        )}

        {/* 2. NGƯỜI ĐỨNG LỚP */}
        <section className="ws-section">
          <div className="site-container">
            <header className="ws-head" data-reveal>
              <span className="eyebrow">{i18n.instructorEyebrow}</span>
              <h2 className="ws-h2">{i18n.instructorTitle}</h2>
              <p>{i18n.instructorSubtitle}</p>
            </header>
            <div className="ws-people">
              {instructors.map((inst, idx) => (
                <article key={inst.name} className="ws-person" data-reveal>
                  <figure className="ws-person-photo">
                    <Image data-ws-parallax src={inst.image} alt={inst.name} width={1200} height={800} unoptimized />
                  </figure>
                  <div className="ws-person-copy">
                    <span className="ws-person-index">0{idx + 1}</span>
                    <h3 className="ws-person-name">{inst.name}</h3>
                    <p className="ws-person-role">{inst.title}</p>
                    <p className="ws-person-bio">{inst.bio}</p>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* 3. LỘ TRÌNH: dải phim chạy ngang */}
        <section className="ws-strip" id="curriculum" data-ws-strip>
          <div className="ws-strip-sticky">
            <div className="site-container ws-strip-head">
              <div>
                <span className="eyebrow">{i18n.curriculumEyebrow}</span>
                <h2 className="ws-h2">{t.curriculumTitle}</h2>
              </div>
              <div className="ws-strip-side">
                <p>{i18n.curriculumSubtitle}</p>
                <p className="ws-strip-counter" aria-hidden="true">
                  {i18n.sessionPrefix} <b data-ws-counter>01</b> / 15 <span>· {i18n.stripHint}</span>
                </p>
              </div>
            </div>
            <div className="ws-film">
              <ol className="ws-track" data-ws-track>
                {phases.map((phase) => [
                  <li key={`phase-${phase.phaseNumber}`} className="ws-frame ws-frame--phase">
                    <span>{i18n.phasePrefix} {phase.phaseNumber}</span>
                    <h3>{phase.phaseTitle}</h3>
                  </li>,
                  ...phase.sessions.map((s) => (
                    <li key={s.sessionNumber} className="ws-frame" data-ws-frame={s.sessionNumber}>
                      <div className="ws-frame-top">
                        <span className="ws-frame-no">{s.sessionNumber}</span>
                        <span className="ws-frame-tag">{s.tag}</span>
                      </div>
                      <h4>{s.title}</h4>
                      <ul>
                        {s.items.map((item, idx) => <li key={idx}>{item}</li>)}
                      </ul>
                      <p className="ws-frame-tools">{s.tools.join(" · ")}</p>
                    </li>
                  )),
                ])}
              </ol>
            </div>
          </div>
        </section>

        {/* 4. SAU KHÓA HỌC */}
        <section className="ws-section">
          <div className="site-container">
            <header className="ws-head" data-reveal>
              <span className="eyebrow">{i18n.careerEyebrow}</span>
              <h2 className="ws-h2">{t.careerOutcomesTitle ?? i18n.careerTitle}</h2>
              <p>{i18n.careerSubtitle}</p>
            </header>
            <ol className="ws-paths">
              {careerOptions.map((opt) => (
                <li key={opt.direction} data-reveal>
                  <span className="ws-path-letter">{opt.direction}</span>
                  <div>
                    <h3>{opt.model}</h3>
                    <p>{opt.desc}</p>
                  </div>
                  <p className="ws-path-income">
                    <small>{i18n.incomeCaption}</small>
                    {opt.income}
                  </p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        {filmGenres && (
          <section className="ws-genres" aria-label={i18n.genresTitle}>
            <div className="site-container">
              <h3 className="ws-genres-title" data-reveal>{i18n.genresTitle}</h3>
            </div>
            {([
              [i18n.genresPromo, filmGenres.promo, 1],
              [i18n.genresModern, filmGenres.modern, -1],
              [i18n.genresCommercial, filmGenres.commercial, 1],
            ] as const).map(([label, list, dir]) => (
              <div key={label} className="ws-marquee-row">
                <span className="ws-marquee-label">{label}</span>
                <p className="ws-marquee" data-ws-marquee data-dir={dir}>
                  {repeat(list).map((g, i) => <span key={i}>{g}</span>)}
                </p>
              </div>
            ))}
            {t.cocoPhilosophy && (
              <p className="site-container ws-genres-note" data-reveal>
                <strong>{i18n.philosophyPrefix}</strong> {t.cocoPhilosophy}
              </p>
            )}
          </section>
        )}

        {/* 5. HỌC PHÍ: tấm vé */}
        {tc && (
          <section className="ws-section" id="tuition">
            <div className="site-container">
              <header className="ws-head" data-reveal>
                <span className="eyebrow">{i18n.pricingEyebrow}</span>
                <h2 className="ws-h2">{i18n.pricingTitle}</h2>
                <p>{i18n.pricingIntro}</p>
              </header>
              <div className="ws-ticket" data-ws-ticket>
                <div className="ws-ticket-main">
                  <p className="ws-ticket-kicker">{t.courseSubtitle} · {tc.discountPriceLabel}</p>
                  <h3 className="ws-ticket-title">{t.title}</h3>
                  <p className="ws-ticket-price">
                    <strong>{tc.discountPrice}</strong>
                    <del>{tc.originalPrice}</del>
                  </p>
                  <p className="ws-ticket-note">{i18n.saveNote}</p>
                  <dl className="ws-ticket-meta">
                    <div><dt>{tc.durationLabel}</dt><dd>{tc.duration}</dd></div>
                    <div><dt>{tc.locationLabel}</dt><dd>{tc.location}</dd></div>
                  </dl>
                  <p className="ws-ticket-sub">{tc.outcomesTitle}</p>
                  <ul className="ws-ticket-list">
                    {tc.outcomes.map((item, idx) => <li key={idx}>{item}</li>)}
                  </ul>
                  <a href="#register" className="ws-button ws-button--solid">{tc.cta}</a>
                </div>
                <div className="ws-ticket-stub">
                  <p className="ws-ticket-kicker">{tc.scholarshipTitle}</p>
                  <p className="ws-ticket-support">{tc.scholarshipSupport}</p>
                  <p className="ws-ticket-note">{tc.scholarshipNote}</p>
                  <ol className="ws-perks">
                    <li><strong>{i18n.scholarshipPerk1Title}</strong><span>{i18n.scholarshipPerk1Desc}</span></li>
                    <li><strong>{i18n.scholarshipPerk2Title}</strong><span>{i18n.scholarshipPerk2Desc}</span></li>
                    <li><strong>{i18n.scholarshipPerk3Title}</strong><span>{i18n.scholarshipPerk3Desc}</span></li>
                  </ol>
                  <p className="ws-ticket-serial" aria-hidden="true">Nº 2026 · 015</p>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* 6. ĐỊA ĐIỂM */}
        <section className="ws-section ws-venue">
          <div className="site-container ws-venue-grid">
            <div data-reveal>
              <span className="eyebrow">{i18n.venueEyebrow}</span>
              <h2 className="ws-h2">{i18n.venueTitle}</h2>
              {venues.map((v) => (
                <p key={v.name} className="ws-venue-line"><strong>{v.name}</strong><br />{v.address}</p>
              ))}
              <p className="ws-venue-line">
                <strong>{i18n.hotlineLabel}</strong><br />
                <a className="ws-hotline" href="tel:0961499943">0961 499 943</a>
              </p>
            </div>
            <figure className="ws-venue-photo">
              <Image data-ws-parallax src="/hy-garden/coffee-workspace.jpg" alt={i18n.gallery2} width={1000} height={667} unoptimized />
              <figcaption>{i18n.gallery2}</figcaption>
            </figure>
          </div>
        </section>

        {/* 7. ĐĂNG KÝ */}
        <section className="ws-section" id="register">
          <div className="site-container">
            <header className="ws-head" data-reveal>
              <span className="eyebrow">{t.eyebrow}</span>
              <h2 className="ws-h2">{t.ctaRegister}</h2>
              <p>{i18n.registerSubtitle}</p>
            </header>
            <div className="ws-register">
              <div>
                <WorkshopRegisterForm locale={locale} formUrl={t.formUrl} />
              </div>
              <aside className="ws-qr">
                <p>{t.scanQr}</p>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={qrCodeUrl} alt="Google Form QR Code" width={200} height={200} />
                <small>{i18n.qrNote}</small>
                <a href={t.formUrl} target="_blank" rel="noreferrer">{t.openInNewTab} <span className="ui-arrow" aria-hidden="true" /></a>
              </aside>
            </div>
          </div>
        </section>

        <section className="ws-closing">
          <div className="site-container">
            <h2 className="ws-h2" data-reveal>{i18n.closingTitle}</h2>
            <a href="#register" className="ws-button ws-button--light">{t.ctaRegister}</a>
          </div>
        </section>
      </div>
    </WorkshopScrollFx>
  );
}
