# AGENTS.md

## Instructions

- **CRITICAL**: Avoid unnecessary secondary labels and descriptions. Let the layout do the explaining.
- Use the `design-taste-frontend` and [DESIGN.md](./DESIGN.md) when designing the UI.
- Use the `humanizer-zh` skill when writing the UI text.
- Use [vite-plus](./node_modules/vite-plus/AGENTS.md) whenever possible.
- Use `package.json#imports` instead of `tsconfig.json#compilerOptions.path`.
- Quality gate: `uv check`, `uvx ruff check`, `vp check`.

## Project structure

- `src/entro_sign`: The Python package (FastAPI).
- `src/`: The SvelteKit SPA.
- `static/`: Assets files (including the icon).

## Commands

- See `package.json`.
- Use the global `vp`/`vpx` CLI instead of `pnpm`, `vite`, etc.
