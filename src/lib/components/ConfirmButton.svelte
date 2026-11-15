<script lang="ts">
  import { onDestroy } from "svelte";

  let {
    label,
    confirmLabel,
    onconfirm,
    disabled = false,
    variant = "danger",
    block = false,
    sm = false,
  }: {
    label: string;
    confirmLabel: string;
    onconfirm: () => void;
    disabled?: boolean;
    variant?: "danger" | "secondary";
    block?: boolean;
    sm?: boolean;
  } = $props();

  let armed = $state(false);
  let timer: ReturnType<typeof setTimeout> | undefined;

  function click() {
    if (armed) {
      clearTimeout(timer);
      armed = false;
      onconfirm();
      return;
    }
    armed = true;
    timer = setTimeout(() => (armed = false), 3000);
  }

  onDestroy(() => clearTimeout(timer));
</script>

<button class="btn {armed ? 'armed' : variant}" class:block class:sm {disabled} onclick={click}>
  {armed ? confirmLabel : label}
</button>

<style>
  .armed {
    background: var(--absent);
    color: #fff;
  }

  .armed:active {
    background: var(--absent);
  }
</style>
