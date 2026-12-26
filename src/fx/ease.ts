// Phép tính nhịp chuyển động dùng chung cho mọi cảnh. Chỉ có phép tính, không nhớ gì giữa hai lần gọi.

export type Span = readonly [from: number, to: number];

export const clamp01 = (value: number) => Math.min(1, Math.max(0, value));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (t: number) => t * t * (3 - 2 * t);
/** Tiến độ 0..1 của `p` trong một đoạn. */
export const seg = (p: number, [from, to]: Span) => clamp01((p - from) / (to - from));
/** Như `seg` nhưng vào ra êm. */
export const ease = (p: number, span: Span) => smooth(seg(p, span));
/** Hiện trong [a, b], tan ra hai đầu trong quãng `fade`. */
export const within = (p: number, [from, to]: Span, fade = 0.03) => Math.min(smooth(clamp01((p - from) / fade + 1)), smooth(clamp01((to - p) / fade + 1)));

/** Đường cong mượt đi qua các mốc [tiến độ, giá trị]; không vọt lố, không khựng ở giữa mốc. Hai mốc liền nhau cùng giá trị là đứng yên thật. */
export function track(keys: readonly (readonly [p: number, value: number])[]) {
  const n = keys.length;
  const slope = keys.slice(1).map(([p, v], i) => (v - keys[i][1]) / (p - keys[i][0]));
  const tangent = keys.map((_, i) => {
    if (i === 0 || i === n - 1) return 0;
    const a = slope[i - 1], b = slope[i];
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  });
  return (p: number) => {
    if (p <= keys[0][0]) return keys[0][1];
    if (p >= keys[n - 1][0]) return keys[n - 1][1];
    let i = 0;
    while (p > keys[i + 1][0]) i += 1;
    const width = keys[i + 1][0] - keys[i][0], t = (p - keys[i][0]) / width, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * keys[i][1] + (t3 - 2 * t2 + t) * width * tangent[i] + (3 * t2 - 2 * t3) * keys[i + 1][1] + (t3 - t2) * width * tangent[i + 1];
  };
}
