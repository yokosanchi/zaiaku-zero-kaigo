// Category eyecatch photos (Unsplash, warm home/family scenes).
// Each category pool has 10 distinct photos; no photo is shared between pools.
const POOLS = {
  '施設入所の罪悪感': ['1761839257513-a921710a4291','1658632302217-984d432b4d38','1758691031036-5b7b635e30b8','1758686253692-2d6921de12dd','1702648156180-25d8be9c9527','1758691031410-13bd745df928','1493809842364-78817add7ffb','1484154218962-a197022b5858','1519710164239-da123dc03ef4','1758691031525-13a4a5a3a23f'],
  '認知症介護の罪悪感': ['1758691031132-1e6ef88521f0','1758691031787-90867cb6fb2c','1791318554846-1d93c8657f0f','1762955911431-4c44c7c3f408','1762955913084-96ea3f986468','1765896387377-e293914d1e69','1416879595882-3373a0480b5b','1466692476868-aef1dfb1e735','1490750967868-88aa4486c946','1758691031798-3f14294143fd'],
  '在宅サービス利用の罪悪感': ['1544164559-90f4302d5142','1763631049892-e5d655429965','1625690987114-86f5af994b49','1584515933487-779824d29309','1773234005378-ceebf3c877b9','1544027993-37dbfe43562a','1593113598332-cd288d649433','1516307365426-bea591f05011','1575467678930-c7acd65d6470','1547425260-76bcadfb4f2c'],
  '介護離職・仕事との両立': ['1758686254493-7b3e49a8f325','1758686253992-62c9c69dfe61','1758686254525-2c5e9698e478','1573497019940-1c28c88b4f3e','1499750310107-5fef28a66643','1522202176988-66273c2fd55f','1543269865-cbf427effbad','1453614512568-c4024d13c247','1495474472287-4d71bcdd2085','1522708323590-d24dbb6b0267'],
  '家族関係・負担の偏り': ['1763631045896-04d2e60048ae','1641135309090-635897be4dd3','1554331292-735256644d5f','1511895426328-dc8714191300','1469571486292-0ba58a3f068b','1529156069898-49953e39b3ac','1547592180-85f173990554','1556910103-1c02745aae4d','1466637574441-749b8f19452f','1490645935967-10de6ba17061'],
  '自分を大切にする罪悪感': ['1758686254555-9bcaba0dd46d','1544787219-7f47ccb76574','1498804103079-a6351b050096','1506126613408-eca07ce68773','1544367567-0f2fcb009e0b','1515377905703-c4788e51af15','1540555700478-4be289fbecef','1441974231531-c6227db76b6e','1472214103451-9374bd1d798e','1559234938-b60fff04894d'],
};
const FALLBACK = [...new Set(Object.values(POOLS).flat())];
function hash(s) { let h = 0; for (const c of String(s || '')) h = (h * 31 + c.codePointAt(0)) >>> 0; return h; }
const url = (id, width) => `https://images.unsplash.com/photo-${id}?auto=format&fit=crop&w=${width}&q=80`;
export function eyecatchUrl(category, slug, width = 1200, offset = 0) {
  const pool = POOLS[category] || FALLBACK;
  return url(pool[(hash(slug) + offset) % pool.length], width);
}
// Deterministic assignment in display order: start from each slug's hashed
// photo, then walk its pool (then all pools) to the first unused photo, so
// cards shown together on one page never repeat the same photo.
export function assignEyecatches(items, width = 640, excludeUrls = []) {
  const used = new Set(excludeUrls.map((u) => String(u).match(/photo-([0-9]+-[a-z0-9]+)/)?.[1]).filter(Boolean));
  return items.map(({ category, slug }) => {
    const pool = POOLS[category] || FALLBACK;
    const start = hash(slug) % pool.length;
    let id = null;
    for (let i = 0; i < pool.length && !id; i++) {
      const candidate = pool[(start + i) % pool.length];
      if (!used.has(candidate)) id = candidate;
    }
    if (!id) {
      const allStart = hash(slug) % FALLBACK.length;
      for (let i = 0; i < FALLBACK.length && !id; i++) {
        const candidate = FALLBACK[(allStart + i) % FALLBACK.length];
        if (!used.has(candidate)) id = candidate;
      }
    }
    if (!id) { const recent = [...used].slice(-12); used.clear(); recent.forEach((x) => used.add(x)); for (let i = 0; i < FALLBACK.length && !id; i++) { const c = FALLBACK[(hash(slug) + i) % FALLBACK.length]; if (!used.has(c)) id = c; } } id = id || pool[start];
    used.add(id);
    return url(id, width);
  });
}
