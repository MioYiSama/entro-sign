<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";

  import AppBar from "#components/AppBar";
  import { createAuthMe, createTeacherListRequests } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";
  import { loginUrl } from "#lib/nav";

  let { children } = $props();

  const me = createAuthMe();
  const ok = $derived(me.data?.role === "teacher");
  const pending = createTeacherListRequests(
    () => ({ status: "pending" }),
    () => ({ query: { enabled: ok, refetchInterval: 15000 } }),
  );

  $effect(() => {
    if (errorStatus(me.error) === 401) void goto(loginUrl(page.url.pathname));
    else if (me.data && !ok) void goto("/");
  });
</script>

{#if ok}
  <AppBar
    home="/teacher"
    wide
    links={[
      { href: "/teacher", label: "课程" },
      { href: "/teacher/requests", label: "审核", badge: pending.data?.length },
    ]}
  />
  {@render children()}
{:else if me.error && errorStatus(me.error) !== 401}
  <main class="page"><p class="error">{errorMessage(me.error)}</p></main>
{/if}
