import { createElement, type ReactNode } from "react";

/** Cụm chữ hay gặp trong tiêu đề, đứt đôi khi xuống dòng thì khó đọc. */
const PHRASES = [
  "truyền thông", "câu chuyện", "khoảnh khắc", "phim ngắn", "làm phim", "làm việc", "làm nên", "giọng nói", "nhạc nền", "thảo mộc", "truyền thống", "thức uống", "Thức uống",
  "sản phẩm số", "bản địa hóa", "Đông Nam Á", "mười lăm buổi", "Một bộ phim", "khách hàng", "thoải mái", "điểm cuốn", "nhận diện", "thương hiệu", "thực chiến", "Đạo diễn", "bằng AI",
  "Vũ Lee", "Triệu Hỷ Media", "Trieu Hy Media",
];

/** Giữ các cụm từ không bị xuống dòng giữa chừng, ví dụ "hợp tác", "nội dung số", "short-form". Dấu gạch dài và gạch chéo luôn đi cùng chữ đứng trước nó. */
export function keep(text: string, ...phrases: readonly string[]): string {
  // Sau dấu nối là chữ nối không bề ngang: trình duyệt không ngắt dòng ở đó nữa.
  return [...phrases, ...PHRASES].reduce((out, phrase) => out.replaceAll(phrase, phrase.replaceAll(" ", "\u00a0").replaceAll("-", "-\u2060")), text)
    .replaceAll(" — ", "\u00a0— ").replaceAll(" / ", "\u00a0/ ");
}

/** Từ và cụm hay gặp trong các tiêu đề tiếng Trung; cụm dài đứng trước để không bị cụm ngắn nằm trong nó giành mất. */
const WORDS = [
  "毕业后", "商业", "合作方向", "开启一次", "清晰的", "沟通", "有一个", "等待", "启动的", "项目", "本地化", "短剧", "带到", "五个", "东南亚", "市场",
  "老师", "英语", "一个", "充满", "灵感的", "下午", "故事", "由此", "启程", "早该", "说出口的", "感谢", "动态", "运镜", "控制", "第一部", "影片", "从这里", "开始",
  "越南", "炼乳", "咖啡", "度过", "早晨", "数字", "产品", "运营", "画面", "客户", "自在", "视频", "吸引力", "品牌", "表达", "保持", "一致。",
  "角色", "生成", "多角度", "一致性", "工作室", "搭建", "进度", "团队协作", "重点发行", "定制", "片种",
  "影视全流程", "制作", "实战营", "携手", "导演", "展开", "深度特训", "实战课程", "课时", "核心进阶", "阶段", "大型", "实战项目", "属于", "你自己的", "一部影片", "意式咖啡",
];
const SPLIT = new RegExp(`(${WORDS.join("|")})`);

/** Như `keep`, thêm phần chữ Trung: chữ Trung xuống dòng được ở bất cứ đâu, kể cả giữa một từ, nên phải bọc từng từ lại. */
export function whole(text: string, ...phrases: readonly string[]): ReactNode {
  const parts = keep(text, ...phrases).split(SPLIT);
  return parts.length === 1 ? parts[0] : parts.map((part, i) => (i % 2 ? createElement("span", { key: i, className: "whole" }, part) : part));
}
