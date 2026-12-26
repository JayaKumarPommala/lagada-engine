"""Attach Vite's React entry bundles to staged static research pages and reseal manifest."""
from pathlib import Path
import json,hashlib,sys,logging
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from lagadha_logging import configure_logging,get_logger,stage,emit
configure_logging();log=get_logger('frontend')
def main():
    public=root/'public';docs=public/'docs'
    for name,entry in [('index.html','atlas.js'),('corpus.html','corpus.js')]:
        target=docs/name
        assert (docs/'ui'/entry).is_file(),entry
        text=target.read_text(encoding='utf-8')
        marker='<!-- Vite UI entry is injected into the staged Pages build. -->'
        assert text.count(marker)==1,name
        # A stable entry filename is needed by local tools, but its URL must change
        # whenever its bytes change so an old cached menu cannot override fresh HTML.
        version=hashlib.sha256((docs/'ui'/entry).read_bytes()).hexdigest()[:20]
        target.write_text(text.replace(marker,f'<script type="module" src="./ui/{entry}?v={version}"></script>'),encoding='utf-8')
    manifest={str(p.relative_to(public)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(public.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (public/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    emit(log,logging.INFO,'frontend.bundled',files=len(manifest),entries=2)
if __name__=='__main__':
    with stage(log,'vite_frontend_finalize'):main()
