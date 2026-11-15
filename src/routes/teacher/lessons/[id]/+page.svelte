<script lang="ts">
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import ConfirmButton from "#components/ConfirmButton";
  import Sheet from "#components/Sheet";
  import StatusDot from "#components/StatusDot";
  import {
    createTeacherClearOverride,
    createTeacherCloseCheckpoint,
    createTeacherEndLesson,
    createTeacherGetLesson,
    createTeacherOpenCheckpoint,
    createTeacherSetOverride,
    getTeacherGetLessonQueryKey,
    getTeacherListCoursesQueryKey,
  } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import {
    checkpointKindLabel,
    countdown,
    formatDateTime,
    formatTime,
    lessonStatusLabel,
    statusColor,
  } from "#lib/labels";
  import { useNow } from "#lib/now.svelte";

  const MINUTES = [1, 3, 5, 10, 15];
  const OVERRIDES = ["present", "late", "leave", "absent"] as const;
  const SUMMARY = ["present", "late", "leave", "absent", "pending"] as const;

  const id = $derived(Number(page.params.id));
  const queryClient = useQueryClient();
  const now = useNow();
  const lesson = createTeacherGetLesson(
    () => id,
    () => ({ query: { refetchInterval: 3000 } }),
  );

  const refresh = () =>
    queryClient.invalidateQueries({ queryKey: getTeacherGetLessonQueryKey(id) });

  const l = $derived(lesson.data);
  const open = $derived(
    l?.checkpoints.find((c) => new Date(c.closes_at).getTime() > now.value) ?? null,
  );
  const hasCheckout = $derived(l?.checkpoints.some((c) => c.kind === "checkout") ?? false);
  const counts = $derived.by(() => {
    const out: Record<string, number> = { present: 0, late: 0, leave: 0, absent: 0, pending: 0 };
    for (const r of l?.roster ?? []) out[r.status]++;
    return out;
  });

  let minutes = $state(3);
  let selectedId = $state<number | null>(null);
  const selected = $derived(l?.roster.find((r) => r.student.id === selectedId) ?? null);
  let overrideStatus = $state<(typeof OVERRIDES)[number] | "auto">("auto");
  let overrideNote = $state("");

  function openRow(studentId: number) {
    const row = l?.roster.find((r) => r.student.id === studentId);
    const current = row?.override?.status;
    overrideStatus = OVERRIDES.find((s) => s === current) ?? "auto";
    overrideNote = row?.override?.note ?? "";
    selectedId = studentId;
  }

  const openCp = createTeacherOpenCheckpoint(() => ({ mutation: { onSuccess: refresh } }));
  const closeCp = createTeacherCloseCheckpoint(() => ({ mutation: { onSuccess: refresh } }));
  const end = createTeacherEndLesson(() => ({
    mutation: {
      onSuccess: async () => {
        await queryClient.invalidateQueries({ queryKey: getTeacherListCoursesQueryKey() });
        await refresh();
      },
    },
  }));
  const close = async () => {
    selectedId = null;
    await refresh();
  };
  const setOverride = createTeacherSetOverride(() => ({ mutation: { onSuccess: close } }));
  const clearOverride = createTeacherClearOverride(() => ({ mutation: { onSuccess: close } }));

  function saveOverride() {
    if (selectedId === null) return;
    if (overrideStatus === "auto") {
      clearOverride.mutate({ lessonId: id, studentId: selectedId });
    } else {
      setOverride.mutate({
        lessonId: id,
        studentId: selectedId,
        data: { status: overrideStatus, note: overrideNote },
      });
    }
  }

  function startCheckpoint(kind: "recheck" | "checkout") {
    openCp.mutate({ lessonId: id, data: { kind, duration_s: minutes * 60 } });
  }

  const factor = (v: boolean | null | undefined) =>
    v === true ? "通过" : v === false ? "未通过" : "—";

  const actionError = $derived(openCp.error ?? closeCp.error ?? end.error);
