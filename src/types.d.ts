import "react";

// Cho phép đặt biến CSS (--ten) ngay trong thuộc tính style.
declare module "react" {
  interface CSSProperties {
    [variable: `--${string}`]: string | number | undefined;
  }
}
