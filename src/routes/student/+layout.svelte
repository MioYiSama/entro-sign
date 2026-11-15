<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";

  import AppBar from "#components/AppBar";
  import { createAuthMe } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";
  import { loginUrl } from "#lib/nav";

  let { children } = $props();

  const me = createAuthMe();
  const ok = $derived(me.data?.role === "student");

  $effect(() => {
    if (errorStatus(me.error) === 401) void goto(loginUrl(page.url.pathname));
    else if (me.data && !ok) void goto("/");
  });
</script>

{#if ok}
  <AppBar
    home="/student"
    links={[
      { href: "/student", label: "课程" },
      { href: "/student/requests", label: "申请" },
    ]}
  />
  {@render children()}
{:else if me.error && errorStatus(me.error) !== 401}
  <main class="page"><p class="error">{errorMessage(me.error)}</p></main>
{/if}
