import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Arrow } from "@/src/components/Arrow";
import { MenuShelf } from "@/src/components/hy-garden/MenuShelf";
import { OrderWebview } from "@/src/components/hy-garden/OrderWebview";
import { WalkStage } from "@/src/components/hy-garden/WalkStage";
import { isLocale, type Locale } from "@/src/content/site";
import { keep, whole } from "@/src/lib/keep";
import { pageMetadata } from "@/src/lib/metadata";
import "./hy-garden.css";

type Translated = { en: string; vi: string; zh: string; ko?: string };
type MenuItem = { code: string; price: string; name: Translated };
type MenuGroup = { id: string; title: Translated; items: MenuItem[] };

const menu: MenuGroup[] = [
  { id: "coffee", title: { vi: "Cà phê truyền thống & Ý", en: "Traditional & Italian coffee", zh: "传统与意式咖啡" }, items: [
    { code: "A1", price: "25K", name: { vi: "Cà phê đen nóng/đá", en: "Black Coffee — Hot/Iced", zh: "越南黑咖啡（热/冰）" } },
    { code: "A2", price: "28K", name: { vi: "Cà phê sữa nóng/đá", en: "Vietnamese Milk Coffee — Hot/Iced", zh: "越南炼乳咖啡（热/冰）" } },
    { code: "A3", price: "35K", name: { vi: "Bạc xỉu nóng/đá", en: "Bac Xiu Milk Coffee — Hot/Iced", zh: "白咖啡（热/冰）" } },
    { code: "A4", price: "40K", name: { vi: "Cà phê muối", en: "Salted Coffee", zh: "海盐咖啡" } },
    { code: "A5", price: "40K", name: { vi: "Cà phê trứng", en: "Vietnamese Egg Coffee", zh: "越南鸡蛋咖啡" } },
    { code: "A6", price: "45K", name: { vi: "Cà phê dừa", en: "Coconut Coffee", zh: "椰子咖啡" } },
    { code: "A7", price: "45K", name: { vi: "Cà phê đá xay", en: "Coffee Frappe", zh: "咖啡冰沙" } },
    { code: "A8", price: "30K", name: { vi: "Espresso nóng/đá", en: "Espresso — Hot/Iced", zh: "浓缩咖啡（热/冰）" } },
    { code: "A9", price: "45K", name: { vi: "Latte nóng/đá", en: "Latte — Hot/Iced", zh: "拿铁咖啡（热/冰）" } },
    { code: "A10", price: "45K", name: { vi: "Cappuccino nóng/đá", en: "Cappuccino — Hot/Iced", zh: "卡布奇诺（热/冰）" } },
    { code: "A11", price: "40K", name: { vi: "Americano", en: "Americano", zh: "美式咖啡" } },
    { code: "A12", price: "55K", name: { vi: "Americano dừa", en: "Coconut Americano", zh: "椰子美式咖啡" } },
    { code: "A13", price: "65K", name: { vi: "Cà phê V60", en: "V60 Hand-Drip Coffee", zh: "V60 手冲咖啡" } },
    { code: "A14", price: "45K", name: { vi: "Magenta Espresso", en: "Magenta Espresso", zh: "洋红浓缩咖啡" } },
    { code: "A15", price: "45K", name: { vi: "Cold Brew vải", en: "Lychee Cold Brew", zh: "荔枝冷萃咖啡" } },
    { code: "A16", price: "45K", name: { vi: "Cold Brew ổi hồng", en: "Pink Guava Cold Brew", zh: "红心芭乐冷萃咖啡" } },
    { code: "A17", price: "45K", name: { vi: "Cold Brew cam vàng", en: "Orange Cold Brew", zh: "香橙冷萃咖啡" } },
  ] },
  { id: "juice", title: { vi: "Nước ép trái cây", en: "Fresh juice", zh: "鲜榨果汁" }, items: [
    { code: "B1", price: "40K", name: { vi: "Nước ép dưa hấu", en: "Watermelon Juice", zh: "西瓜汁" } },
    { code: "B2", price: "40K", name: { vi: "Nước cam ép", en: "Orange Juice", zh: "鲜榨橙汁" } },
    { code: "B3", price: "40K", name: { vi: "Nước ép thơm", en: "Pineapple Juice", zh: "菠萝汁" } },
  ] },
  { id: "smoothies", title: { vi: "Sinh tố & đá xay", en: "Smoothies & frappés", zh: "冰沙与奶昔" }, items: [
    { code: "C1", price: "45K", name: { vi: "Sinh tố xoài", en: "Mango Smoothie", zh: "芒果冰沙" } },
    { code: "C2", price: "45K", name: { vi: "Sữa chua xoài", en: "Mango Yogurt", zh: "芒果酸奶" } },
    { code: "C3", price: "45K", name: { vi: "Sữa chua đào", en: "Peach Yogurt", zh: "蜜桃酸奶" } },
    { code: "C4", price: "45K", name: { vi: "Sinh tố bơ", en: "Avocado Smoothie", zh: "牛油果冰沙" } },
    { code: "C5", price: "45K", name: { vi: "Bơ già dừa non", en: "Ripe Avocado & Young Coconut", zh: "熟牛油果椰子冰沙" } },
    { code: "C6", price: "45K", name: { vi: "Sô-cô-la đá xay", en: "Chocolate Frappe", zh: "巧克力冰沙" } },
    { code: "C7", price: "45K", name: { vi: "Matcha đá xay", en: "Matcha Frappe", zh: "抹茶冰沙" } },
    { code: "C8", price: "45K", name: { vi: "Matcha latte", en: "Matcha Latte", zh: "抹茶拿铁" } },
  ] },
  { id: "tea", title: { vi: "Trà", en: "Tea", zh: "茶饮" }, items: [
    { code: "D1", price: "45K", name: { vi: "Trà đào cam sả", en: "Peach, Orange & Lemongrass Tea", zh: "蜜桃香橙香茅茶" } },
    { code: "D2", price: "45K", name: { vi: "Trà vải", en: "Lychee Tea", zh: "荔枝茶" } },
    { code: "D3", price: "45K", name: { vi: "Trà xoài chanh dây", en: "Mango & Passion Fruit Tea", zh: "芒果百香果茶" } },
    { code: "D5", price: "45K", name: { vi: "Trà gừng thảo mộc nóng", en: "Hot Herbal Ginger Tea", zh: "热姜味草本茶" } },
  ] },
  { id: "other", title: { vi: "Thức uống khác", en: "Other drinks", zh: "其他饮品" }, items: [
    { code: "F1", price: "45K", name: { vi: "Cacao nóng/đá", en: "Cocoa — Hot/Iced", zh: "可可（热/冰）" } },
    { code: "F2", price: "45K", name: { vi: "Matcha nóng/đá", en: "Matcha — Hot/Iced", zh: "抹茶（热/冰）" } },
  ] },
];

