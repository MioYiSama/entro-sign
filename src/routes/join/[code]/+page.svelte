<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";

  import { createAuthMe, studentJoinCourse } from "#lib/api";
  import { errorMessage, errorStatus } from "#lib/errors";
  import { loginUrl } from "#lib/nav";

  const me = createAuthMe();
  let error = $state("");
  let started = false;

  $effect(() => {
    if (errorStatus(me.error) === 401) {
      void goto(loginUrl(page.url.pathname), { replace: true });
    } else if (me.data?.role === "teacher") {
      error = "教师账号不能加入课程";
    } else if (me.data?.role === "student" && !started) {
      started = true;
      studentJoinCourse({ invite_code: page.params.code ?? "" }).then(
        (course) => goto(`/student/courses/${course.id}`, { replace: true }),
        (e: unknown) => (error = errorMessage(e)),
      );
    }
  });
</script>

<main class="page">
  {#if error || (me.error && errorStatus(me.error) !== 401)}
    <p class="error">{error || errorMessage(me.error)}</p>
    <a class="btn secondary" href="/">返回首页</a>
  {/if}
</main>
