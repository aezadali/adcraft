# AdCraft AI (Next.js + TypeScript + Tailwind CSS)

Next.js App Router project converted from React + Vite.

## Development & Build

- Development: `pnpm dev` or `npm run dev`
- Production Build: `pnpm build` or `npm run build`
- Production Start: `pnpm start` or `npm run start`

## Project Structure

- `src/app/layout.tsx` - Root layout with fonts, metadata, and global styles
- `src/app/page.tsx` - App entry page rendering the client component
- `src/app/globals.css` - Global CSS styles and Tailwind CSS v4 setup
- `src/components/App.tsx` - Main interactive application component
- `next.config.ts` - Next.js configuration
- `postcss.config.mjs` - PostCSS configuration with `@tailwindcss/postcss`
- `tsconfig.json` - TypeScript configuration for Next.js

## Styling

This project uses Tailwind CSS v4 and custom design tokens via `@tailwindcss/postcss` imported in `src/app/globals.css`.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
