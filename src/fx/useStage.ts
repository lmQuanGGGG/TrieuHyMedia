"use client";

import { useEffect, useRef } from "react";
import { runStage, type Frame, type Make } from "./stage";

type Options<T> = { make?: () => Promise<Make<T>>; data: T; pixels?: number; onFrame?: (frame: Frame) => void };

/** Gắn một cảnh cuộn vào phần tử. `make` phải là hằng khai báo ngoài component để cảnh không bị dựng lại mỗi lần vẽ; khu chỉ có chữ thì bỏ trống. */
export function useStage<T>({ make, data, pixels, onFrame }: Options<T>) {
  const root = useRef<HTMLElement>(null), latest = useRef({ data, onFrame });
  useEffect(() => {
    latest.current = { data, onFrame };
  });
  useEffect(() => {
    const section = root.current;
    if (!section) return;
    return runStage<T>(section, { make, data: () => latest.current.data, pixels, onFrame: (frame) => latest.current.onFrame?.(frame) });
  }, [make, pixels]);
  return root;
}
