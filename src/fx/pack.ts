/** Đọc một tệp nhị phân. Khối 3D được nén gzip sẵn vì máy chủ không tự nén loại tệp này; tệp chưa nén thì trả nguyên. */
export async function bytes(path: string): Promise<ArrayBuffer> {
  const answer = await fetch(path);
  if (!answer.ok) throw new Error(`Thiếu tệp cảnh: ${path}`);
  const raw = await answer.arrayBuffer(), [first, second] = new Uint8Array(raw, 0, Math.min(2, raw.byteLength));
  if (first !== 0x1f || second !== 0x8b) return raw;
  return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}
