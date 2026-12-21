"""Validate and package the G36 deliverables without private records or signatures."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT.parent / 'deliverables'
SKIP_DIRS = {'node_modules', '__pycache__', '.git', '.venv'}
SKIP_RENV_SUBDIRS = {'library', 'staging', 'python'}
SKIP_FILES = {'.DS_Store', 'G36_manifest.csv', 'GXX_manifest.csv'}


class Links(HTMLParser):
    """Collect local href and src links from HTML elements."""

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'a' and 'href' in attrs_dict:
            self.links.append(attrs_dict['href'])
        if tag in {'script', 'img'} and 'src' in attrs_dict:
            self.links.append(attrs_dict['src'])


def classify_purpose(parts: tuple[str, ...], filename: str) -> str:
    """Map a relative file path to its manifest purpose label."""
    if parts[0] == 'data':
        return 'official data or deterministic derived data'
    if parts[0] in {'src', 'analysis', 'tests'} or filename == 'app.py':
        return 'source code and validation'
    if 'report' in parts:
        return 'research report'
    if 'slides' in parts:
        return 'presentation slides'
    if 'media' in parts:
        return 'recording materials; no completed student video'
    if parts[0] == 'G36':
        return 'website and reproducibility package'
    return 'documentation, environment, license or evidence'


def main():
    parser_cli = argparse.ArgumentParser(description='Validate links, rebuild G36_manifest.csv, and build final ZIP.')
    parser_cli.add_argument('--version', default='rc-v1.0', help='Version label recorded in G36_manifest.csv')
    args = parser_cli.parse_args()

    DEST.mkdir(exist_ok=True)
    html = (ROOT / 'G36/index.htm').read_text(encoding='utf-8')
    link_parser = Links()
    link_parser.feed(html)
    missing = []
    for link in link_parser.links:
        if not link or link.startswith(('#', 'https:', 'http:', 'mailto:', 'data:')):
            continue
        path = (ROOT / 'G36' / unquote(urlparse(link).path)).resolve()
        if not path.exists():
            missing.append(link)
    if missing:
        raise ValueError(f'Broken local links: {missing}')

    # The standalone copy embeds the JS library and replaces local-file buttons.
    js = (ROOT / 'G36/assets/plotly.min.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
    standalone = html.replace('<script src="assets/plotly.min.js"></script>', '<script>' + js + '</script>')
    standalone = re.sub(
        r'<div class="downloads">.*?</div>',
        '<div class="downloads"><a href="slides/G36_Slides.html">簡報</a></div><p>程式、原始資料、Word／PDF、完整教學與測試，請下載固定版 115-1_StatSoft_G36_Final_v1.zip；解壓縮後開啟 G36/index.htm。</p>',
        standalone,
        count=1,
        flags=re.S,
    )
    (DEST / 'YouBike_Dashboard.html').write_text(standalone, encoding='utf-8')
    for name in ['G36_Report.docx', 'G36_Report.pdf']:
        if (ROOT / 'G36/report' / name).exists():
            shutil.copy2(ROOT / 'G36/report' / name, DEST / name)

    rows = []
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        parts = rel.parts
        if any(x in parts for x in SKIP_DIRS):
            continue
        if len(parts) >= 2 and parts[0] == 'renv' and parts[1] in SKIP_RENV_SUBDIRS:
            continue
        if p.name in SKIP_FILES or p.suffix == '.part':
            continue
        rows.append({
            'filename': p.name,
            'relative_path': str(rel),
            'purpose': classify_purpose(parts, p.name),
            'version': args.version,
            'scope': 'public',
            'bytes': p.stat().st_size,
            'sha256': hashlib.file_digest(p.open('rb'), 'sha256').hexdigest(),
        })

    manifest_path = ROOT / 'G36_manifest.csv'
    with manifest_path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    out = DEST / '115-1_StatSoft_G36_Final_v1.zip'
    stored_suffixes = {'.zip', '.png', '.pdf', '.docx', '.pptx'}
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for row in rows:
            p = ROOT / row['relative_path']
            mode = zipfile.ZIP_STORED if p.suffix.lower() in stored_suffixes else zipfile.ZIP_DEFLATED
            z.write(p, row['relative_path'], compress_type=mode)
        z.write(manifest_path, 'G36_manifest.csv')

    with zipfile.ZipFile(out) as z:
        if z.testzip() is not None:
            raise ValueError('ZIP integrity failed')
        names = set(z.namelist())
        if 'G36/index.htm' not in names:
            raise ValueError('Missing entry point G36/index.htm')
        if 'G36_manifest.csv' not in names:
            raise ValueError('Missing manifest G36_manifest.csv')

    print(json.dumps({
        'file_count': len(rows) + 1,
        'local_links': 'passed',
        'zip_size_mb': round(out.stat().st_size / (1024 * 1024), 2),
        'artifacts': [
            {'name': p.name, 'bytes': p.stat().st_size, 'sha256': hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()}
            for p in sorted(DEST.iterdir()) if p.is_file()
        ],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
