<script lang="ts">
  import "@fontsource-variable/inter";
  import "../app.css";
  import { QueryClient, QueryClientProvider } from "@tanstack/svelte-query";

  let { children } = $props();

  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: (n, e) => ((e as { status?: number }).status ?? 0) >= 500 && n < 2,
      },
    },
  });
</script>

<QueryClientProvider client={queryClient}>
  {@render children()}
</QueryClientProvider>
