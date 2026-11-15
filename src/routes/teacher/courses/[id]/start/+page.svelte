<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";
  import { onMount } from "svelte";

  import MapPicker from "#components/MapPicker";
  import {
    createTeacherGetCourse,
    createTeacherStartLesson,
    getTeacherListCoursesQueryKey,
    teacherGetLesson,
  } from "#lib/api";
  import { errorMessage } from "#lib/errors";

  const RADII = [50, 100, 200, 500];
  const MINUTES = [1, 3, 5, 10, 15];

  const id = $derived(Number(page.params.id));
  const queryClient = useQueryClient();
  const course = createTeacherGetCourse(() => id);

  let lat = $state(39.9042);
  let lng = $state(116.4074);
  let located = $state(false);
  let radius = $state(100);
  let minutes = $state(5);

  onMount(() => {
    navigator.geolocation?.getCurrentPosition(
      (pos) => {
        if (located) return;
        lat = pos.coords.latitude;
        lng = pos.coords.longitude;
        located = true;
      },
      () => {},
      { enableHighAccuracy: true, timeout: 10000 },
    );
  });

  // The latest lesson's spot beats the device position: classes rarely move.
  let seeded = false;
  $effect(() => {
    const last = course.data?.lessons[0];
    if (!last || seeded) return;
    seeded = true;
    void teacherGetLesson(last.id).then((l) => {
      lat = l.lat;
      lng = l.lng;
      radius = RADII.includes(l.radius_m) ? l.radius_m : radius;
      located = true;
    });
  });

  const start = createTeacherStartLesson(() => ({
    mutation: {
      onSuccess: async (lesson) => {
        await queryClient.invalidateQueries({ queryKey: getTeacherListCoursesQueryKey() });
        await goto(`/teacher/lessons/${lesson.id}`, { replace: true });
      },
    },
  }));
</script>

<main class="page wide">
  <h1>{course.data?.name ?? ""}</h1>

  <div class="cols">
    <MapPicker bind:lat bind:lng {radius} />

    <aside class="card">
      <div class="field">
        <span>签到范围</span>
        <div class="seg">
          {#each RADII as r (r)}
            <label><input type="radio" bind:group={radius} value={r} />{r} 米</label>
          {/each}
        </div>
      </div>

      <div class="field">
        <span>签到时长</span>
        <div class="seg">
          {#each MINUTES as m (m)}
            <label><input type="radio" bind:group={minutes} value={m} />{m} 分钟</label>
          {/each}
        </div>
      </div>

      {#if start.error}<p class="error">{errorMessage(start.error)}</p>{/if}
      <button
        class="btn block lg"
        disabled={start.isPending}
        onclick={() =>
          start.mutate({
            courseId: id,
            data: { lat, lng, radius_m: radius, duration_s: minutes * 60 },
          })}
      >
        开始签到
      </button>
    </aside>
  </div>
</main>

<style>
  aside {
    padding: var(--s-5);
    gap: var(--s-5);
  }

  .cols :global(.map) {
    height: min(70dvh, 640px);
  }

  .seg label {
    font-size: 14px;
  }
</style>
