<script lang="ts">
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import FaceCapture from "#components/FaceCapture";
  import StatusDot from "#components/StatusDot";
  import {
    createStudentGetRecord,
    getStudentGetRecordQueryKey,
    type RecordOut,
    studentAppeal,
    studentVerifyFace,
    studentVerifyLocation,
    uploadImage,
  } from "#lib/api";
  import { INSECURE_MESSAGE } from "#lib/camera";
  import { errorMessage } from "#lib/errors";
  import { checkpointKindLabel, countdown, requestStatusLabel } from "#lib/labels";
  import { useNow } from "#lib/now.svelte";

  const MAX_ATTEMPTS = 3;

  const id = $derived(Number(page.params.id));
  const queryClient = useQueryClient();
  const now = useNow();
  const record = createStudentGetRecord(() => id);
  const r = $derived(record.data);

  const expired = $derived(r ? new Date(r.deadline).getTime() <= now.value : false);
  const factorsDone = $derived(r ? r.face_ok !== null && r.location_ok !== null : false);

  let faceMessage = $state("");
  let locMessage = $state("");
  let locating = $state(false);

  const put = (next: RecordOut) => queryClient.setQueryData(getStudentGetRecordQueryKey(id), next);

  async function verifyFace(challengeId: string, frames: Blob[]) {
    faceMessage = "";
    try {
      const res = await studentVerifyFace(id, { challenge_id: challengeId, frames });
      put(res.record);
      faceMessage = res.ok ? "" : (res.message ?? "");
    } catch (e) {
      faceMessage = errorMessage(e);
    }
  }

  function verifyLocation() {
    locMessage = "";
    if (!window.isSecureContext) {
      locMessage = INSECURE_MESSAGE;
      return;
    }
    if (!navigator.geolocation) {
      locMessage = "这台设备不能定位";
      return;
    }
    locating = true;
    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        try {
          const res = await studentVerifyLocation(id, {
            lat: coords.latitude,
            lng: coords.longitude,
            accuracy: coords.accuracy,
          });
          put(res.record);
          locMessage = res.ok ? "" : (res.message ?? "");
        } catch (e) {
          locMessage = errorMessage(e);
        } finally {
          locating = false;
        }
      },
      (err) => {
        locating = false;
        locMessage = err.code === err.PERMISSION_DENIED ? "没有定位权限" : "定位失败，请重试";
      },
      { enableHighAccuracy: true, timeout: 15000 },
    );
  }

  // Exactly one factor failed on a normal record → that factor can be appealed.
  const appealKind = $derived.by((): "face" | "location" | null => {
    if (!r || r.late) return null;
    if (r.face_ok === false && r.location_ok === true) return "face";
    if (r.location_ok === false && r.face_ok === true) return "location";
    return null;
  });
  const appeal = $derived(r?.requests.find((q) => q.kind === appealKind) ?? null);
  const lateRequest = $derived(r?.requests.find((q) => q.kind === "late") ?? null);

  let reason = $state("");
  let file = $state<File | null>(null);
  let sending = $state(false);
  let appealError = $state("");

  async function submitAppeal(e: SubmitEvent) {
    e.preventDefault();
    if (!appealKind) return;
    sending = true;
    appealError = "";
    try {
      const upload = file ? await uploadImage({ file }) : null;
      await studentAppeal(id, { kind: appealKind, reason: reason.trim(), upload_id: upload?.id });
      await queryClient.invalidateQueries({ queryKey: getStudentGetRecordQueryKey(id) });
    } catch (err) {
      appealError = errorMessage(err);
    } finally {
      sending = false;
    }
  }

  const left = (attempts: number) => MAX_ATTEMPTS - attempts;
</script>

