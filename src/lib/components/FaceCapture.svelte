<script lang="ts">
  import { onDestroy } from "svelte";

  import { faceNewChallenge } from "#lib/api";
  import { cameraErrorMessage, captureJpeg, openCamera, stopCamera } from "#lib/camera";
  import { errorMessage } from "#lib/errors";

  let {
    onDone,
    label = "开始",
  }: {
    onDone: (challengeId: string, frames: Blob[]) => Promise<unknown>;
    label?: string;
  } = $props();

  const PROMPT: Record<string, string> = {
    center: "正对镜头",
    left: "向左转头",
    right: "向右转头",
  };
  const STEP_MS = 1500;

  let video: HTMLVideoElement;
  let stream: MediaStream | null = null;
  let phase = $state<"idle" | "capturing" | "sending">("idle");
  let steps = $state<string[]>([]);
  let current = $state(-1);
  let error = $state("");

  const sleep = (ms: number) => {
    const { promise, resolve } = Promise.withResolvers<void>();
    setTimeout(resolve, ms);
    return promise;
  };

  async function start() {
    error = "";
    phase = "capturing";
    current = -1;
    try {
      stream = await openCamera(video, "user", { width: 640, height: 480 });
    } catch (e) {
      error = cameraErrorMessage(e);
      phase = "idle";
      return;
    }
    let challenge;
    try {
      challenge = await faceNewChallenge();
    } catch (e) {
      error = errorMessage(e);
      stopCamera(stream);
      phase = "idle";
      return;
    }
    steps = challenge.steps;
    const frames: Blob[] = [];
    for (let i = 0; i < steps.length; i++) {
      current = i;
      await sleep(STEP_MS);
      frames.push(await captureJpeg(video, 640, 0.85));
    }
    stopCamera(stream);
    stream = null;
    video.srcObject = null;
    phase = "sending";
    try {
      await onDone(challenge.id, frames);
    } finally {
      phase = "idle";
      current = -1;
    }
  }

  onDestroy(() => stopCamera(stream));
</script>

<div class="face">
  <div class="frame" class:live={phase === "capturing"} hidden={phase === "idle"}>
    <video bind:this={video} muted playsinline></video>
    {#if phase === "capturing" && current >= 0}
      <p class="prompt">{PROMPT[steps[current]]}</p>
    {/if}
  </div>

  {#if phase === "capturing" && steps.length}
    <div class="progress" aria-hidden="true">
      {#each steps as step, i (step)}
        <span class:done={i < current} class:active={i === current}>
          {#if i === current}<i style:animation-duration="{STEP_MS}ms"></i>{/if}
        </span>
      {/each}
    </div>
  {:else}
    <button class="btn block lg" onclick={start} disabled={phase !== "idle"}>
      {phase === "sending" ? "正在验证…" : label}
    </button>
  {/if}

  {#if error}<p class="error">{error}</p>{/if}
</div>

<style>
  .face {
    display: flex;
    flex-direction: column;
    gap: var(--s-4);
  }

  .frame {
    position: relative;
    aspect-ratio: 3 / 4;
    width: 100%;
    max-width: 320px;
    margin: 0 auto;
    border-radius: 50% / 40%;
    overflow: hidden;
    background: #e9e7e4;
    box-shadow: 0 0 0 1px var(--hairline);
    transition: box-shadow 200ms ease;
  }

  .frame.live {
    box-shadow: 0 0 0 3px var(--primary);
  }

  video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform: scaleX(-1);
  }

  .prompt {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 12%;
    text-align: center;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.25px;
    color: #fff;
    text-shadow: 0 1px 8px rgb(0 0 0 / 0.5);
  }

  .progress {
    display: flex;
    gap: var(--s-2);
    min-height: 52px;
    align-items: center;
  }

  .progress span {
    flex: 1;
    height: 4px;
    border-radius: 2px;
    background: var(--hairline);
    overflow: hidden;
  }

  .progress span.done {
    background: var(--primary);
  }

  .progress i {
    display: block;
    height: 100%;
    background: var(--primary);
    animation: fill linear forwards;
  }

  @keyframes fill {
    from {
      width: 0;
    }
    to {
      width: 100%;
    }
  }
</style>
