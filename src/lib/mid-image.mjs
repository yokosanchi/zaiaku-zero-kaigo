// Insert one same-theme photo mid-article for long articles only.
import { eyecatchUrl } from './eyecatch.mjs';
export default function midImage() {
  return (tree, file) => {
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