<main class="page">
  {#if r}
    <header class="spread">
      <div>
        <p class="small muted">{r.course_name}</p>
        <h1>
          {checkpointKindLabel[r.checkpoint.kind]}{#if r.late}<span class="late">迟到</span>{/if}
        </h1>
      </div>
      <StatusDot status={r.status} kind="checkpoint" />
    </header>

    {#if !factorsDone && !expired}
      <p class="deadline num">{countdown(r.deadline, now.value)}</p>
    {/if}

    <section class="card step">
      <div class="spread">
        <h2>人脸</h2>
        {#if r.face_ok === true}
          <span class="ok">通过</span>
        {:else if r.face_ok === false}
          <span class="bad">未通过</span>
        {:else if expired}
          <span class="bad">已超时</span>
        {:else if r.face_attempts}
          <span class="small muted num">还剩 {left(r.face_attempts)} 次</span>
        {/if}
      </div>
      {#if r.face_ok === null && !expired}
        <FaceCapture onDone={verifyFace} label={r.face_attempts ? "再试一次" : "开始"} />
      {/if}
      {#if faceMessage}<p class="error">{faceMessage}</p>{/if}
    </section>

    <section class="card step">
      <div class="spread">
        <h2>定位</h2>
        {#if r.location_ok === true}
          <span class="ok">通过</span>
        {:else if r.location_ok === false}
          <span class="bad">未通过</span>
        {:else if expired}
          <span class="bad">已超时</span>
        {:else if r.location_attempts}
          <span class="small muted num">还剩 {left(r.location_attempts)} 次</span>
        {/if}
      </div>
      {#if r.location_ok === null && !expired}
        <button class="btn block lg" disabled={locating} onclick={verifyLocation}>
          {locating ? "正在定位…" : r.location_attempts ? "再试一次" : "定位"}
        </button>
      {/if}
      {#if locMessage}<p class="error">{locMessage}</p>{/if}
    </section>

    {#if r.late && factorsDone}
      <section class="card spread">
        <h2>迟到审核</h2>
        <span class="muted">{lateRequest ? requestStatusLabel[lateRequest.status] : "—"}</span>
      </section>
    {/if}

    {#if appealKind}
      {#if appeal}
        <section class="card spread">
          <h2>{appealKind === "face" ? "人脸" : "定位"}申请</h2>
          <span class="muted">{requestStatusLabel[appeal.status]}</span>
        </section>
      {:else}
        <form class="card stack" onsubmit={submitAppeal}>
          <h2>{appealKind === "face" ? "人脸" : "定位"}申请</h2>
          <textarea class="input" bind:value={reason} placeholder="理由" maxlength="500" required
          ></textarea>
          <label class="file">
            <input
              type="file"
              accept="image/*"
              onchange={(e) => (file = e.currentTarget.files?.[0] ?? null)}
            />
            <span class="btn secondary block">{file ? file.name : "附图片"}</span>
          </label>
          {#if appealError}<p class="error">{appealError}</p>{/if}
          <button class="btn block lg" disabled={sending || !reason.trim()}>提交</button>
        </form>
      {/if}
    {/if}

    <a class="btn secondary block" href="/student">返回</a>
  {:else if record.error}
    <p class="error">{errorMessage(record.error)}</p>
  {/if}
</main>

<style>
  .late {
    margin-left: var(--s-2);
    font-size: 16px;
    font-weight: 600;
    color: var(--late);
    vertical-align: middle;
  }

  .deadline {
    font-size: 40px;
    font-weight: 700;
    letter-spacing: -1px;
    line-height: 1;
    text-align: center;
  }

  .step {
    display: flex;
    flex-direction: column;
    gap: var(--s-4);
    padding: var(--s-5) var(--s-4);
  }

  .ok {
    color: var(--present);
    font-weight: 600;
  }

  .bad {
    color: var(--absent);
    font-weight: 600;
  }

  .file input {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
  }

  .file span {
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .file:has(input:focus-visible) span {
    outline: 2px solid var(--primary);
    outline-offset: 2px;
  }
</style>
