<script lang="ts">
  import type { Snippet } from "svelte";

  let {
    onclose,
    side = false,
    children,
  }: { onclose: () => void; side?: boolean; children: Snippet } = $props();
</script>

<svelte:window onkeydown={(e) => e.key === "Escape" && onclose()} />

<button class="backdrop" aria-label="关闭" onclick={onclose}></button>
<div class="sheet" class:side role="dialog" aria-modal="true">
  {@render children()}
</div>
