import { keep } from "@/src/lib/keep";

/** Máy nhắc chữ: câu nào đi qua giữa màn hình thì sáng lên. Trình duyệt chưa có hoạt cảnh theo cuộn thì mọi câu sáng sẵn. */
export function Prompter({ title, text }: { title: string; text: string }) {
  const lines = text.match(/[^.。]+[.。]\s*/g) ?? [text];
  return (
    <section className="prompt">
      <div className="wrap prompt-grid">
        <h2 className="title">{keep(title)}</h2>
        <div className="prompt-text">
          {lines.map((line) => <p key={line}>{line.trim()}</p>)}
        </div>
      </div>
    </section>
  );
}
