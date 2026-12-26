/** Giữ các cụm từ không bị xuống dòng giữa chừng, ví dụ "hợp tác", "nội dung số", "short-form". Dấu gạch dài luôn đi cùng chữ đứng trước nó. */
export function keep(text: string, ...phrases: readonly string[]): string {
  // Sau dấu nối là chữ nối không bề ngang: trình duyệt không ngắt dòng ở đó nữa.
  return phrases.reduce((out, phrase) => out.replaceAll(phrase, phrase.replaceAll(" ", "\u00a0").replaceAll("-", "-\u2060")), text).replaceAll(" — ", "\u00a0— ");
}
