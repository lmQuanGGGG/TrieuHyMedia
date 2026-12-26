// Dãy khung hình dựng sẵn, cuộn tới đâu chiếu tới đó. Tệp tải thưa trước, dày sau, nên cuộn nhanh vẫn có hình;
// chỉ vài khung quanh chỗ đang xem được giải nén và nằm trên card đồ hoạ, vì mỗi khung mở ra nặng chừng 6 MB.

export type Shown = {
  /** Hai khung kề thời điểm đang hỏi; thiếu khung nào thì khung gần nhất đang có thế chỗ. */
  before: { index: number; texture: WebGLTexture };
  after: { index: number; texture: WebGLTexture };
  /** Đúng hai khung cần đã nằm trên card; chưa thì cảnh nên vẽ tiếp. */
  exact: boolean;
};

type Options = {
  /** Địa chỉ của khung thứ `index`. */
  file: (index: number) => string;
  count: number;
  wide: number;
  tall: number;
  /** Giữ bao nhiêu khung trên card. */
  keep?: number;
};

type Slot = { texture: WebGLTexture; index: number };

export function strip(gl: WebGL2RenderingContext, { file, count, wide, tall, keep = 10 }: Options) {
  const files: (Blob | undefined)[] = [], broken = new Set<number>(), opening = new Set<number>(), opened = new Map<number, ImageBitmap>(), abort = new AbortController();
  const slots: Slot[] = Array.from({ length: keep }, () => {
    const texture = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, wide, tall);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return { texture, index: -1 };
  });
  let want = 0, way = 1, gone = false, ready: () => void = () => undefined, fail: (reason: Error) => void = () => undefined;
  const first = new Promise<void>((resolve, reject) => {
    ready = resolve;
    fail = reject;
  });

  /** Những khung cần có quanh chỗ đang xem, cần nhất đứng trước; phía đang cuộn tới được chuẩn bị xa hơn. */
  const near = () => {
    const list: number[] = [], base = Math.floor(want), ahead = Math.ceil(keep * 0.6), behind = keep - ahead;
    for (let step = 0; step < keep; step += 1) for (const index of way > 0 ? [base + 1 + step, base - step] : [base - step, base + 1 + step]) {
      const far = way > 0 ? index - base : base + 1 - index;
      if (index >= 0 && index < count && far <= ahead && far > -behind && !list.includes(index)) list.push(index);
    }
    return list.slice(0, keep);
  };
  const unpack = () => {
    if (gone) return;
    for (const index of near()) {
      if (opening.size >= 3) return;
      const blob = files[index];
      if (!blob || opening.has(index) || opened.has(index) || broken.has(index) || slots.some((slot) => slot.index === index)) continue;
      opening.add(index);
      createImageBitmap(blob, { premultiplyAlpha: "premultiply", colorSpaceConversion: "none" }).then((bitmap) => {
        opening.delete(index);
        if (gone) return bitmap.close();
        opened.set(index, bitmap);
        ready();
        unpack();
      }, () => {
        opening.delete(index);
        broken.add(index);
        unpack();
      });
    }
  };
  /** Mỗi lần vẽ chỉ đưa một khung lên card, để cuộn không khựng. */
  const lift = () => {
    const list = near();
    for (const [index, bitmap] of opened) if (!list.includes(index)) {
      bitmap.close();
      opened.delete(index);
    }
    const next = list.find((index) => opened.has(index));
    if (next === undefined) return;
    const free = slots.reduce((worst, slot) => (list.includes(slot.index) ? worst : worst && Math.abs(worst.index - want) > Math.abs(slot.index - want) ? worst : slot), undefined as Slot | undefined);
    const bitmap = opened.get(next);
    if (!free || !bitmap) return;
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, free.texture);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, bitmap);
    free.index = next;
    bitmap.close();
    opened.delete(next);
  };

  /** Người xem bắt đầu cuộn, hoặc đã nán lại một lúc: lúc đó mới tải nốt các khung xen giữa, để chữ và ảnh khác của trang về trước. */
  let moved: () => void = () => undefined;
  const wanted = new Promise<void>((resolve) => {
    moved = resolve;
    window.setTimeout(resolve, 2500);
  });
  const load = async () => {
    const queue: number[] = [0], sparse = Math.ceil(count / 4);
    for (const stride of [8, 4, 2, 1]) for (let i = 0; i < count; i += stride) if (!queue.includes(i)) queue.push(i);
    let taken = 0;
    const worker = async () => {
      for (let i = queue.shift(); i !== undefined && !gone; i = queue.shift()) {
        if ((taken += 1) > sparse) await wanted;
        try {
          const answer = await fetch(file(i), { signal: abort.signal });
          if (!answer.ok) throw new Error(String(answer.status));
          files[i] = await answer.blob();
        } catch {
          broken.add(i); // Rớt mạng giữa chừng: khung kế bên thế chỗ.
        }
        unpack();
      }
    };
    await Promise.all(Array.from({ length: 6 }, worker));
    if (!files.some(Boolean)) fail(new Error("Không tải được khung hình nào"));
  };
  void load();

  return {
    /** Xong khi khung đầu tiên đã giải nén; không tải được gì thì báo lỗi để trang dùng bản tĩnh. */
    first,
    /** Hỏi khung quanh thời điểm `time` (số lẻ được). Chưa có khung nào thì trả về `undefined`. */
    at(time: number): Shown | undefined {
      const next = Math.min(count - 1, Math.max(0, time));
      if (next !== want) way = next > want ? 1 : -1;
      want = next;
      if (want > keep) moved();
      lift();
      unpack();
      let before: Slot | undefined, after: Slot | undefined;
      for (const slot of slots) {
        if (slot.index < 0) continue;
        if (slot.index <= want && (!before || slot.index > before.index)) before = slot;
        if (slot.index >= want && (!after || slot.index < after.index)) after = slot;
      }
      const one = before ?? after, two = after ?? before;
      const has = (index: number) => broken.has(index) || one?.index === index || two?.index === index;
      return one && two ? { before: { ...one }, after: { ...two }, exact: has(Math.floor(want)) && has(Math.ceil(want)) } : undefined;
    },
    dispose() {
      gone = true;
      abort.abort();
      for (const bitmap of opened.values()) bitmap.close();
      opened.clear();
    },
  };
}

export type Strip = ReturnType<typeof strip>;