/** Tên ảnh ly trong /fx/shelf của từng món. */
const menuImages: Record<string, string> = {
  A1: "coffee-black", A2: "coffee-milk", A3: "bac-xiu", A4: "salt-coffee", A5: "egg-coffee", A6: "coconut-coffee", A7: "coffee-frappe", A8: "coffee-black", A9: "latte", A10: "cappuccino", A11: "americano", A12: "coconut-americano", A13: "v60", A14: "magenta-espresso", A15: "cold-brew-lychee", A16: "cold-brew-guava", A17: "cold-brew-orange",
  B1: "watermelon", B2: "orange-juice", B3: "pineapple-juice",
  C1: "mango-smoothie", C2: "mango-yogurt", C3: "peach-yogurt", C4: "avocado-smoothie", C5: "avocado-coconut", C6: "chocolate-frappe", C7: "matcha-frappe", C8: "matcha-latte",
  D1: "peach-orange-lemongrass-tea", D2: "lychee-tea", D3: "mango-passion-tea", D5: "ginger-tea",
  F1: "cacao", F2: "matcha-hot",
};

const copy = {
  vi: { eyebrow: "Coffee & Workspace", title: "Một khoảng vườn cho cà phê, công việc và những cuộc gặp gỡ đẹp.", intro: "Hỷ Garden là không gian cà phê chậm rãi, thoáng đãng - nơi bạn có thể tập trung làm việc, hẹn gặp bạn bè hoặc chỉ đơn giản là dành một buổi sáng cho mình.", menu: "Thực đơn", menuIntro: "Những món quen thuộc được làm chỉn chu, từ cà phê truyền thống đến trà trái cây và cà phê thủ công.", featured: "Gợi ý từ Hỷ Garden", address: "15 Trung Lương 16", hours: "Mở cửa mỗi ngày · 07:00–21:00", call: "Gọi đặt chỗ", explore: "Xem toàn bộ menu", note: "Giá đã niêm yết theo thực đơn tại quán.", contact: "Liên hệ" },
  en: { eyebrow: "Coffee & Workspace", title: "A garden setting for coffee, focused work and beautiful conversations.", intro: "Hy Garden is an unhurried coffee space for productive work, time with friends, and a gentle morning to yourself.", menu: "Menu", menuIntro: "Familiar favourites, carefully prepared — from Vietnamese coffee to fruit tea and hand-brewed coffee.", featured: "Hy Garden favourites", address: "15 Trung Luong 16", hours: "Open daily · 07:00–21:00", call: "Call to reserve", explore: "View the full menu", note: "Prices follow the menu displayed at the café.", contact: "Contact" },
  zh: { eyebrow: "咖啡与工作空间", title: "一处适合咖啡、专注工作与美好相聚的花园空间。", intro: "Hỷ Garden 是一个从容舒适的咖啡空间，适合专注工作、与朋友相聚，或享受属于自己的清晨。", menu: "菜单", menuIntro: "从越南咖啡到水果茶与手冲咖啡，熟悉的风味都经过细心准备。", featured: "Hỷ Garden 推荐", address: "15 Trung Luong 16", hours: "每日营业 · 07:00–21:00", call: "致电预订", explore: "查看完整菜单", note: "价格以店内菜单为准。", contact: "联系我们" },
  ko: { eyebrow: "커피 & 워크스페이스", title: "커피와 집중, 그리고 좋은 대화를 위한 정원 같은 공간.", intro: "Hỷ Garden은 여유롭고 편안한 카페 공간입니다. 집중해서 일하고, 친구를 만나고, 나만의 아침을 보내기에 좋습니다.", menu: "메뉴", menuIntro: "베트남 커피부터 과일차와 핸드드립 커피까지, 익숙한 메뉴를 정성껏 준비했습니다.", featured: "Hỷ Garden 추천", address: "15 Trung Luong 16", hours: "매일 운영 · 07:00–21:00", call: "예약 전화", explore: "전체 메뉴 보기", note: "가격은 매장 메뉴 기준입니다.", contact: "문의하기" },
} as const;

