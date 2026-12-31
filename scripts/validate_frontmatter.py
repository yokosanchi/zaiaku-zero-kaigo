"""Fail clearly if any blog article has broken frontmatter.

Run before generation/publishing so one corrupted file (missing ---
delimiters, title, or pubDate) stops the workflow with the file names
instead of breaking the site build opaquely.
"""
import glob
import re
import sys

bad = []
for path in sorted(glob.glob('src/content/blog/*.md')):
    text = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if (
        not m
        or not re.search(r'^title:\s*\S', m.group(1), re.M)
        or not re.search(r"^pubDate:\s*['\"]?\d{4}-\d{2}-\d{2}", m.group(1), re.M)
    ):
        bad.append(path)

if bad:
    print('::error::Broken frontmatter (missing ---/title/pubDate): ' + ', '.join(bad))
    sys.exit(1)
print('Frontmatter OK for all articles')
