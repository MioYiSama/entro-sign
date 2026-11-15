import adapter from "@sveltejs/adapter-static";
import { sveltekit } from "@sveltejs/kit/vite";
import { defineConfig, lazyPlugins } from "vite-plus";

export default defineConfig({
  plugins: lazyPlugins(() => [
    sveltekit({
      adapter: adapter({ fallback: "index.html" }),
    }),
  ]),
  server: {
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
  lint: {
    ignorePatterns: [".agents/**"],
    options: { typeAware: true, typeCheck: true },
  },
  fmt: {
    ignorePatterns: ["src/lib/api.ts", ".agents/**"],
    svelte: true,
    sortImports: true,
    sortPackageJson: true,
  },
});
