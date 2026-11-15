# AGENTS.md

- **CRITICAL**: Avoid unnecessary secondary labels and descriptions. Let the layout do the explaining.
- Use the `humanizer-zh` skill when writing the UI text.
- Use the `design-taste-frontend` and [DESIGN.md](./DESIGN.md) when designing the UI.
- Use [vite-plus](https://viteplus.dev/llms-full.txt) whenever possible.
- Use `package.json#imports` instead of `tsconfig.json#compilerOptions.path`.

## Project structure

- `src/entro_sign`: The Python package (FastAPI).
- `src/`: The SvelteKit SPA.
- `assets/`: Assets files (including the icon).

## Commands

See `package.json`.
