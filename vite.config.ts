import { defineConfig, lazyPlugins } from "vite-plus";
import { sveltekit } from "@sveltejs/kit/vite";
import adapter from "@sveltejs/adapter-static";

export default defineConfig({
  plugins: lazyPlugins(() => [
    sveltekit({
      adapter: adapter({ fallback: "index.html" }),
    }),
  ]),
  lint: {
    options: { typeAware: true, typeCheck: true },
  },
  fmt: {
    ignorePatterns: ["src/lib/api.ts"],
    svelte: true,
    sortImports: true,
    sortPackageJson: true,
  },
});
