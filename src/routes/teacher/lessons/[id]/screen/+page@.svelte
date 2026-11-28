<script lang="ts">
  import { page } from "$app/state";
  import { onMount } from "svelte";

  import { createTeacherGetLesson, type QrOut, teacherCheckpointQr } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";
  import { checkpointKindLabel, countdown } from "#lib/labels";
  import { useNow } from "#lib/now.svelte";
  import { createSeal, FRAME_MS, FRAMES, GRID } from "#lib/seal";

  const lessonId = $derived(Number(page.params.id));
  const now = useNow(250);
  const lesson = createTeacherGetLesson(
    () => lessonId,
    () => ({ query: { refetchInterval: 3000 } }),
  );
  const l = $derived(lesson.data);
  // At most one checkpoint is open at a time; same rule as the lesson page.
  const open = $derived(
    l && !l.ended_at
      ? (l.checkpoints.find((c) => new Date(c.closes_at).getTime() > now.value) ?? null)
      : null,
  );
  const openId = $derived(open?.id ?? null);

  let qr = $state<QrOut | null>(null);
  let error = $state("");

  // Self-scheduling poll for whichever checkpoint is open; each response says how long the slot lives.
  $effect(() => {
    const checkpointId = openId;
    qr = null;
    if (checkpointId === null) return;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let stopped = false;
    const tick = async () => {
      try {
        const next = await teacherCheckpointQr(checkpointId);
        if (stopped) return;
        qr = next;
        error = "";
        timer = setTimeout(tick, Math.max(next.refresh_in_ms, 200));
      } catch (e) {
        if (stopped) return;
        if (errorStatus(e) === 409) {
          // Closed early from the lesson page: drop the code and let the lesson poll catch up.
          qr = null;
          void lesson.refetch();
          return;
        }
        error = errorMessage(e);
        timer = setTimeout(tick, 2000);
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
  {#if l?.ended_at}
    <p class="ended">已下课</p>
  {:else if qr && open}
    <canvas bind:this={canvas} width={GRID} height={GRID} style:width="{side}px"></canvas>
    <p class="meta">
      <span>{l?.course.name}</span>
      <span>{checkpointKindLabel[open.kind]}</span>
      <span class="num timer">{countdown(qr.closes_at, now.value)}</span>
    </p>
  {:else if l}
    <p class="ended">{l.course.name}</p>
  {/if}
  {#if error || lesson.error}<p class="error">{error || errorMessage(lesson.error)}</p>{/if}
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
