// Category eyecatch photos (Unsplash). Deterministic per slug.
const u = (id) => `photo-${id}`;
const POOLS = {
  '施設入所の罪悪感': [u('1761839257513-a921710a4291'), u('1658632302217-984d432b4d38'), u('1758691031036-5b7b635e30b8')],
  '認知症介護の罪悪感': [u('1758691031132-1e6ef88521f0'), u('1758691031787-90867cb6fb2c'), u('1791318554846-1d93c8657f0f')],
  '在宅サービス利用の罪悪感': [u('1544164559-90f4302d5142'), u('1763631049892-e5d655429965'), u('1625690987114-86f5af994b49')],
  '介護離職・仕事との両立': [u('1758686254493-7b3e49a8f325'), u('1758686253992-62c9c69dfe61'), u('1758686254525-2c5e9698e478')],
  '家族関係・負担の偏り': [u('1763631045896-04d2e60048ae'), u('1641135309090-635897be4dd3'), u('1554331292-735256644d5f')],
  '自分を大切にする罪悪感': [u('1758686254555-9bcaba0dd46d'), u('1761839257513-a921710a4291'), u('1758691031787-90867cb6fb2c')],
};
const FALLBACK = Object.values(POOLS).flat();
function hash(s) { let h = 0; for (const c of String(s || '')) h = (h * 31 + c.codePointAt(0)) >>> 0; return h; }
export function eyecatchUrl(category, slug, width = 1200, offset = 0) {
  const pool = POOLS[category] || FALLBACK;
  const id = pool[(hash(slug) + offset) % pool.length];
  return `https://images.unsplash.com/${id}?auto=format&fit=crop&w=${width}&q=80`;
}