/** Chữ cho cú máy đi khắp quán (mỗi góc một dòng, tách từ câu giới thiệu) và lời mời ghé quán. */
const spaceCopy = {
  vi: { windowLine: "Mở cửa là thấy vườn", title: "Mỗi góc một nhịp", intro: "Sân trước nhiều cây, tầng trệt để gặp gỡ, tầng trên yên tĩnh để làm việc.", captions: ["Sân trước", "Góc cà phê", "Tầng trên làm việc", "Văn phòng Triệu Hỷ"], lines: ["Tầng trệt để gặp gỡ", "Yên tĩnh để làm việc"], visitTitle: "Ghé Hỷ Garden một buổi sáng" },
  en: { windowLine: "Open the door to a garden", title: "A rhythm for every corner", intro: "A leafy front yard, a ground floor for meeting, and a quiet upstairs for work.", captions: ["Front yard", "Coffee corner", "Upstairs workspace", "Trieu Hy office"], lines: ["A ground floor for meeting", "A quiet place for work"], visitTitle: "Spend a morning at Hy Garden" },
  zh: { windowLine: "推门就是花园", title: "每个角落都有自己的节奏", intro: "绿意满满的前院、适合会面的一楼，以及安静专注的二楼。", captions: ["前院", "咖啡角", "二楼工作区", "Trieu Hy 办公室"], lines: ["适合会面的一楼", "安静专注的二楼"], visitTitle: "来 Hỷ Garden 度过一个早晨" },
  ko: { windowLine: "문을 열면 정원", title: "공간마다 다른 리듬", intro: "초록이 가득한 앞마당, 만남을 위한 1층, 조용히 일하는 2층.", captions: ["앞마당", "커피 코너", "2층 워크스페이스", "Trieu Hy 오피스"], lines: ["만남을 위한 1층", "조용히 일하는 2층"], visitTitle: "Hỷ Garden에서 아침을 보내세요" },
} as const;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  const title = locale === "vi" ? "Hỷ Garden | Coffee & Workspace" : "Hy Garden | Coffee & Workspace";
  const description = "Hy Garden coffee and workspace menu in Da Nang.";
  const metadata = pageMetadata(locale, "/hy-garden", title, description);

  return {
    ...metadata,
    openGraph: {
      type: "website",
      siteName: "Hỷ Garden",
      title,
      description,
      url: `https://trieuhymedia.net/${locale}/hy-garden`,
      locale: locale === "vi" ? "vi_VN" : locale === "zh" ? "zh_CN" : locale === "ko" ? "ko_KR" : "en_US",
      images: [{ url: "/hy-garden/og.jpg", width: 1200, height: 630, alt: "Hỷ Garden — Coffee & Workspace" }],
    },
    twitter: { card: "summary_large_image", title, description, images: ["/hy-garden/og.jpg"] },
  };
}

