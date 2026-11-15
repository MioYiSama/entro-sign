<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import { createAuthRegister } from "#lib/api";
  import { errorMessage } from "#lib/errors";
  import { safeNext } from "#lib/nav";

  const queryClient = useQueryClient();
  const next = $derived(safeNext(page.url.searchParams.get("next")));

  let role = $state<"student" | "teacher">("student");
  let username = $state("");
  let displayName = $state("");
  let studentNo = $state("");
  let teacherCode = $state("");
  let password = $state("");

  const register = createAuthRegister(() => ({
    mutation: {
      onSuccess: async () => {
        await queryClient.invalidateQueries();
        await goto(next, { replace: true });
      },
    },
  }));

  function submit(e: SubmitEvent) {
    e.preventDefault();
    register.mutate({
      data: {
        role,
        username,
        password,
        display_name: displayName,
        student_no: role === "student" ? studentNo : null,
        teacher_code: role === "teacher" ? teacherCode : null,
      },
    });
  }
</script>

<main class="page auth">
  <h1>注册</h1>
  <form class="card stack" onsubmit={submit}>
    <div class="seg" role="radiogroup" aria-label="身份">
      <label><input type="radio" bind:group={role} value="student" />学生</label>
      <label><input type="radio" bind:group={role} value="teacher" />教师</label>
    </div>
    <label class="field">
      <span>姓名</span>
      <input class="input" bind:value={displayName} maxlength="32" autocomplete="name" required />
    </label>
    {#if role === "student"}
      <label class="field">
        <span>学号</span>
        <input
          class="input"
          bind:value={studentNo}
          pattern={"[A-Za-z0-9]{1,32}"}
          inputmode="text"
          required
        />
      </label>
    {:else}
      <label class="field">
        <span>教师注册码</span>
        <input class="input" bind:value={teacherCode} required />
      </label>
    {/if}
    <label class="field">
      <span>用户名</span>
      <input
        class="input"
        bind:value={username}
        pattern={"[A-Za-z0-9_]{3,32}"}
        title="3–32 位字母、数字或下划线"
        autocomplete="username"
        required
      />
    </label>
    <label class="field">
      <span>密码</span>
      <input
        class="input"
        type="password"
        bind:value={password}
        minlength="8"
        maxlength="128"
        title="至少 8 位"
        autocomplete="new-password"
        required
      />
    </label>
    {#if register.error}<p class="error">{errorMessage(register.error)}</p>{/if}
    <button class="btn block lg" disabled={register.isPending}>注册</button>
  </form>
  <p class="muted small center">
    已有账号？<a href="/login?next={encodeURIComponent(next)}">登录</a>
  </p>
</main>

<style>
  .auth {
    padding-top: 8dvh;
  }

  .card {
    padding: var(--s-5);
    gap: var(--s-4);
  }

  .center {
    text-align: center;
  }
</style>
