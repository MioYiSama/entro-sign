<script lang="ts">
  import { useQueryClient } from "@tanstack/svelte-query";

  import { createTeacherListRequests, createTeacherReviewRequest, type RequestOut } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import {
    checkpointKindLabel,
    formatDate,
    formatDateTime,
    requestKindLabel,
    requestStatusLabel,
  } from "#lib/labels";

  const queryClient = useQueryClient();
  let tab = $state<"pending" | "done">("pending");

  const requests = createTeacherListRequests(() =>
    tab === "pending" ? { status: "pending" } : {},
  );
  const items = $derived(
    (requests.data ?? []).filter((r) => (tab === "pending") === (r.status === "pending")),
  );

  let notes = $state<Record<number, string>>({});

  const review = createTeacherReviewRequest(() => ({
    mutation: {
      // Every request list (both tabs, the nav badge) and lesson rosters change.
      onSuccess: () => queryClient.invalidateQueries(),
    },
  }));

  const factor = (v: boolean | null | undefined) =>
    v === true ? "通过" : v === false ? "未通过" : "—";

  function context(r: RequestOut): string {
    if (r.kind === "leave") return r.date ? formatDate(r.date) : "";
    return r.checkpoint_kind ? checkpointKindLabel[r.checkpoint_kind] : "";
  }
</script>

<main class="page wide">
  <div class="spread">
    <h1>审核</h1>
    <div class="seg tabs">
      <button aria-pressed={tab === "pending"} onclick={() => (tab = "pending")}>待审核</button>
      <button aria-pressed={tab === "done"} onclick={() => (tab = "done")}>已处理</button>
    </div>
  </div>
  {#if review.error}<p class="error">{errorMessage(review.error)}</p>{/if}

  {#if requests.error}
    <p class="error">{errorMessage(requests.error)}</p>
  {:else if requests.data}
    <div class="grid">
      {#each items as r (r.id)}
        <article class="card stack">
          <div class="spread">
            <div>
              <h3>
                {r.student.display_name}<span class="faint num small sub"
                  >{r.student.student_no}</span
                >
              </h3>
              <p class="small muted">
                {r.course.name} · {context(r)}
              </p>
            </div>
            <span class="kind kind-{r.kind}">{requestKindLabel[r.kind]}</span>
          </div>

          {#if r.reason}<p class="reason">{r.reason}</p>{/if}

          {#if r.upload_id || r.record?.face_upload_id}
            <div class="photos">
              {#if r.record?.face_upload_id}
                <a href="/api/files/{r.record.face_upload_id}" target="_blank" rel="noopener">
                  <img src="/api/files/{r.record.face_upload_id}" alt="人脸" />
                </a>
              {/if}
              {#if r.upload_id}
                <a href="/api/files/{r.upload_id}" target="_blank" rel="noopener">
                  <img src="/api/files/{r.upload_id}" alt="凭据" />
                </a>
              {/if}
            </div>
          {/if}

          {#if r.record}
            <dl>
              <dt>人脸</dt>
              <dd>{factor(r.record.face_ok)}</dd>
              <dt>定位</dt>
              <dd>
                {factor(r.record.location_ok)}
                {#if r.record.distance_m != null}
                  <span class="faint num sub">{Math.round(r.record.distance_m)} 米</span>
                {/if}
              </dd>
            </dl>
          {/if}

          {#if r.status === "pending"}
            <input
              class="input"
              placeholder="备注"
              maxlength="200"
              bind:value={() => notes[r.id] ?? "", (v) => (notes[r.id] = v)}
            />
            <div class="row">
              <button
                class="btn secondary grow"
                disabled={review.isPending}
                onclick={() =>
                  review.mutate({
                    requestId: r.id,
                    data: { approve: false, note: notes[r.id] || null },
                  })}>驳回</button
              >
              <button
                class="btn grow"
                disabled={review.isPending}
                onclick={() =>
                  review.mutate({
                    requestId: r.id,
                    data: { approve: true, note: notes[r.id] || null },
                  })}>通过</button
              >
            </div>
          {:else}
            <p class="small muted">
              {requestStatusLabel[r.status]}{#if r.reviewed_at}
                · {formatDateTime(r.reviewed_at)}{/if}{#if r.review_note}
                · {r.review_note}{/if}
            </p>
          {/if}
        </article>
      {:else}
        <p class="empty">{tab === "pending" ? "没有待审核的申请" : "暂无记录"}</p>
      {/each}
    </div>
  {/if}
</main>

<style>
  .tabs {
    width: 240px;
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    gap: var(--s-4);
    align-items: start;
  }

  .grid > .empty {
    grid-column: 1 / -1;
  }

  .kind {
    padding: 2px 10px;
    border-radius: var(--r-full);
    background: var(--canvas-soft);
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-secondary);
    white-space: nowrap;
  }

  .reason {
    white-space: pre-wrap;
    color: var(--ink-secondary);
  }

  .photos {
    display: flex;
    gap: var(--s-2);
  }

  .photos img {
    width: 96px;
    height: 96px;
    object-fit: cover;
    border-radius: var(--r-md);
    border: 1px solid var(--hairline);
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

  .grow {
    flex: 1;
  }
</style>
