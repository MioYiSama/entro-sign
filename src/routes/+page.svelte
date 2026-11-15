<script lang="ts">
  import { goto } from "$app/navigation";

  import { createAuthMe } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";

  const me = createAuthMe();

  $effect(() => {
    if (me.data) void goto(me.data.role === "teacher" ? "/teacher" : "/student", { replace: true });
    else if (errorStatus(me.error) === 401) void goto("/login", { replace: true });
  });
</script>

{#if me.error && errorStatus(me.error) !== 401}
  <main class="page"><p class="error">{errorMessage(me.error)}</p></main>
{/if}
