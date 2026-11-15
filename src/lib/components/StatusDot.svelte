<script lang="ts">
  import { checkpointStatusLabel, lessonStatusLabel, statusColor } from "#lib/labels";

  let { status, kind = "lesson" }: { status: string; kind?: "lesson" | "checkpoint" } = $props();

  const label = $derived(
    (kind === "lesson" ? lessonStatusLabel : checkpointStatusLabel)[status] ?? status,
  );
</script>

<span class="status" style:--dot={statusColor[status]}>
  <i></i>{label}
</span>

<style>
  .status {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 14px;
    color: var(--ink-secondary);
    white-space: nowrap;
  }

  i {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--dot);
  }
</style>
