<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import ConfirmButton from "#components/ConfirmButton";
  import {
    createTeacherDeleteCourse,
    createTeacherGetCourse,
    createTeacherRemoveStudent,
    createTeacherRenameCourse,
    createTeacherResetFace,
    createTeacherResetInvite,
    getTeacherGetCourseQueryKey,
    getTeacherListCoursesQueryKey,
  } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import { formatDateTime, lessonStatusLabel, statusColor } from "#lib/labels";

  const STATS = ["present", "late", "leave", "absent"] as const;

  const id = $derived(Number(page.params.id));
  const queryClient = useQueryClient();
  const course = createTeacherGetCourse(() => id);

  const inviteLink = $derived(
    course.data ? `${location.origin}/join/${course.data.invite_code}` : "",
  );
  let copied = $state(false);
  let renaming = $state<string | null>(null);

  const refresh = () =>
    queryClient.invalidateQueries({ queryKey: getTeacherGetCourseQueryKey(id) });
  const opts = () => ({ mutation: { onSuccess: refresh } });

  const resetInvite = createTeacherResetInvite(opts);
  const resetFace = createTeacherResetFace(opts);
  const removeStudent = createTeacherRemoveStudent(opts);
  const rename = createTeacherRenameCourse(() => ({
    mutation: {
      onSuccess: async () => {
        renaming = null;
        await refresh();
      },
    },
  }));
  const remove = createTeacherDeleteCourse(() => ({
    mutation: {
      onSuccess: async () => {
        await queryClient.invalidateQueries({ queryKey: getTeacherListCoursesQueryKey() });
        await goto("/teacher", { replace: true });
      },
    },
  }));

  async function copy() {
    await navigator.clipboard.writeText(inviteLink);
    copied = true;
    setTimeout(() => (copied = false), 1500);
  }

  function submitRename(e: SubmitEvent) {
    e.preventDefault();
    if (renaming) rename.mutate({ courseId: id, data: { name: renaming.trim() } });
  }

  const error = $derived(
    remove.error ?? rename.error ?? resetInvite.error ?? resetFace.error ?? removeStudent.error,
  );
</script>

