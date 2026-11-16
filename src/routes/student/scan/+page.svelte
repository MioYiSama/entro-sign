<script lang="ts">
  import { goto } from "$app/navigation";
  import { onMount } from "svelte";

  import { studentScan } from "#lib/api";
  import { cameraErrorMessage, captureJpeg, openCamera, stopCamera } from "#lib/camera";
  import { errorMessage } from "#lib/errors";

  // Upload exactly what the viewfinder shows.
  const VIEWFINDER = 3 / 4;

  let video: HTMLVideoElement;
  let stream: MediaStream | null = null;
  let ready = $state(false);
  let busy = $state(false);
  let error = $state("");

  onMount(() => {
    let disposed = false;
    // The server measures fine detail around the QR, so take all the pixels the camera has.
    openCamera(video, "environment", { width: 3840, height: 2160 }).then(
      (s) => {
        if (disposed) return stopCamera(s);
        stream = s;
        ready = true;
      },
      (e: unknown) => (error = cameraErrorMessage(e)),
    );
    return () => {
      disposed = true;
      stopCamera(stream);
    };
  });

  async function shoot() {
    busy = true;
    error = "";
    try {
      const image = await captureJpeg(video, 1920, 0.92, VIEWFINDER);
      const record = await studentScan({ image });
      await goto(`/student/records/${record.id}`, { replace: true });
    } catch (e) {
      error = errorMessage(e);
    } finally {
      busy = false;
    }
  }
</script>

<main class="page">
  <div class="viewfinder" style:aspect-ratio={VIEWFINDER}>
    <video bind:this={video} muted playsinline></video>
    <span class="corner"></span>
  </div>
  {#if error}<p class="error">{error}</p>{/if}
  <button class="shutter" aria-label="拍照" disabled={!ready || busy} onclick={shoot}></button>
</main>

<style>
  .viewfinder {
    position: relative;
    border-radius: var(--r-xl);
    overflow: hidden;
    background: #1d1c1b;
  }

  video {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .corner {
    position: absolute;
    inset: 18%;
    border: 2px solid rgb(255 255 255 / 0.7);
    border-radius: var(--r-lg);
    pointer-events: none;
  }

  .shutter {
    align-self: center;
    width: 72px;
    height: 72px;
    border-radius: 50%;
    border: 4px solid var(--surface);
    background: var(--primary);
    box-shadow:
      0 0 0 1px var(--hairline),
      var(--shadow-1);
    cursor: pointer;
    transition: transform 120ms ease;
  }

  .shutter:active {
    transform: scale(0.92);
    background: var(--primary-active);
  }

  .shutter:disabled {
    opacity: 0.4;
  }
</style>
