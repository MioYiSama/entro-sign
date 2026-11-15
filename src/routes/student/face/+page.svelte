<script lang="ts">
  import { goto } from "$app/navigation";
  import { useQueryClient } from "@tanstack/svelte-query";

  import FaceCapture from "#components/FaceCapture";
  import { faceEnroll, getAuthMeQueryKey } from "#lib/api";
  import { errorMessage } from "#lib/errors";

  const queryClient = useQueryClient();
  let error = $state("");

  async function enroll(challengeId: string, frames: Blob[]) {
    error = "";
    try {
      const me = await faceEnroll({ challenge_id: challengeId, frames });
      queryClient.setQueryData(getAuthMeQueryKey(), me);
      await goto("/student", { replace: true });
    } catch (e) {
      error = errorMessage(e);
    }
  }
</script>

<main class="page">
  <h1>录入人脸</h1>
  <FaceCapture onDone={enroll} label={error ? "重新录入" : "开始"} />
  {#if error}<p class="error">{error}</p>{/if}
</main>
