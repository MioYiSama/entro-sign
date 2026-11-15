<script lang="ts">
  import { page } from "$app/state";

  import StatusDot from "#components/StatusDot";
  import { createStudentGetCourse } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import { checkpointStatusLabel, formatDateTime, statusColor } from "#lib/labels";

  const id = $derived(Number(page.params.id));
  const course = createStudentGetCourse(() => id);
</script>

<main class="page">
  {#if course.data}
    {@const c = course.data}
    <header class="spread">
      <div>
        <h1>{c.name}</h1>
        <p class="muted">{c.teacher_name}</p>
      </div>
      <a class="btn secondary" href="/student/leave?course={c.id}">请假</a>
    </header>

    {#if c.lessons.length}
      <div class="list">
        {#each c.lessons as l (l.lesson_id)}
          <div class="list-row">
            <span class="grow num">{formatDateTime(l.started_at)}</span>
            <span class="cells">
              {#each l.checkpoints as cell (cell.checkpoint_id)}
                <i style:--c={statusColor[cell.status]} title={checkpointStatusLabel[cell.status]}
                ></i>
              {/each}
            </span>
            <span class="status"><StatusDot status={l.status} /></span>
          </div>
        {/each}
      </div>
    {:else}
      <p class="empty">还没有上过课</p>
    {/if}
  {:else if course.error}
    <p class="error">{errorMessage(course.error)}</p>
  {/if}
</main>

<style>
  .cells {
    display: flex;
    gap: 3px;
  }

  .cells i {
    width: 10px;
    height: 10px;
    border-radius: 2px;
    background: var(--c);
  }

  .status {
    min-width: 52px;
    display: flex;
    justify-content: flex-end;
  }
</style>
