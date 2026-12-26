"use client";

import { FormEvent, useState } from "react";
import { company } from "@/src/config/company";
import type { Locale } from "@/src/content/site";
import { getContent } from "@/src/content/site";

/** Lời báo sau khi bấm gửi. */
const replies: Record<Locale, { sent: string; review: string; offline: string; unreachable: string }> = {
  vi: {
    sent: "Yêu cầu của bạn đã được gửi thành công.",
    review: "Vui lòng kiểm tra biểu mẫu và thử lại.",
    offline: "Dịch vụ gửi trực tuyến chưa được cấu hình. Vui lòng gửi yêu cầu trực tiếp qua email.",
    unreachable: "Không thể kết nối dịch vụ gửi. Vui lòng gửi yêu cầu trực tiếp qua email.",
  },
  en: {
    sent: "Your inquiry was sent successfully.",
    review: "Please review the form and try again.",
    offline: "Online delivery is not configured yet. Please send your inquiry directly by email.",
    unreachable: "We could not connect to the delivery service. Please send your inquiry directly by email.",
  },
  zh: {
    sent: "您的咨询已成功发送。",
    review: "请检查表单后重试。",
    offline: "在线发送功能尚未配置，请直接通过电子邮件发送您的咨询。",
    unreachable: "无法连接到发送服务，请直接通过电子邮件发送您的咨询。",
  },
  ko: {
    sent: "문의가 정상적으로 전송되었습니다.",
    review: "양식을 확인한 뒤 다시 시도해 주세요.",
    offline: "온라인 전송이 아직 설정되지 않았습니다. 이메일로 직접 문의해 주세요.",
    unreachable: "전송 서비스에 연결할 수 없습니다. 이메일로 직접 문의해 주세요.",
  },
};

export function ContactForm({ locale }: { locale: Locale }) {
  const t = getContent(locale).contactPage, reply = replies[locale];
  const [status, setStatus] = useState<"idle" | "loading" | "success" | "error" | "fallback">("idle");
  const [message, setMessage] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus("loading");
    setMessage("");
    const form = event.currentTarget;
    const payload = Object.fromEntries(new FormData(form));
    try {
      const response = await fetch("/api/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const result = await response.json() as { message?: string; fallback?: boolean };
      if (response.ok) {
        setStatus("success");
        setMessage(reply.sent);
        form.reset();
      } else if (result.fallback) {
        setStatus("fallback");
        setMessage(reply.offline);
      } else {
        setStatus("error");
        setMessage(result.message || reply.review);
      }
    } catch {
      setStatus("fallback");
      setMessage(reply.unreachable);
    }
  }

  const fields = t.fields;
  return (
    <form className="contact-form" onSubmit={submit}>
      <div className="honeypot" aria-hidden="true"><label>Website<input name="website" tabIndex={-1} autoComplete="off" /></label></div>
      <div className="form-grid">
        <label>{fields.name}<input name="name" required minLength={2} maxLength={100} autoComplete="name" /></label>
        <label>{fields.company}<input name="company" maxLength={120} autoComplete="organization" /></label>
        <label>{fields.email}<input name="email" type="email" required maxLength={160} autoComplete="email" /></label>
        <label>{fields.phone}<input name="phone" type="tel" maxLength={30} autoComplete="tel" /></label>
      </div>
      <label>{fields.subject}<input name="subject" required minLength={3} maxLength={160} /></label>
      <label>{fields.message}<textarea name="message" required minLength={10} maxLength={3000} rows={7} /></label>
      <label className="consent"><input name="consent" type="checkbox" value="yes" required /><span>{fields.consent}</span></label>
      <div className="form-end">
        <div>
          <button className="btn" type="submit" disabled={status === "loading"}>{status === "loading" ? fields.sending : fields.submit}</button>
          {message && <div className={`form-status form-status--${status}`} role="status">{message}{status === "fallback" && <>{" "}<a href={`mailto:${company.email}`}>{company.email}</a></>}</div>}
        </div>
        {status === "success" && (
          <svg className="postmark" viewBox="0 0 200 200" aria-hidden="true">
            <defs><path id="postmark-ring" d="M100 100m-70 0a70 70 0 1 1 140 0a70 70 0 1 1 -140 0" /></defs>
            <circle cx="100" cy="100" r="92" /><circle cx="100" cy="100" r="54" />
            <text><textPath href="#postmark-ring" startOffset="4%">{company.brandName}</textPath></text>
            <path d="M66 88q11-9 22 0t22 0 22 0M66 102q11-9 22 0t22 0 22 0M66 116q11-9 22 0t22 0 22 0" />
          </svg>
        )}
      </div>
    </form>
  );
}
