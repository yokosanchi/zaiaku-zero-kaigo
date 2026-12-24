import { defineConfig } from "astro/config";
import midImage from "./src/lib/mid-image.mjs";

export default defineConfig({
  site: "https://zaiaku-zero-kaigo.yokosanchi.workers.dev",
  markdown: { rehypePlugins: [midImage] },
});
