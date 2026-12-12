"""Validate and package the reviewed technical draft. No publication or signatures."""
from pathlib import Path
import csv,hashlib,json,re,shutil,zipfile
from html.parser import HTMLParser
from urllib.parse import unquote,urlparse

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT.parent/"deliverables"

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a' and 'href' in attrs:self.links.append(attrs['href'])
        if tag=='script' and 'src' in attrs:self.links.append(attrs['src'])

def main():
    DEST.mkdir(exist_ok=True)
    html=(ROOT/'GXX/index.htm').read_text(encoding='utf-8')
    parser=Links();parser.feed(html)
    missing=[]
    for link in parser.links:
        if not link or link.startswith(('#','https:','http:','mailto:')):continue
        path=(ROOT/'GXX'/unquote(urlparse(link).path)).resolve()
        if not path.exists():missing.append(link)
    if missing:raise ValueError(f'Broken local links: {missing}')
    # The standalone copy embeds the JS library and replaces local-file buttons.
    js=(ROOT/'GXX/assets/plotly.min.js').read_text(encoding='utf-8').replace('</script','<\\/script')
    standalone=html.replace('<script src="assets/plotly.min.js"></script>','<script>'+js+'</script>')
    standalone=re.sub(r'<div class="downloads">.*?</div>',
        '<div class="downloads"><a href="https://chatgpt.com/space/page_e0d21d0819e48191ad2658898254bef2">可編輯簡報</a></div><p>程式、原始資料、Word／PDF、完整教學與測試，請下載本對話的 YouBike_Project.zip；解壓縮後開啟 GXX/index.htm。</p>',standalone,count=1,flags=re.S)
    (DEST/'YouBike_Dashboard.html').write_text(standalone,encoding='utf-8')
    for name in ['YouBike_Report.docx','YouBike_Report.pdf']:
        shutil.copy2(ROOT/'GXX/report'/name,DEST/name)
    rows=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(ROOT)
        if any(x in rel.parts for x in ['node_modules','__pycache__','.git','.venv']) or p.suffix=='.part':continue
        if p.name=='GXX_manifest.csv':continue
        if rel.parts[0]=='data':purpose='official data or deterministic derived data'
        elif rel.parts[0] in ['src','analysis','tests'] or p.name=='app.py':purpose='source code and validation'
        elif 'report' in rel.parts:purpose='research report draft'
        elif 'media' in rel.parts:purpose='recording materials; no completed student video'
        else:purpose='documentation, environment, interface or evidence'
        rows.append({'filename':p.name,'relative_path':str(rel),'purpose':purpose,'version':'draft-v0.1',
            'scope':'review before course publication','bytes':p.stat().st_size,
            'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()})
    with (ROOT/'GXX_manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    out=DEST/'YouBike_Project.zip'
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for row in rows:
            p=ROOT/row['relative_path']
            mode=zipfile.ZIP_STORED if p.suffix.lower() in ['.zip','.png','.pdf','.docx'] else zipfile.ZIP_DEFLATED
            z.write(p,'YouBike_Project/'+row['relative_path'],compress_type=mode)
        z.write(ROOT/'GXX_manifest.csv','YouBike_Project/GXX_manifest.csv')
    with zipfile.ZipFile(out) as z:
        if z.testzip() is not None:raise ValueError('ZIP integrity failed')
        if 'YouBike_Project/GXX/index.htm' not in z.namelist():raise ValueError('Missing entry point')
    print(json.dumps({'file_count':len(rows)+1,'local_links':'passed','artifacts':[
        {'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()}
        for p in sorted(DEST.iterdir()) if p.is_file()]},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
