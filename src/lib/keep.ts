/** Giữ các cụm từ không bị xuống dòng giữa chừng, ví dụ "hợp tác", "nội dung số". */
export function keep(text: string, ...phrases: readonly string[]): string {
  return phrases.reduce((out, phrase) => out.replaceAll(phrase, phrase.replaceAll(" ", "\u00a0")), text);
}
