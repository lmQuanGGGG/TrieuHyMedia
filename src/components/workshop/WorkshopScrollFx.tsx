"use client";

import type { ReactNode } from "react";
import { PageScrollFx } from "@/src/components/scroll/PageScrollFx";

/** Trang khóa học dùng bộ hiệu ứng cuộn chung. */
export function WorkshopScrollFx({ children }: { children: ReactNode }) {
  return <PageScrollFx>{children}</PageScrollFx>;
}
