<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import {
    createStudentListCourses,
    getStudentListRequestsQueryKey,
    studentRequestLeave,
    uploadImage,
  } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import { todayLocal } from "#lib/labels";

  const queryClient = useQueryClient();
  const courses = createStudentListCourses();

  let courseId = $state(Number(page.url.searchParams.get("course")) || 0);
  let date = $state(todayLocal());
  let reason = $state("");
  let file = $state<File | null>(null);
  let preview = $derived(file ? URL.createObjectURL(file) : "");
  let sending = $state(false);
  let error = $state("");

  $effect(() => {
    const url = preview;
    return () => {
      if (url) URL.revokeObjectURL(url);
    };
  });

  $effect(() => {
    if (!courseId && courses.data?.length) courseId = courses.data[0].id;
  });

  async function submit(e: SubmitEvent) {
    e.preventDefault();
    if (!file) return;
    sending = true;
    error = "";
    try {
      const upload = await uploadImage({ file });
      await studentRequestLeave({
        course_id: courseId,
        date,
        reason: reason.trim(),
        upload_id: upload.id,
      });
      await queryClient.invalidateQueries({ queryKey: getStudentListRequestsQueryKey() });
      await goto("/student/requests", { replace: true });
    } catch (err) {
      error = errorMessage(err);
    } finally {
      sending = false;
    }
  }
</script>

<main class="page">
  <h1>请假</h1>
  <form class="card stack" onsubmit={submit}>
    <label class="field">
      <span>课程</span>
      <select class="input" bind:value={courseId} required>
        {#each courses.data ?? [] as c (c.id)}
          <option value={c.id}>{c.name}</option>
        {/each}
      </select>
    </label>
    <label class="field">
      <span>日期</span>
      <input class="input" type="date" bind:value={date} required />
    </label>
    <label class="field">
      <span>理由</span>
      <textarea class="input" bind:value={reason} maxlength="500" required></textarea>
    </label>
    <label class="field file">
      <span>请假条</span>
      <input
        type="file"
        accept="image/*"
        required
        onchange={(e) => (file = e.currentTarget.files?.[0] ?? null)}
      />
      {#if preview}
        <img src={preview} alt="请假条" />
      {:else}
        <span class="pick">选择照片</span>
      {/if}
    </label>
    {#if error}<p class="error">{error}</p>{/if}
    <button class="btn block lg" disabled={sending || !file || !courseId || !reason.trim()}>
      提交
    </button>
  </form>
</main>

<style>
  .card {
    padding: var(--s-5);
    gap: var(--s-4);
  }

  .file input {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
  }

  .pick {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 120px;
    border: 1px dashed var(--field-border);
    border-radius: var(--r-md);
    color: var(--ink-muted);
    cursor: pointer;
  }

  .file img {
    max-height: 240px;
    border-radius: var(--r-md);
    object-fit: contain;
    cursor: pointer;
  }

  .file:has(input:focus-visible) .pick {
    outline: 2px solid var(--primary);
  }
</style>
