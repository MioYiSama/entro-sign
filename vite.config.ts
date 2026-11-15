import adapter from "@sveltejs/adapter-static";
import { sveltekit } from "@sveltejs/kit/vite";
import basicSsl from "@vitejs/plugin-basic-ssl";
import { defineConfig, lazyPlugins } from "vite-plus";

// `--mode lan` serves HTTPS with a self-signed cert: phones on the LAN only get
// camera and geolocation access in a secure context.
export default defineConfig(({ mode }) => ({
  plugins: lazyPlugins(() => [
    sveltekit({
      adapter: adapter({ fallback: "index.html" }),
    }),
    mode === "lan" && basicSsl(),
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
}));
