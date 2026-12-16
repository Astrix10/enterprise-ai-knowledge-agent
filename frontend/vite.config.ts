/** Vite configuration for the React and TypeScript application. */
import { defineConfig } from "vite";

/** Configure a local-only development server and the React-compatible build pipeline. */
export default defineConfig({
  server: { host: "127.0.0.1", port: 5173 },
});
