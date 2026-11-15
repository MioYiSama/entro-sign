/** Only same-origin paths are accepted as post-login targets. */
export function safeNext(raw: string | null): string {
  return raw && raw.startsWith("/") && !raw.startsWith("//") ? raw : "/";
}

export function loginUrl(path: string): string {
  return `/login?next=${encodeURIComponent(path)}`;
}