<main class="page wide">
  {#if course.data}
    {@const c = course.data}
    <div class="spread">
      {#if renaming !== null}
        <form class="row rename" onsubmit={submitRename}>
          <input class="input" bind:value={renaming} maxlength="64" required />
          <button class="btn" disabled={rename.isPending}>保存</button>
          <button type="button" class="link-btn" onclick={() => (renaming = null)}>取消</button>
        </form>
      {:else}
        <button class="title" title="重命名" onclick={() => (renaming = c.name)}>
          <h1>{c.name}</h1>
        </button>
      {/if}
      {#if c.active_lesson_id}
        <a class="btn lg" href="/teacher/lessons/{c.active_lesson_id}">进入课堂</a>
      {:else}
        <a class="btn lg" href="/teacher/courses/{id}/start">开始上课</a>
      {/if}
    </div>
    {#if error}<p class="error">{errorMessage(error)}</p>{/if}

    <div class="cols">
      <div class="stack main">
        <section class="stack">
          <h2>学生 <span class="faint num">{c.students.length}</span></h2>
          {#if c.students.length}
            <div class="table-wrap">
              <table class="table">
                <thead>
                  <tr>
                    <th>学号</th>
                    <th>姓名</th>
                    <th>人脸</th>
                    {#each STATS as k (k)}
                      <th class="r"
                        ><span class="dot" style:--c={statusColor[k]}></span>{lessonStatusLabel[
                          k
                        ]}</th
                      >
                    {/each}
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {#each c.students as s (s.id)}
                    <tr>
                      <td class="num muted">{s.student_no}</td>
                      <td>{s.display_name}</td>
                      <td class={s.face_enrolled ? "" : "faint"}
                        >{s.face_enrolled ? "已录入" : "未录入"}</td
                      >
                      {#each STATS as k (k)}
                        <td class="r num">{s.stats[k]}</td>
                      {/each}
                      <td class="r actions">
                        {#if s.face_enrolled}
                          <ConfirmButton
                            sm
                            variant="secondary"
                            label="重置人脸"
                            confirmLabel="确认重置"
                            disabled={resetFace.isPending}
                            onconfirm={() => resetFace.mutate({ courseId: id, studentId: s.id })}
                          />
                        {/if}
                        <ConfirmButton
                          sm
                          label="移出"
                          confirmLabel="确认移出"
                          disabled={removeStudent.isPending}
                          onconfirm={() => removeStudent.mutate({ courseId: id, studentId: s.id })}
                        />
                      </td>
                    </tr>
                  {/each}
                </tbody>
              </table>
            </div>
          {:else}
            <p class="empty card">把邀请链接发给学生</p>
          {/if}
        </section>

        {#if c.lessons.length}
          <section class="stack">
            <div class="spread">
              <h2>课堂记录</h2>
              <a class="btn secondary sm" href="/api/teacher/courses/{id}/attendance.csv" download
                >导出</a
              >
            </div>
            <div class="table-wrap">
              <table class="table">
                <thead>
                  <tr>
                    <th>时间</th>
                    {#each STATS as k (k)}
                      <th class="r"
                        ><span class="dot" style:--c={statusColor[k]}></span>{lessonStatusLabel[
                          k
                        ]}</th
                      >
                    {/each}
                  </tr>
                </thead>
                <tbody>
                  {#each c.lessons as l (l.id)}
                    <tr class="clickable" onclick={() => goto(`/teacher/lessons/${l.id}`)}>
                      <td class="num">
                        <a href="/teacher/lessons/{l.id}">{formatDateTime(l.started_at)}</a>
                        {#if !l.ended_at}<span class="live">上课中</span>{/if}
                      </td>
                      {#each STATS as k (k)}
                        <td class="r num">{l.counts[k]}</td>
                      {/each}
                    </tr>
                  {/each}
                </tbody>
              </table>
            </div>
          </section>
        {/if}
      </div>

      <aside>
        <section class="card invite">
          <p class="eyebrow">邀请码</p>
          <p class="code num">{c.invite_code}</p>
          <p class="small muted link">{inviteLink}</p>
          <div class="row">
            <button class="btn secondary" onclick={copy}>{copied ? "已复制" : "复制链接"}</button>
            <ConfirmButton
              label="重置"
              confirmLabel="确认重置"
              variant="secondary"
              disabled={resetInvite.isPending}
              onconfirm={() => resetInvite.mutate({ courseId: id })}
            />
          </div>
        </section>
        <ConfirmButton
          label="删除课程"
          confirmLabel="删除后无法恢复，确认删除"
          block
          disabled={remove.isPending}
          onconfirm={() => remove.mutate({ courseId: id })}
        />
      </aside>
    </div>
  {:else if course.error}
    <p class="error">{errorMessage(course.error)}</p>
  {/if}
</main>

<style>
  .title {
    padding: 0;
    border: 0;
    background: none;
    text-align: left;
    cursor: text;
  }

  .title h1 {
    font-size: 32px;
    letter-spacing: -0.8px;
  }

  .rename {
    flex: 1;
    max-width: 520px;
  }

  .main {
    gap: var(--s-6);
  }

  .invite {
    display: flex;
    flex-direction: column;
    gap: var(--s-2);
    padding: var(--s-5);
  }

  .code {
    font-size: 36px;
    font-weight: 700;
    letter-spacing: 4px;
  }

  .link {
    word-break: break-all;
  }

  .dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    margin-right: 6px;
    border-radius: 50%;
    background: var(--c);
    vertical-align: middle;
  }

  .actions {
    display: flex;
    justify-content: flex-end;
    gap: var(--s-2);
  }

  .live {
    margin-left: var(--s-2);
    color: var(--primary);
    font-size: 13px;
    font-weight: 600;
  }

  td a {
    color: inherit;
  }
</style>
