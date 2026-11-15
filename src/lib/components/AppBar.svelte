<script lang="ts">
  import { goto } from "$app/navigation";
  import { page } from "$app/state";
  import { useQueryClient } from "@tanstack/svelte-query";

  import { authLogout } from "#lib/api";

  let {
    home,
    links,
    wide = false,
  }: {
    home: string;
    links: { href: string; label: string; badge?: number }[];
    wide?: boolean;
  } = $props();

  const queryClient = useQueryClient();

  async function logout() {
    try {
      await authLogout();
    } finally {
      queryClient.clear();
      await goto("/login");
    }
  }

  const isActive = (href: string) =>
    href === home ? page.url.pathname === home : page.url.pathname.startsWith(href);
</script>

<header>
  <div class="bar" class:wide>
    <a class="brand" href={home}>熵签</a>
    <nav>
      {#each links as link (link.href)}
        <a href={link.href} class:active={isActive(link.href)}>
          {link.label}
          {#if link.badge}<span class="badge num">{link.badge}</span>{/if}
        </a>
      {/each}
      <button onclick={logout}>退出</button>
    </nav>
  </div>
</header>

<style>
  header {
    position: sticky;
    top: 0;
    z-index: 30;
    background: var(--surface);
    border-bottom: 1px solid var(--hairline);
  }

  .bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    max-width: 480px;
    height: 52px;
    margin: 0 auto;
    padding: 0 var(--s-2) 0 var(--s-4);
  }

  /* Matches .page.wide so the wordmark sits on the content edge. */
  .bar.wide {
    max-width: 1200px;
    padding: 0 var(--s-5) 0 var(--s-7);
  }

  @media (max-width: 900px) {
    .bar.wide {
      padding: 0 var(--s-2) 0 var(--s-4);
    }
  }

  .brand {
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.25px;
    color: var(--ink);
  }

  nav {
    display: flex;
    align-items: center;
  }

  nav a,
  nav button {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    min-height: 44px;
    padding: 0 var(--s-3);
    border: 0;
    background: none;
    font-size: 15px;
    color: var(--ink-muted);
    cursor: pointer;
  }

  nav a.active {
    color: var(--ink);
    font-weight: 500;
  }

  .badge {
    min-width: 18px;
    height: 18px;
    padding: 0 5px;
    border-radius: var(--r-full);
    background: var(--primary);
    color: #fff;
    font-size: 12px;
    font-weight: 600;
    line-height: 18px;
    text-align: center;
  }
</style>
