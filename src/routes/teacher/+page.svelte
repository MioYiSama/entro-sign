<script lang="ts">
  import { goto } from "$app/navigation";
  import { useQueryClient } from "@tanstack/svelte-query";

  import {
    createTeacherCreateCourse,
    createTeacherListCourses,
    getTeacherListCoursesQueryKey,
  } from "#lib/api";
  import { errorMessage } from "#lib/errors";

  const queryClient = useQueryClient();
  const courses = createTeacherListCourses();
  let name = $state("");

  const create = createTeacherCreateCourse(() => ({
    mutation: {
      onSuccess: async (course) => {
        name = "";
        await queryClient.invalidateQueries({ queryKey: getTeacherListCoursesQueryKey() });
        await goto(`/teacher/courses/${course.id}`);
      },
    },
  }));

  function submit(e: SubmitEvent) {
    e.preventDefault();
    create.mutate({ data: { name: name.trim() } });
  }
</script>

<main class="page wide">
  <div class="spread head">
    <h1>我的课程</h1>
    <form class="row" onsubmit={submit}>
      <input class="input" bind:value={name} placeholder="课程名称" maxlength="64" required />
      <button class="btn" disabled={create.isPending || !name.trim()}>新建课程</button>
    </form>
  </div>
  {#if create.error}<p class="error">{errorMessage(create.error)}</p>{/if}

  {#if courses.data}
    {#if courses.data.length}
      <div class="grid">
        {#each courses.data as course (course.id)}
          <a class="card course" href="/teacher/courses/{course.id}">
            <h2>{course.name}</h2>
            <div class="spread">
              <span class="small muted num">{course.student_count} 名学生</span>
              {#if course.active_lesson_id}<span class="live">上课中</span>{/if}
            </div>
          </a>
        {/each}
      </div>
    {:else}
      <p class="empty">还没有课程</p>
    {/if}
  {:else if courses.error}
    <p class="error">{errorMessage(courses.error)}</p>
  {/if}
</main>

<style>
  .head {
    flex-wrap: wrap;
  }

  .head form {
    width: min(100%, 400px);
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: var(--s-4);
  }

  .course {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: var(--s-5);
    min-height: 128px;
    padding: var(--s-5);
    color: var(--ink);
    transition:
      transform 150ms ease,
      box-shadow 150ms ease;
  }

  .course:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-1);
  }

  .live {
    padding: 2px 10px;
    border-radius: var(--r-full);
    background: rgb(0 117 222 / 0.08);
    color: var(--primary);
    font-size: 13px;
    font-weight: 600;
  }
</style>
