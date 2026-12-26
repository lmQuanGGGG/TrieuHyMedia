import { SunPaper } from "@/src/components/SunPaper";
import { company } from "@/src/config/company";
import type { Locale } from "@/src/content/site";
import "./legal.css";

const labels: Record<Locale, { kind: string; effective: string; contact: string; questions: string }> = {
  vi: { kind: "Pháp lý", effective: "Ngày hiệu lực", contact: "Thông tin liên hệ", questions: "Mọi câu hỏi về nội dung này có thể gửi đến" },
  en: { kind: "Legal", effective: "Effective date", contact: "Contact information", questions: "Questions about this document may be sent to" },
  zh: { kind: "法律信息", effective: "生效日期", contact: "联系信息", questions: "有关本文件的问题可发送至" },
  ko: { kind: "법적 고지", effective: "시행일", contact: "연락처", questions: "본 문서에 관한 문의는 다음 이메일로 보내 주세요:" },
};

export function LegalPage({ locale, title, intro, sections }: { locale: Locale; title: string; intro: string; sections: readonly (readonly [string, string])[] }) {
  const { kind, effective, contact, questions } = labels[locale];
  return (
    <SunPaper>
      <div className="wrap legal">
        <header>
          <p className="legal-kind">{kind}</p>
          <h1 className="display">{title}</h1>
          <p className="legal-date">{effective}<strong>{locale === "en" ? company.privacyEffectiveDate : company.privacyEffectiveDateVi}</strong></p>
        </header>
        <div className="legal-text">
          <p className="lead">{intro}</p>
          {sections.map(([heading, copy]) => <section key={heading}><h2 className="subtitle">{heading}</h2><p>{copy}</p></section>)}
          <section><h2 className="subtitle">{contact}</h2><p>{questions} <a href={`mailto:${company.email}`}>{company.email}</a>.</p></section>
        </div>
      </div>
    </SunPaper>
  );
}
