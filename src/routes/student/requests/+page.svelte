<script lang="ts">
  import { createStudentListRequests } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import {
    checkpointKindLabel,
    formatDate,
    formatDateTime,
    requestKindLabel,
    requestStatusLabel,
  } from "#lib/labels";

  const requests = createStudentListRequests();

  const tone: Record<string, string> = {
    pending: "var(--ink-muted)",
    approved: "var(--present)",
    rejected: "var(--absent)",
  };
</script>

<main class="page">
  <div class="spread">
    <h1>我的申请</h1>
    <a class="btn secondary" href="/student/leave">请假</a>
  </div>

  {#if requests.data}
    {#if requests.data.length}
      <div class="list">
        {#each requests.data as r (r.id)}
          <a class="list-row" href={r.record ? `/student/records/${r.record.id}` : undefined}>
            <div class="grow">
              <h3>{requestKindLabel[r.kind]}</h3>
              <p class="small muted">
                {r.course.name} · {r.kind === "leave" && r.date
                  ? formatDate(r.date)
                  : r.checkpoint_kind
                    ? checkpointKindLabel[r.checkpoint_kind]
                    : formatDateTime(r.created_at)}
              </p>
              {#if r.review_note}<p class="small muted">{r.review_note}</p>{/if}
            </div>
            <span class="status" style:color={tone[r.status]}>{requestStatusLabel[r.status]}</span>
          </a>
        {/each}
      </div>
    {:else}
      <p class="empty">没有申请</p>
    {/if}
  {:else if requests.error}
    <p class="error">{errorMessage(requests.error)}</p>
  {/if}
</main>

<style>
  .status {
    font-size: 14px;
    font-weight: 600;
    white-space: nowrap;
  }
</style>
