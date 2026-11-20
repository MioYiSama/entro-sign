export async function openCamera(
  video: HTMLVideoElement,
  facing: "user" | "environment",
  ideal: { width: number; height: number },
  { zoom = false } = {},
): Promise<MediaStream> {
  // Browsers hide `mediaDevices` entirely outside a secure context (e.g. http://<LAN IP>).
  if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
    throw new DOMException("insecure context", "SecurityError");
  }
  const constraints: MediaTrackConstraints = {
    facingMode: facing,
    width: { ideal: ideal.width },
    height: { ideal: ideal.height },
  };
  // Chrome only exposes lens zoom once it has been asked for (the PTZ permission);
  // `zoom` is missing from the DOM typings.
  if (zoom) Object.assign(constraints, { zoom: true });
  const stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: constraints });
  video.muted = true;
  video.playsInline = true;
  video.srcObject = stream;
  await video.play();
  return stream;
}

/**
 * Grab the raw (never mirrored) frame, scaled so its longest side is at most `maxSide`.
 * With `aspect` (width / height) only the centre crop of that shape is kept, which is what
 * an `object-fit: cover` preview of the same shape shows. `crop` > 1 keeps only the centre
 * `1 / crop` of that, matching a preview scaled by `crop` around its centre.
 */
export function captureJpeg(
  video: HTMLVideoElement,
  maxSide: number,
  quality: number,
  aspect?: number,
  crop = 1,
): Promise<Blob> {
  const { videoWidth, videoHeight } = video;
  const w = (aspect ? Math.min(videoWidth, videoHeight * aspect) : videoWidth) / crop;
  const h = (aspect ? Math.min(videoHeight, videoWidth / aspect) : videoHeight) / crop;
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

export interface ZoomRange {
  min: number;
  max: number;
  step: number;
}

/** Crop-based zoom for cameras whose browser exposes no lens zoom (e.g. iOS Safari). */
export const DIGITAL_ZOOM: ZoomRange = { min: 1, max: 3, step: 0.1 };

export interface LensZoom extends ZoomRange {
  initial: number;
  /** Request a zoom level; calls made while one is in flight collapse into the latest. */
  set(value: number): void;
}

/** The camera's own zoom, when the browser exposes it on the track. */
export function lensZoom(stream: MediaStream): LensZoom | null {
  const [track] = stream.getVideoTracks();
  // `zoom` is an Image Capture extension missing from the DOM typings, hence the `in` checks.
  const capabilities = track?.getCapabilities?.();
  if (!capabilities || !("zoom" in capabilities)) return null;
  const range = capabilities.zoom as ZoomRange;
  if (range.max <= range.min) return null;
  const settings = track.getSettings();
  const initial =
    "zoom" in settings && typeof settings.zoom === "number" ? settings.zoom : range.min;
  let pending: number | null = null;
  let applying = false;
  async function flush() {
    applying = true;
    while (pending !== null) {
      const zoom = pending;
      pending = null;
      await track
        .applyConstraints({ advanced: [{ zoom } as MediaTrackConstraintSet] })
        .catch(console.error);
    }
    applying = false;
  }
  return {
    min: range.min,
    max: range.max,
    step: range.step || 0.1,
    initial,
    set(value) {
      pending = value;
      if (!applying) void flush();
    },
  };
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
