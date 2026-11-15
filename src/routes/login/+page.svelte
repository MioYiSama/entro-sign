<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import { createAuthLogin } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import { safeNext } from "#lib/nav";

  const queryClient = useQueryClient();
  const next = $derived(safeNext(page.url.searchParams.get("next")));

  let username = $state("");
  let password = $state("");

  const login = createAuthLogin(() => ({
    mutation: {
      onSuccess: async () => {
        await queryClient.invalidateQueries();
        await goto(next, { replace: true });
      },
    },
  }));

  function submit(e: SubmitEvent) {
    e.preventDefault();
    login.mutate({ data: { username, password } });
  }
</script>

<main class="page auth">
  <h1>熵签</h1>
  <form class="card stack" onsubmit={submit}>
    <label class="field">
      <span>用户名</span>
      <input class="input" bind:value={username} autocomplete="username" required />
    </label>
    <label class="field">
      <span>密码</span>
      <input
        class="input"
        type="password"
        bind:value={password}
        autocomplete="current-password"
        required
      />
    </label>
    {#if login.error}<p class="error">{errorMessage(login.error)}</p>{/if}
    <button class="btn block lg" disabled={login.isPending}>登录</button>
  </form>
  <p class="muted small center">
    没有账号？<a href="/register?next={encodeURIComponent(next)}">注册</a>
  </p>
</main>

<style>
  .auth {
    padding-top: 12dvh;
  }

  h1 {
    font-size: 40px;
    letter-spacing: -1px;
    line-height: 1.1;
  }

  .card {
    padding: var(--s-5);
    gap: var(--s-4);
  }

  .center {
    text-align: center;
  }
</style>
