export async function openCamera(
  video: HTMLVideoElement,
  facing: "user" | "environment",
  ideal: { width: number; height: number },
): Promise<MediaStream> {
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

/** Grab the raw (never mirrored) frame, scaled so its longest side is at most `maxSide`. */
export function captureJpeg(
  video: HTMLVideoElement,
  maxSide: number,
  quality: number,
): Promise<Blob> {
  const { videoWidth: w, videoHeight: h } = video;
  const scale = Math.min(1, maxSide / Math.max(w, h));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(w * scale);
  canvas.height = Math.round(h * scale);
  canvas.getContext("2d")!.drawImage(video, 0, 0, canvas.width, canvas.height);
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

export function cameraErrorMessage(err: unknown): string {
  if (err instanceof DOMException && err.name === "NotAllowedError") return "没有摄像头权限";
  if (err instanceof DOMException && err.name === "NotFoundError") return "没有找到摄像头";
  return "无法打开摄像头";
}
