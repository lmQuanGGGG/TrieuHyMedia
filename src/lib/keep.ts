import { createElement, type ReactNode } from "react";

/** Giữ các cụm từ không bị xuống dòng giữa chừng, ví dụ "hợp tác", "nội dung số", "short-form". Dấu gạch dài luôn đi cùng chữ đứng trước nó. */
export function keep(text: string, ...phrases: readonly string[]): string {
  // Sau dấu nối là chữ nối không bề ngang: trình duyệt không ngắt dòng ở đó nữa.
  return phrases.reduce((out, phrase) => out.replaceAll(phrase, phrase.replaceAll(" ", "\u00a0").replaceAll("-", "-\u2060")), text).replaceAll(" — ", "\u00a0— ");
}

/** Từ và cụm hay gặp trong các tiêu đề tiếng Trung; cụm dài đứng trước để không bị cụm ngắn nằm trong nó giành mất. */
const WORDS = [
  "毕业后", "商业", "合作方向", "开启一次", "清晰的", "沟通", "有一个", "等待", "启动的", "项目", "本地化", "短剧", "带到", "五个", "东南亚", "市场",
  "老师", "英语", "一个", "充满", "灵感的", "下午", "故事", "由此", "启程", "早该", "说出口的", "感谢", "动态", "运镜", "控制", "第一部", "影片", "从这里", "开始",
  "越南", "炼乳", "咖啡", "度过", "早晨", "数字", "产品", "运营", "画面", "客户", "自在", "视频", "吸引力", "品牌", "表达", "保持", "一致。",
  "角色", "生成", "多角度", "一致性", "工作室", "搭建", "进度", "团队协作", "重点发行", "定制", "片种",
];
const SPLIT = new RegExp(`(${WORDS.join("|")})`);

/** Chữ Trung xuống dòng được ở bất cứ đâu, kể cả giữa một từ. Bọc từng từ lại để tiêu đề luôn ngắt ở ranh giới từ; chữ khác giữ nguyên. */
export function whole(text: string): ReactNode {
  const parts = text.split(SPLIT);
  return parts.length === 1 ? text : parts.map((part, i) => (i % 2 ? createElement("span", { key: i, className: "whole" }, part) : part));
}
