<script lang="ts">
  import { goto } from "$app/navigation";
  import { onMount } from "svelte";

  import { studentScan } from "#lib/api";
  import {
    cameraErrorMessage,
    captureJpeg,
    DIGITAL_ZOOM,
    lensZoom,
    openCamera,
    stopCamera,
    type LensZoom,
    type ZoomRange,
  } from "#lib/camera";
  import { errorMessage } from "#lib/errors";

  // Upload exactly what the viewfinder shows.
  const VIEWFINDER = 3 / 4;

  let video: HTMLVideoElement;
  let stream: MediaStream | null = null;
  let lens = $state.raw<LensZoom | null>(null);
  let range = $state.raw<ZoomRange>(DIGITAL_ZOOM);
  let zoom = $state(1);
  // Without lens zoom the preview is scaled up and the capture cropped to match.
  let crop = $derived(lens ? 1 : zoom);
  let ready = $state(false);
  let busy = $state(false);
  let error = $state("");

  onMount(() => {
    let disposed = false;
    // The server measures fine detail around the QR, so take all the pixels the camera has.
    openCamera(video, "environment", { width: 3840, height: 2160 }, { zoom: true }).then(
      (s) => {
        if (disposed) return stopCamera(s);
        stream = s;
        lens = lensZoom(s);
        if (lens) {
          range = lens;
          zoom = lens.initial;
        }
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
      const image = await captureJpeg(video, 1920, 0.92, VIEWFINDER, crop);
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
    <video bind:this={video} muted playsinline style:transform={crop > 1 ? `scale(${crop})` : null}
    ></video>
    <span class="corner"></span>
    {#if ready}
      <div class="zoom">
        <input
          type="range"
          aria-label="缩放"
          min={range.min}
          max={range.max}
          step={range.step}
          value={zoom}
          oninput={(e) => {
            zoom = e.currentTarget.valueAsNumber;
            lens?.set(zoom);
          }}
        />
        <output>{zoom.toFixed(1)}×</output>
      </div>
    {/if}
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

  .zoom {
    position: absolute;
    inset-inline: var(--s-4);
    bottom: var(--s-3);
    display: flex;
    align-items: center;
    gap: var(--s-3);
  }

  .zoom input {
    flex: 1;
    height: 44px;
    margin: 0;
    appearance: none;
    background: transparent;
    cursor: pointer;
  }

  .zoom input::-webkit-slider-runnable-track {
    height: 4px;
    border-radius: var(--r-full);
    background: rgb(255 255 255 / 0.4);
  }

  .zoom input::-moz-range-track {
    height: 4px;
    border-radius: var(--r-full);
    background: rgb(255 255 255 / 0.4);
  }

  .zoom input::-webkit-slider-thumb {
    appearance: none;
    width: 24px;
    height: 24px;
    margin-top: -10px;
    border-radius: 50%;
    border: none;
    background: #fff;
    box-shadow: 0 1px 4px rgb(0 0 0 / 0.3);
  }

  .zoom input::-moz-range-thumb {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    border: none;
    background: #fff;
    box-shadow: 0 1px 4px rgb(0 0 0 / 0.3);
  }

  .zoom output {
    min-width: 5ch;
    padding: 2px var(--s-2);
    border-radius: var(--r-full);
    background: rgb(0 0 0 / 0.45);
    color: #fff;
    font-size: 14px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    text-align: center;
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
