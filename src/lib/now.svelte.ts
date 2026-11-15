/** A reactive wall clock that ticks while the calling component is mounted. */
export function useNow(intervalMs = 1000): { readonly value: number } {
  let now = $state(Date.now());
  $effect(() => {
    const t = setInterval(() => (now = Date.now()), intervalMs);
    return () => clearInterval(t);
  });
  return {
    get value() {
      return now;
    },
  };
}
