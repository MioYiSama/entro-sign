export async function openCamera(
  video: HTMLVideoElement,
  facing: "user" | "environment",
  ideal: { width: number; height: number },
): Promise<MediaStream> {
  // Browsers hide `mediaDevices` entirely outside a secure context (e.g. http://<LAN IP>).
  if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
    throw new DOMException("insecure context", "SecurityError");
  }
  const stream = await navigator.mediaDevices.getUserMedia({
    audio: false,
    video: {
      facingMode: facing,
      width: { ideal: ideal.width },
      height: { ideal: ideal.height },
    },
  });
  video.muted = true;
  video.playsInline = true;
  video.srcObject = stream;
  await video.play();
  return stream;
}

/**
 * Grab the raw (never mirrored) frame, scaled so its longest side is at most `maxSide`.
 * With `aspect` (width / height) only the centre crop of that shape is kept, which is what
 * an `object-fit: cover` preview of the same shape shows.
 */
export function captureJpeg(
  video: HTMLVideoElement,
  maxSide: number,
  quality: number,
  aspect?: number,
): Promise<Blob> {
  const { videoWidth, videoHeight } = video;
  const w = aspect ? Math.min(videoWidth, videoHeight * aspect) : videoWidth;
  const h = aspect ? Math.min(videoHeight, videoWidth / aspect) : videoHeight;
  const scale = Math.min(1, maxSide / Math.max(w, h));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(w * scale);
  canvas.height = Math.round(h * scale);
  const x = (videoWidth - w) / 2;
  const y = (videoHeight - h) / 2;
  canvas.getContext("2d")!.drawImage(video, x, y, w, h, 0, 0, canvas.width, canvas.height);
  const { promise, resolve, reject } = Promise.withResolvers<Blob>();
  canvas.toBlob(
    (blob) => (blob ? resolve(blob) : reject(new Error("capture failed"))),
    "image/jpeg",
    quality,
  );
  return promise;
}

export function stopCamera(stream: MediaStream | null | undefined): void {
  stream?.getTracks().forEach((t) => t.stop());
}

export const INSECURE_MESSAGE = "请用 HTTPS 地址打开";

const CAMERA_ERRORS: Record<string, string> = {
  SecurityError: INSECURE_MESSAGE,
  NotAllowedError: "没有摄像头权限",
  NotFoundError: "没有找到摄像头",
  NotReadableError: "摄像头被其他程序占用",
};

export function cameraErrorMessage(err: unknown): string {
  return (err instanceof DOMException && CAMERA_ERRORS[err.name]) || "无法打开摄像头";
}