export default async function HyGardenPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: rawLocale } = await params;
  if (!isLocale(rawLocale)) notFound();
  const locale: Locale = rawLocale;
  const t = copy[locale];
  const translate = (value: Translated) => value[locale] ?? value.en;
  const space = spaceCopy[locale];
  const groups = menu.map((group) => ({ id: group.id, title: translate(group.title), items: group.items.map((item) => ({ code: item.code, name: translate(item.name), price: item.price, image: menuImages[item.code] })) }));
  const corners = [
    [space.captions[0], space.windowLine],
    [space.captions[1], space.lines[0]],
    [keep(space.captions[3], "Triệu Hỷ", "Trieu Hy"), ""],
    [space.captions[2], space.lines[1]],
  ] as const;

  return <>
    <link rel="preconnect" href="https://shopeefood.vn" />
    <link rel="dns-prefetch" href="https://shopeefood.vn" />

    <WalkStage
      head={<>
        <div className="walk-say">
          <p className="walk-name"><strong>Hỷ Garden</strong>{t.eyebrow}</p>
          <h1 className="title">{keep(t.title, "Một khoảng vườn", "cà phê", "công việc", "gặp gỡ đẹp")}</h1>
        </div>
        <div className="walk-do">
          <p className="lead">{t.intro}</p>
          <div className="walk-actions">
            <a className="btn btn--paper" href="#menu">{t.explore}</a>
            <a className="btn btn--line" href="tel:0399219143">{t.call}</a>
          </div>
          <p className="walk-meta"><span>{t.address}</span><span>{t.hours}</span></p>
        </div>
      </>}
      title={space.title}
      intro={space.intro}
      corners={corners}
    />

    <section className="menu dark" data-tone="dark" id="menu">
      <div className="wrap menu-head">
        <h2 className="display">{t.menu}</h2>
        <p className="lead">{t.menuIntro}</p>
      </div>
      <MenuShelf groups={groups} note={t.note} />
    </section>

    <OrderWebview locale={locale} />

    <section className="visit">
      <div className="wrap visit-grid">
        <div className="visit-text">
          <h2 className="title">{whole(keep(space.visitTitle, "Hỷ Garden", "một buổi sáng", "Hy Garden"))}</h2>
          <p className="lead"><span>{t.address}</span><span>{t.hours}</span></p>
          <div className="visit-actions">
            <a className="btn" href="tel:0399219143">0399 219 143</a>
            <Link className="go" href={`/${locale}/contact`}>{t.contact} <Arrow /></Link>
          </div>
        </div>
        <div className="visit-door" aria-hidden="true">
          {/* eslint-disable-next-line @next/next/no-img-element -- ảnh đã nén sẵn đúng cỡ */}
          <img src="/fx/shelf/phong-nho.webp" alt="" width={965} height={1086} loading="lazy" />
          <div className="visit-leaf"><i /></div>
        </div>
      </div>
    </section>
  </>;
}
