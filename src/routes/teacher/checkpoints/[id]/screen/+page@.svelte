<script lang="ts">
  import { page } from "$app/state";
  import { onMount } from "svelte";

  import { createTeacherGetLesson, type QrOut, teacherCheckpointQr } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";
  import { checkpointKindLabel, countdown } from "#lib/labels";
  import { useNow } from "#lib/now.svelte";
  import { createSeal, FRAME_MS, FRAMES, GRID } from "#lib/seal";

  const id = $derived(Number(page.params.id));
  const lessonId = $derived(Number(page.url.searchParams.get("lesson")));
  const now = useNow(250);
  const lesson = createTeacherGetLesson(
    () => lessonId,
    () => ({ query: { enabled: lessonId > 0 } }),
  );
  const kind = $derived(lesson.data?.checkpoints.find((c) => c.id === id)?.kind);

  let qr = $state<QrOut | null>(null);
  let ended = $state(false);
  let error = $state("");

  // Self-scheduling poll: each response says how long the current slot lives.
  $effect(() => {
    const checkpointId = id;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let stopped = false;
    const tick = async () => {
      try {
        qr = await teacherCheckpointQr(checkpointId);
        error = "";
        if (!stopped) timer = setTimeout(tick, Math.max(qr.refresh_in_ms, 200));
      } catch (e) {
        if (errorStatus(e) === 409) {
          ended = true;
          return;
        }
        error = errorMessage(e);
        if (!stopped) timer = setTimeout(tick, 2000);
      }
    };
    void tick();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  });

  // Whole device pixels per cell: a fractional scale would smear the cells into each other.
  let side = $state(0);
  const fit = () => {
    const ratio = window.devicePixelRatio;
    const room = Math.min(window.innerHeight * 0.88, window.innerWidth * 0.92) * ratio;
    side = (Math.max(1, Math.floor(room / GRID)) * GRID) / ratio;
  };
  onMount(fit);

  // Repaint the noise field 30 times a second; every slot brings a new token and seed.
  let canvas = $state<HTMLCanvasElement>();
  $effect(() => {
    if (!qr || !canvas) return;
    const cells = createSeal(qr.token, qr.seed);
    const context = canvas.getContext("2d")!;
    const image = context.createImageData(GRID, GRID);
    const pixels = new Uint32Array(image.data.buffer);
    const start = performance.now();
    let shown = -1;
    let request = requestAnimationFrame(function draw(time) {
      const frame = Math.max(0, Math.floor((time - start) / FRAME_MS)) % FRAMES;
      if (frame !== shown) {
        shown = frame;
        const greys = cells(frame);
        for (let i = 0; i < greys.length; i++) pixels[i] = 0xff000000 | (greys[i] * 0x010101);
        context.putImageData(image, 0, 0);
      }
      request = requestAnimationFrame(draw);
    });
    return () => cancelAnimationFrame(request);
  });
</script>

<svelte:window onresize={fit} />

<svelte:head><title>投屏 · 熵签</title></svelte:head>

<main>
  {#if ended}
    <p class="ended">已结束</p>
  {:else if qr}
    <canvas bind:this={canvas} width={GRID} height={GRID} style:width="{side}px"></canvas>
    <p class="meta">
      {#if lesson.data}<span>{lesson.data.course.name}</span>{/if}
      {#if kind}<span>{checkpointKindLabel[kind]}</span>{/if}
      <span class="num timer">{countdown(qr.closes_at, now.value)}</span>
    </p>
  {/if}
  {#if error}<p class="error">{error}</p>{/if}
</main>

<style>
  :global(body) {
    background: #fff;
  }

  main {
    min-height: 100dvh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: var(--s-5);
  }

  canvas {
    aspect-ratio: 1;
    image-rendering: pixelated;
  }

  .meta {
    display: flex;
    align-items: baseline;
    gap: 0.8em;
    font-size: clamp(20px, 3.5vh, 40px);
    font-weight: 600;
    color: var(--ink-secondary);
  }

  .timer {
    font-weight: 700;
    color: var(--ink);
    letter-spacing: -0.5px;
  }

  .ended {
    font-size: 40px;
    font-weight: 700;
    color: var(--ink-muted);
  }
</style>