</script>

<main class="page wide">
  {#if l}
    <div class="spread">
      <div class="head">
        <a class="small muted" href="/teacher/courses/{l.course.id}">{l.course.name}</a>
        <h1 class="num">{formatDateTime(l.started_at)}</h1>
      </div>
      {#if l.ended_at}
        <span class="muted">{formatTime(l.ended_at)} 下课</span>
      {:else}
        <ConfirmButton
          label="下课"
          confirmLabel="确认下课"
          disabled={end.isPending}
          onconfirm={() => end.mutate({ lessonId: id })}
        />
      {/if}
    </div>
    {#if actionError}<p class="error">{errorMessage(actionError)}</p>{/if}

    <div class="cols">
      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>学号</th>
              <th>姓名</th>
              {#each l.checkpoints as cp (cp.id)}
                <th
                  >{checkpointKindLabel[cp.kind]}
                  <span class="faint num">{formatTime(cp.opened_at)}</span></th
                >
              {/each}
              <th class="r">考勤</th>
            </tr>
          </thead>
          <tbody>
            {#each l.roster as row (row.student.id)}
              <tr
                class="clickable"
                class:selected={row.student.id === selectedId}
                onclick={() => openRow(row.student.id)}
              >
                <td class="num muted">{row.student.student_no}</td>
                <td>{row.student.display_name}</td>
                {#each row.checkpoints as cell (cell.checkpoint_id)}
                  <td>
                    <StatusDot status={cell.status} kind="checkpoint" />
                    {#if cell.record?.late}<span class="tag">迟到签到</span>{/if}
                  </td>
                {/each}
                <td class="r">
                  <StatusDot status={row.status} />
                  {#if row.override}<span class="faint small">（手动）</span>{/if}
                </td>
              </tr>
            {:else}
              <tr><td class="empty" colspan={l.checkpoints.length + 3}>课程里还没有学生</td></tr>
            {/each}
          </tbody>
        </table>
      </div>

      <aside>
        {#if open}
          <section class="card panel">
            <div class="spread">
              <h2>{checkpointKindLabel[open.kind]}</h2>
              <span class="timer num">{countdown(open.closes_at, now.value)}</span>
            </div>
            <a
              class="btn lg block"
              href="/teacher/checkpoints/{open.id}/screen?lesson={l.id}"
              target="_blank"
              rel="noopener">投屏</a
            >
            <button
              class="btn secondary block"
              disabled={closeCp.isPending}
              onclick={() => closeCp.mutate({ checkpointId: open.id })}>结束放映</button
            >
          </section>
        {:else if !l.ended_at && !hasCheckout}
          <section class="card panel">
            <div class="seg">
              {#each MINUTES as m (m)}
                <label><input type="radio" bind:group={minutes} value={m} />{m} 分钟</label>
              {/each}
            </div>
            <div class="row">
              <button
                class="btn secondary grow"
                disabled={openCp.isPending}
                onclick={() => startCheckpoint("recheck")}>续签</button
              >
              <button
                class="btn secondary grow"
                disabled={openCp.isPending}
                onclick={() => startCheckpoint("checkout")}>签退</button
              >
            </div>
          </section>
        {/if}

        <section class="card summary">
          {#each SUMMARY as k (k)}
            <div class="spread">
              <span class="label" style:--c={statusColor[k]}>{lessonStatusLabel[k]}</span>
              <b class="num">{counts[k]}</b>
            </div>
          {/each}
        </section>

        {#if l.pending_requests}
          <a class="card spread pending" href="/teacher/requests">
            <span>待审核申请</span>
            <b class="num">{l.pending_requests}</b>
          </a>
        {/if}
      </aside>
    </div>
  {:else if lesson.error}
    <p class="error">{errorMessage(lesson.error)}</p>
  {/if}
</main>

{#if selected && l}
  <Sheet side onclose={() => (selectedId = null)}>
    <div class="spread">
      <div>
        <h2>{selected.student.display_name}</h2>
        <p class="muted small num">{selected.student.student_no}</p>
      </div>
      <StatusDot status={selected.status} />
    </div>

    {#each selected.checkpoints as cell (cell.checkpoint_id)}
      {@const cp = l.checkpoints.find((c) => c.id === cell.checkpoint_id)}
      <div class="cp">
        <div class="spread">
          <h3>
            {cp ? checkpointKindLabel[cp.kind] : ""}
            {#if cell.record?.late}<span class="tag">迟到签到</span>{/if}
          </h3>
          <StatusDot status={cell.status} kind="checkpoint" />
        </div>
        {#if cell.record}
          {@const r = cell.record}
          <div class="cp-body">
            {#if r.face_upload_id}
              <a href="/api/files/{r.face_upload_id}" target="_blank" rel="noopener">
                <img src="/api/files/{r.face_upload_id}" alt="人脸" />
              </a>
            {/if}
            <dl>
              <dt>人脸</dt>
              <dd>{factor(r.face_ok)}</dd>
              <dt>定位</dt>
              <dd>
                {factor(r.location_ok)}
                {#if r.distance_m != null}
                  <span class="faint num sub">{Math.round(r.distance_m)} 米</span>
                {/if}
              </dd>
            </dl>
          </div>
        {/if}
      </div>
    {/each}

    <div class="field">
      <span>考勤结果</span>
      <div class="seg">
        {#each OVERRIDES as s (s)}
          <label
            ><input type="radio" bind:group={overrideStatus} value={s} />{lessonStatusLabel[
              s
            ]}</label
          >
        {/each}
        <label><input type="radio" bind:group={overrideStatus} value="auto" />自动</label>
      </div>
    </div>
    {#if overrideStatus !== "auto"}
      <input class="input" bind:value={overrideNote} placeholder="备注" maxlength="200" />
    {/if}
    {#if setOverride.error || clearOverride.error}
      <p class="error">{errorMessage(setOverride.error ?? clearOverride.error)}</p>
    {/if}
    <button
      class="btn block"
      disabled={setOverride.isPending || clearOverride.isPending}
      onclick={saveOverride}>保存</button
    >
  </Sheet>
{/if}

<style>
  .head {
    display: flex;
    flex-direction: column;
    gap: var(--s-1);
  }

  .head h1 {
    font-size: 32px;
    letter-spacing: -0.8px;
  }

  .panel {
    display: flex;
    flex-direction: column;
    gap: var(--s-3);
    padding: var(--s-5);
  }

  .timer {
    font-size: 40px;
    font-weight: 700;
    letter-spacing: -1px;
    line-height: 1;
  }

  .grow {
    flex: 1;
  }

  .summary {
    display: flex;
    flex-direction: column;
    gap: var(--s-2);
    padding: var(--s-4) var(--s-5);
  }

  .summary .label {
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--ink-secondary);
  }

  .summary .label::before {
    content: "";
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--c);
  }

  .summary b {
    font-size: 18px;
  }

  .pending {
    color: var(--ink);
    padding: var(--s-4) var(--s-5);
  }

  .pending b {
    color: var(--primary);
  }

  .tag {
    margin-left: 6px;
    font-size: 12px;
    font-weight: 600;
    color: var(--late);
  }

  .cp {
    display: flex;
    flex-direction: column;
    gap: var(--s-2);
    padding-bottom: var(--s-3);
    border-bottom: 1px solid var(--hairline);
  }

  .cp-body {
    display: flex;
    gap: var(--s-4);
    align-items: center;
  }

  .cp-body img {
    width: 88px;
    height: 88px;
    object-fit: cover;
    border-radius: var(--r-md);
  }

  dl {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 4px 12px;
    margin: 0;
    font-size: 15px;
  }

  dt {
    color: var(--ink-muted);
  }

  dd {
    margin: 0;
  }
</style>
