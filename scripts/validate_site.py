"""Validate generated local links, unique IDs, hashes and publish boundary."""
import sys,json,hashlib,logging
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from lagadha_logging import configure_logging,get_logger,emit,stage
configure_logging()
log=get_logger('site_integrity')
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.append(a['id'])
        for k in ('href','src'):
            if a.get(k):self.links.append(a[k])
def main():
    public=root/'public'
    manifest=json.loads((public/'manifest.json').read_text())
    actual={str(p.relative_to(public)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(public.rglob('*')) if p.is_file() and p!=public/'manifest.json'}
    assert manifest==actual,'manifest mismatch'
    assert not any((public/x).exists() for x in ('src','tests','research','logs')),'implementation or logs exposed'
    pages={}
    for path in public.rglob('*.html'):
        p=Page();p.feed(path.read_text(encoding='utf-8'));pages[path.resolve()]=p
        assert len(p.ids)==len(set(p.ids)),f'duplicate ID in {path.relative_to(public)}'
    count=0
    for path,p in pages.items():
        for link in p.links:
            u=urlsplit(link)
            if u.scheme or u.netloc:continue
            target=(public/u.path.lstrip('/') if u.path.startswith('/') else path.parent/unquote(u.path)).resolve() if u.path else path
            if target.is_dir():target=target/'index.html'
            assert target.is_relative_to(public.resolve()),'local link escapes publication'
            assert target.is_file(),f'missing local link: {path.relative_to(public)} -> {link}'
            if u.fragment and target in pages:assert unquote(u.fragment) in pages[target].ids,f'missing fragment: {link}'
            count+=1
    emit(log,logging.INFO,'site.integrity.passed',files=len(actual),html_pages=len(pages),local_links=count)
    print(f'PASS: {len(actual)} manifest hashes, {count} local links, {len(pages)} HTML files; no implementation/log directories')
if __name__=='__main__':
    with stage(log,'site_integrity'):main()
