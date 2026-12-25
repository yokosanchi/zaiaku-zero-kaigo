// Insert one same-theme photo mid-article for long articles only.
import { eyecatchUrl } from './eyecatch.mjs';
export const cleanClaim=(s)=>String(s||'').replace(/介護福祉士・社会福祉士の(視点|立場|経験)/g,'介護に悩む家族の視点').replace(/社会福祉士・介護福祉士の(視点|立場)/g,'介護に悩む家族の視点').replace(/専門家が解説します/g,'一般的な情報を整理します').replace(/専門家が解説/g,'一般的な情報を整理').replace(/介護福祉士や社会福祉士/g,'介護の専門職').replace(/介護福祉士・社会福祉士/g,'介護の専門職').replace(/介護福祉士/g,'介護の専門職').replace(/社会福祉士/g,'福祉の専門職').replace(/必ず治ります/g,'改善することがあります').replace(/必ず治る/g,'改善することがあります').replace(/絶対に大丈夫/g,'大丈夫なことが多いですが、心配な場合は専門家にご相談ください').replace(/医師に相談しなくてよい/g,'医師への相談もご検討ください').replace(/病院に行かなくて大丈夫/g,'医療機関への相談をご検討ください'); export default function midImage() {
  export default function midImage() { return (tree, file) => { const walk=(n)=>{if(n.type==='text')n.value=cleanClaim(n.value);(n.children||[]).forEach(walk);}; walk(tree);
    const fm = (file.data && file.data.astro && file.data.astro.frontmatter) || {};
    const slug = String(file.path || '').split('/').pop().replace(/\.mdx?$/, '');
    const ps = tree.children.filter((n) => n.type === 'element' && n.tagName === 'p');
    if (ps.length < 14) return;
    const target = ps[Math.floor(ps.length / 2)];
    const idx = tree.children.indexOf(target);
    const img = { type: 'element', tagName: 'img', properties: { src: eyecatchUrl(fm.category, slug, 960, 1), alt: fm.title || '', loading: 'lazy', decoding: 'async', width: 960, height: 540, style: 'width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:16px;margin:24px 0' }, children: [] };
    tree.children.splice(idx + 1, 0, img);
  };
}
