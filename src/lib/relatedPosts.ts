// Related posts are chosen by closeness of worries:
// keyword overlap first, with a bonus for the same category.
const keywordTokens = (keyword: string | undefined): string[] =>
[...new Set((keyword ?? "").split(/[\s、,・／/]+/).map((t) => t.trim()).filter((t) => t.length >= 2))];

export function pickRelated(current: any, all: any[]): any[] {
const currentTokens = keywordTokens(current.data.keyword);
return all
.filter((candidate) => candidate.slug !== current.slug)
.map((candidate) => {
const tokens = keywordTokens(candidate.data.keyword);
let score = candidate.data.category === current.data.category ? 2 : 0;
for (const token of currentTokens) {
if (tokens.includes(token)) score += 4;
else if (tokens.some((t: string) => t.includes(token) || token.includes(t))) score += 2;
else if (candidate.data.title.includes(token) || candidate.data.description.includes(token)) score += 1;
}
if (candidate.data.conversion_type && candidate.data.conversion_type === current.data.conversion_type) score += 1;
return { candidate, score };
})
.sort((a, b) => b.score - a.score || b.candidate.data.pubDate.valueOf() - a.candidate.data.pubDate.valueOf())
.slice(0, 3)
.map(({ candidate }) => candidate);
}
