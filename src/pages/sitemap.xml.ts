import type { APIRoute } from "astro";
import { getCollection } from "astro:content";

const SITE_URL = "https://zaiaku-zero-kaigo.yokosanchi.workers.dev";

export const GET: APIRoute = async () => {
  const posts = await getCollection("blog", ({ data }) => !data.draft);
  const urls: { loc: string; lastmod?: string }[] = [
    { loc: `${SITE_URL}/` },
    { loc: `${SITE_URL}/about/` },
    { loc: `${SITE_URL}/services/` },
    ...posts.map((post) => ({
      loc: `${SITE_URL}/qa/${post.slug}/`,
      lastmod: post.data.pubDate.toISOString().slice(0, 10),
    })),
  ];

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls
  .map(
    (url) =>
      `  <url><loc>${url.loc}</loc>${
        url.lastmod ? `<lastmod>${url.lastmod}</lastmod>` : ""
      }</url>`
  )
  .join("\n")}
</urlset>
`;

  return new Response(body, {
    headers: { "Content-Type": "application/xml; charset=utf-8" },
  });
};
