/**
 * Khung vẽ riêng, chứa ánh sáng tuyến tính và khử răng cưa bốn mẫu. Kính, mép lá, mép vật pha với nhau ở đây thì ra đúng như ngoài đời;
 * pha thẳng trên canvas thì chỗ trong suốt bị sẫm. Vẽ xong lấy lại thành một tấm hình có đủ các cỡ nhỏ dần, để lượt cuối làm quầng đèn, làm mờ mép.
 */
export function frame(gl: WebGL2RenderingContext) {
  const inside = gl.createFramebuffer(), outside = gl.createFramebuffer(), ink = gl.createRenderbuffer(), depth = gl.createRenderbuffer();
  const samples = Math.min(4, gl.getParameter(gl.MAX_SAMPLES) as number);
  let made: WebGLTexture | null = null, width = 0, height = 0;

  const fit = () => {
    gl.bindFramebuffer(gl.FRAMEBUFFER, inside);
    for (const [part, format, place] of [[ink, gl.SRGB8_ALPHA8, gl.COLOR_ATTACHMENT0], [depth, gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]] as const) {
      gl.bindRenderbuffer(gl.RENDERBUFFER, part);
      gl.renderbufferStorageMultisample(gl.RENDERBUFFER, samples, format, width, height);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, place, gl.RENDERBUFFER, part);
    }
    if (made) gl.deleteTexture(made);
    made = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, made);
    gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(width, height))) + 1, gl.SRGB8_ALPHA8, width, height);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER, outside);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, made, 0);
  };

  return {
    /** Bắt đầu vẽ vào khung. */
    begin(w: number, h: number) {
      if (w !== width || h !== height) {
        width = w;
        height = h;
        fit();
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, inside);
      gl.viewport(0, 0, width, height);
    },
    /** Vẽ xong: trả nét vẽ về canvas và đưa lại tấm hình. */
    end(): WebGLTexture | null {
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, inside);
      gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, outside);
      gl.blitFramebuffer(0, 0, width, height, 0, 0, width, height, gl.COLOR_BUFFER_BIT, gl.NEAREST);
      gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, made);
      gl.generateMipmap(gl.TEXTURE_2D);
      return made;
    },
  };
}
