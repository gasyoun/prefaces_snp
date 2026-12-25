import sys, os, re, glob
from datetime import date
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.environ.get('DICT', 'snp')
REPO_BLOB = 'https://github.com/gasyoun/prefaces_snp/blob/main/prefaces'
TODAY = date.today().strftime('%d-%m-%Y')
BYLINE_RE = re.compile(r'^_Dr\. M[āa]rcis Gas[ūu]ns_\s*$')
# (suffix, outfile, doc title, page-word, src-word)
# SNP source language is English, so the base .md is the English edition (no .en.md files).
LANGS = {
  'src': ('.md',    f'{CODE}pref_all.en.md', 'Front matter — complete (English, source language)', 'Page',     'Source (scan)'),
  'ru':  ('.ru.md', f'{CODE}pref_all.ru.md', 'Предварительные материалы — полностью (русский)',    'Страница', 'Источник (скан)'),
}
def split(text):  # drop byline furniture + YAML block + first H1; return (meta, body)
    # Since the H4092 byline pass (87a0c6d) page files open with a `_Created: …_` line
    # BEFORE the `---` fence, and close with a `_Dr. Mārcis Gasūns_` footer. Detect the
    # fence pair anywhere in the preamble so meta parsing survives the byline (bughunt
    # 25-12-2026: the old `L[0]=='---'` check silently dropped all metadata and leaked
    # the YAML block into the combined body).
    meta = {}; L = text.splitlines(); i = 0
    start = next((j for j, x in enumerate(L) if x.strip() == '---'), None)
    if start is not None:
        j = start + 1
        while j < len(L) and L[j].strip() != '---':
            m = re.match(r'\s*([A-Za-z_]+):\s*(.*)$', L[j])
            if m: meta[m.group(1)] = m.group(2).strip()
            j += 1
        if j < len(L):  # closing fence found: it really was a YAML block
            i = j + 1
    while i < len(L) and not L[i].strip(): i += 1
    if i < len(L) and L[i].lstrip().startswith('# '): i += 1
    while i < len(L) and not L[i].strip(): i += 1
    body = L[i:]
    while body and (not body[-1].strip() or BYLINE_RE.match(body[-1].strip())):
        body.pop()  # trailing blank lines + estate byline footer are file furniture
    return meta, '\n'.join(body).rstrip()
def slug(s):
    # Mirror github-slugger: drop punctuation, keep every space as its own hyphen.
    # `\s+` collapsing produced `page-01-…` where GitHub renders `page-01--…` (the
    # em dash leaves two adjacent spaces), so every regenerated TOC link was dead
    # (bughunt 25-12-2026, verified against live GitHub anchors).
    s=re.sub(r'[^\w\s-]','',s.lower().strip(),flags=re.UNICODE)
    return s.replace(' ', '-')
pages = sorted(glob.glob(os.path.join(HERE, f'{CODE}pref[0-9][0-9].md')))
for lang,(suf,outname,title,pw,srcw) in LANGS.items():
    out=[f'_Created: {TODAY} · Last updated: {TODAY}_\n', f'# {title}\n',
         f'Per-page files: `{CODE}prefNN{suf}`. Index: [README.md]({REPO_BLOB}/README.md).\n', '## Contents\n']
    body=[]
    for de in pages:
        nn=re.search(r'(\d\d)\.md$', de).group(1)
        src=de[:-3]+suf if suf!='.md' else de
        if not os.path.exists(src): continue
        meta,txt=split(open(src,encoding='utf-8').read())
        h=f'{pw} {nn} — {meta.get("source_page","")} (vol. {meta.get("volume","?")})'
        out.append(f'- [{h}](#{slug(h)})')
        txt=re.sub(r'(?m)^(#{1,5})(\s)', r'#\1\2', txt)
        body.append(f'\n---\n\n## {h}\n\n<sub>{srcw}: [{meta.get("source_scan","")}]({meta.get("source_url","")})</sub>\n\n{txt}\n')
    open(os.path.join(HERE,outname),'w',encoding='utf-8').write('\n'.join(out+body).rstrip()+'\n\n_Dr. Mārcis Gasūns_\n')
    print('wrote', outname)
