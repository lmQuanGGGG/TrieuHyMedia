import { picture, plain, texture } from "./gl";

/**
 * Phim chạy trên một mặt phẳng trong cảnh. Lấy hình từ thẻ <video> của trang (thẻ để `preload="none"`), nên nút bật tiếng của trang vẫn điều khiển được.
 * Tới lượt mới mở, đi xa thì nhả hẳn: phim mở dở vẫn chiếm đường tải và làm các phim sau đứng hình.
 */
export function reel(gl: WebGL2RenderingContext, video: HTMLVideoElement | null | undefined, poster: string) {
  const made = plain(gl, [18, 18, 18]);
  // Nhả phim là gỡ địa chỉ khỏi thẻ, nên nhớ lại để lần sau gắn vào.
  const source = video?.getAttribute("src") ?? "";
  let playing = false, wanted = false, dead = false, asked = false, seen = -1, still: HTMLImageElement | undefined;
  if (video) video.controls = false;
  const show = () => {
    if (!dead && still) texture(gl, still, {}, made);
  };
  const open = () => {
    if (!video || wanted) return;
    wanted = true;
    if (!video.getAttribute("src")) video.src = source;
    video.play().catch(() => undefined);
  };
  const close = () => {
    if (!video || !wanted) return;
    wanted = playing = false;
    video.pause();
    video.muted = true;
    video.removeAttribute("src");
    video.load();
    seen = -1;
    show();
  };
  return {
    texture: made,
    /** Gọi mỗi khung hình. `near`: sắp tới lượt, tải ảnh chờ; `on`: đang xem, chạy phim. Trả về true khi cần vẽ tiếp. */
    run(near: boolean, on: boolean): boolean {
      if (near && !asked) {
        asked = true;
        picture(poster).then((image) => {
          still = image;
          if (!playing) show();
        }).catch(() => undefined);
      }
      if (on) open();
      else if (!near) close();
      else if (wanted) {
        video?.pause();
        wanted = false;
      }
      if (video && on && video.readyState >= 2 && video.currentTime !== seen) {
        seen = video.currentTime;
        playing = true;
        texture(gl, video, {}, made);
      }
      return on;
    },
    dispose() {
      dead = true;
      close();
      if (!video) return;
      if (!video.getAttribute("src")) video.src = source;
      video.controls = true;
    },
  };
}
