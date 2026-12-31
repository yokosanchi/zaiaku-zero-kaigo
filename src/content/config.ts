import { defineCollection, z } from "astro:content";

const blog = defineCollection({
  type: "content",
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    keyword: z.string(),
    category: z.string(),
    target_searcher: z.string(),
    conversion_type: z.string(),
    draft: z.boolean().optional().default(false),
    // Set only by scripts/generate_care_article.py for job-change /
    // return-to-full-time / restore-income topics; renders the
    // 介護JJ PR box in src/pages/qa/[...slug].astro.
    kaigo_jj_pr: z.boolean().optional().default(false), ichirou_pr: z.boolean().optional().default(false),
  }),
});

export const collections = { blog };
