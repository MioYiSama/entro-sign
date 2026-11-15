<script lang="ts">
  import { page } from "$app/state";
  import { renderSVG } from "uqr";

  import { createTeacherGetLesson, type QrOut, teacherCheckpointQr } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";
  import { checkpointKindLabel, countdown } from "#lib/labels";
  import { useNow } from "#lib/now.svelte";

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

  const svg = $derived(qr ? renderSVG(qr.token, { ecc: "M", border: 2 }) : "");
</script>

<svelte:head><title>投屏 · 熵签</title></svelte:head>

<main>
  {#if ended}
    <p class="ended">已结束</p>
  {:else if qr}
    <div class="qr">{@html svg}</div>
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

  .qr {
    width: min(80vh, 80vw);
    height: min(80vh, 80vw);
  }

  .qr :global(svg) {
    width: 100%;
    height: 100%;
    display: block;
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
