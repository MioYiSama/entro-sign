<script lang="ts">
  import { goto } from "$app/navigation";
  import { useQueryClient } from "@tanstack/svelte-query";

  import {
    type ActiveLesson,
    createAuthMe,
    createStudentJoinCourse,
    createStudentLateJoin,
    createStudentListCourses,
    getStudentListCoursesQueryKey,
    type RecordOut,
  } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import { checkpointKindLabel, countdown } from "#lib/labels";
  import { useNow } from "#lib/now.svelte";

  const queryClient = useQueryClient();
  const now = useNow();
  const me = createAuthMe();
  const courses = createStudentListCourses(() => ({ query: { refetchInterval: 5000 } }));
  const enrolled = $derived(me.data?.face_enrolled ?? false);

  let code = $state("");
  const join = createStudentJoinCourse(() => ({
    mutation: {
      onSuccess: async () => {
        code = "";
        await queryClient.invalidateQueries({ queryKey: getStudentListCoursesQueryKey() });
      },
    },
  }));
  const lateJoin = createStudentLateJoin(() => ({
    mutation: { onSuccess: (record) => goto(`/student/records/${record.id}`) },
  }));

  /** Records the student can still act on: a factor left open before the deadline. */
  const unfinished = (records: RecordOut[]) =>
    records.filter(
      (r) =>
        (r.face_ok === null || r.location_ok === null) &&
        new Date(r.deadline).getTime() > now.value,
    );

  const scannedOpen = (a: ActiveLesson) =>
    a.open_checkpoint !== null && a.records.some((r) => r.checkpoint.id === a.open_checkpoint?.id);

  const active = $derived((courses.data ?? []).filter((c) => c.active));

  function submit(e: SubmitEvent) {
    e.preventDefault();
    join.mutate({ data: { invite_code: code.trim() } });
  }
</script>

<main class="page">
  {#if me.data && !enrolled}
    <a class="btn block lg" href="/student/face">录入人脸</a>
  {/if}

  {#each active as course (course.id)}
    {@const a = course.active!}
    {@const todo = unfinished(a.records)}
    <section class="card now">
      <div class="spread">
        <h2>{course.name}</h2>
        {#if a.on_leave}
          <span class="kind leave">已请假</span>
        {:else if a.open_checkpoint}
          <span class="kind">
            {checkpointKindLabel[a.open_checkpoint.kind]}
            <span class="num">{countdown(a.open_checkpoint.closes_at, now.value)}</span>
          </span>
        {:else if a.late_until}
          <span class="kind late">
            迟到 <span class="num">{countdown(a.late_until, now.value)}</span>
          </span>
        {/if}
      </div>
      {#each todo as r (r.id)}
        <a class="btn block lg" href="/student/records/{r.id}">
          继续{checkpointKindLabel[r.checkpoint.kind]}
        </a>
      {/each}
      {#if a.on_leave}
        <!-- Leave covers the whole day: nothing to check in. -->
      {:else if a.open_checkpoint && !scannedOpen(a)}
        {#if enrolled}
          <a class="btn block lg" href="/student/scan">扫码</a>
        {:else}
          <button class="btn block lg" disabled>扫码</button>
        {/if}
      {:else if a.late_checkpoint_id}
        <button
          class="btn block lg"
          disabled={!enrolled || lateJoin.isPending}
          onclick={() => lateJoin.mutate({ checkpointId: a.late_checkpoint_id! })}
        >
          迟到签到
        </button>
      {/if}
      {#if lateJoin.error}<p class="error">{errorMessage(lateJoin.error)}</p>{/if}
    </section>
  {/each}

  <section class="stack">
    <h2>我的课程</h2>
    {#if courses.data}
      {#if courses.data.length}
        <div class="list">
          {#each courses.data as course (course.id)}
            <a class="list-row" href="/student/courses/{course.id}">
              <div class="grow">
                <h3>{course.name}</h3>
                <p class="small muted">{course.teacher_name}</p>
              </div>
              {#if course.active}<span class="dot" aria-label="上课中"></span>{/if}
            </a>
          {/each}
        </div>
      {:else}
        <p class="empty">还没有加入课程</p>
      {/if}
    {:else if courses.error}
      <p class="error">{errorMessage(courses.error)}</p>
    {/if}

    <form class="row" onsubmit={submit}>
      <input
        class="input code"
        bind:value={code}
        placeholder="邀请码"
        maxlength="8"
        autocapitalize="characters"
        autocomplete="off"
        required
      />
      <button class="btn" disabled={join.isPending || !code.trim()}>加入</button>
    </form>
    {#if join.error}<p class="error">{errorMessage(join.error)}</p>{/if}
  </section>
</main>

<style>
  .now {
    display: flex;
    flex-direction: column;
    gap: var(--s-3);
    padding: var(--s-5) var(--s-4) var(--s-4);
  }

  .kind {
    font-size: 15px;
    font-weight: 600;
    color: var(--primary);
    white-space: nowrap;
  }

  .kind.late {
    color: var(--late);
  }

  .kind.leave {
    color: var(--leave);
  }

  .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--primary);
  }

  .code {
    text-transform: uppercase;
    letter-spacing: 2px;
  }
</style>
