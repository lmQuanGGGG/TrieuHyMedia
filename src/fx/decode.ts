// Giải nén hình lớn ở luồng phụ. Mở tệp thì trình duyệt tự làm ngoài luồng chính, nhưng co cho vừa ô và cắt dải thì không:
// mỗi tấm làm trang đang cuộn đứng chừng 50 ms.

/** Một dải ngang của tấm hình, `from` là hàng đầu tiên. Tấm lớn cắt ra để mỗi khung hình chỉ phải đưa một phần lên card. */
export type Strip = { from: number; image: ImageBitmap };

/** Chạy ở cả luồng chính lẫn luồng phụ (gửi sang đó dưới dạng chữ), nên không được gọi thứ gì nằm ngoài hàm này. */
async function cut(file: Blob, wide: number, tall: number): Promise<Strip[]> {
  const raw: ImageBitmapOptions = { colorSpaceConversion: "none", premultiplyAlpha: "none" }, high = Math.ceil(tall / 4);
  const image = await createImageBitmap(file, raw), same = image.width === wide && image.height === tall;
  const whole = same ? image : await createImageBitmap(image, { ...raw, resizeWidth: wide, resizeHeight: tall, resizeQuality: "high" });
  const strips = await Promise.all([0, 1, 2, 3].map(async (i) => ({ from: i * high, image: await createImageBitmap(whole, 0, i * high, wide, Math.min(high, tall - i * high), raw) })));
  image.close();
  whole.close();
  return strips;
}

type Ask = [id: number, file: Blob, wide: number, tall: number];
type Answer = [id: number, strips?: Strip[]];
const asked = new Map<number, (strips?: Strip[]) => void>();
let helper: Worker | false | undefined, count = 0;

function hire(): Worker | false {
  const code = `const cut = ${cut}; onmessage = async ({ data: [id, ...ask] }) => { try { const strips = await cut(...ask); postMessage([id, strips], strips.map((strip) => strip.image)); } catch { postMessage([id]); } };`;
  try {
    const made = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })));
    made.onmessage = ({ data: [id, strips] }: MessageEvent<Answer>) => {
      asked.get(id)?.(strips);
      asked.delete(id);
    };
    made.onerror = () => {
      helper = false;
      asked.forEach((answer) => answer());
      asked.clear();
    };
    return made;
  } catch {
    return false;
  }
}

/**
 * Mở tệp hình, co cho vừa `wide` × `tall` rồi cắt thành bốn dải. Hình có cỡ khác thì kéo giãn; toạ độ trong hình tính theo tỉ lệ nên không lệch.
 * Trình duyệt không cho mở luồng phụ thì làm ngay ở luồng chính.
 */
export async function slices(file: Blob, wide: number, tall: number): Promise<Strip[]> {
  helper ??= hire();
  const worker = helper, done = worker && await new Promise<Strip[] | undefined>((resolve) => {
    count += 1;
    asked.set(count, resolve);
    worker.postMessage([count, file, wide, tall] satisfies Ask);
  });
  return done || cut(file, wide, tall);
}
