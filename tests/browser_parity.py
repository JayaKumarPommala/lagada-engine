"""Real Chromium checks against generated Python records. Run after scripts/build.py."""
import csv,json,sys,subprocess,time,logging,os,re,base64
from urllib.parse import urlsplit
from fractions import Fraction as F
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import lagadha
import lagadha_rules as rules
from lagadha_logging import configure_logging,get_logger,emit
configure_logging();log=get_logger('browser')
BASE='http://127.0.0.1:8765/docs/'
IN_MEMORY=os.getenv('LAGADHA_IN_MEMORY')=='1'
server=None if IN_MEMORY else subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','--directory',str(root/'public')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def open_page(page,url=BASE,*,fallback=False):
    """Normal CI uses HTTP. Local restricted-runtime mode loads built bytes directly."""
    if not IN_MEMORY:
        page.goto(url)
        return
    parts=urlsplit(url);name='corpus.html' if parts.path.endswith('corpus.html') else 'index.html'
    current=page.evaluate("document.documentElement.dataset.localDocument || ''")
    if current!=name:
        page.goto('about:blank')
        docs=root/'public'/'docs';html=(docs/name).read_text(encoding='utf-8')
        html=html.replace('<script src="layout.js"></script>','<script>'+ (docs/'layout.js').read_text(encoding='utf-8')+'</script>')
        html=re.sub(r'<script type="module" src="[^"]+"></script>','',html)
        page.set_content(html,wait_until='load')
        page.evaluate('(name)=>document.documentElement.dataset.localDocument=name',name)
        # Local-only data adapter: use generated CSV bytes for the preview, not network.
        if name=='index.html':
            data=(docs/'data'/'four_yuga_daily.csv').read_text(encoding='utf-8')
            page.evaluate("data=>{const original=window.fetch;window.fetch=(url,...args)=>String(url).endsWith('four_yuga_daily.csv')?Promise.resolve(new Response(data,{status:200})):original(url,...args)}",data)
        if not fallback:
            entry=docs/'ui'/('corpus.js' if name=='corpus.html' else 'atlas.js')
            module=entry.read_text(encoding='utf-8')
            for chunk in (docs/'ui'/'chunks').glob('*.js'):
                uri='data:text/javascript;base64,'+base64.b64encode(chunk.read_bytes()).decode('ascii')
                module=module.replace('./chunks/'+chunk.name,uri)
            page.add_script_tag(type='module',content=module)
            page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
    page.evaluate("h=>{location.hash=h}",parts.fragment)

def settle(page):
    page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")

def open_section(page,sid,fragment=None,*,fallback=False):
    open_page(page,BASE+'#'+(fragment or sid),fallback=fallback)
    expect(page.locator('#'+sid)).to_be_visible()
    page.wait_for_function("document.documentElement.dataset.cardLayoutReady==='true'")
    settle(page)

def layout_sweep(page,log):
    sections=page.locator('#atlas-main > section').evaluate_all('(es)=>es.map(e=>e.id)')
    assert len(sections)==32,sections
    checks=0
    for width in (1920,1440,1180,1024,820,768,560,390):
        page.set_viewport_size({'width':width,'height':900})
        for sid in sections:
            open_section(page,sid)
            assert page.locator('main > section:visible').count()==1,sid
            d=page.evaluate("""sid=>{const sec=document.getElementById(sid),R=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height}};return {width:innerWidth,scroll:document.documentElement.scrollWidth,section:R(sec),groups:[...sec.querySelectorAll('.flow-pack')].map(g=>({n:+g.dataset.columns,box:R(g),cards:[...g.children].map(R)})),wide:[...sec.querySelectorAll(':scope > [data-layout-role=wide]')].map(R),clipped:[...sec.querySelectorAll('.panel,.floating-card,.module-shell')].filter(e=>e.getBoundingClientRect().width>0&&e.scrollWidth>e.clientWidth+4&&!['auto','scroll'].includes(getComputedStyle(e).overflowX)).map(e=>e.querySelector('h3')?.textContent||e.id)}}""",sid)
            assert d['scroll']<=width+1,(width,sid,'page overflow',d['scroll'])
            assert not d['clipped'],(width,sid,'card clipping',d['clipped'])
            for g in d['groups']:
                n=g['n'];box=g['box'];cards=g['cards'];assert 1<=n<=len(cards),(width,sid,g)
                colwidth=(box['w']-(n-1)*16)/n;bottoms=[0]*n
                for c in cards:
                    col=bottoms.index(min(bottoms))
                    assert abs(c['w']-colwidth)<2 and c['h']>0,(sid,width,c,g)
                    assert abs(c['x']-box['x']-col*(colwidth+16))<2,(sid,width,'horizontal placement',c,g)
                    assert abs(c['y']-box['y']-bottoms[col])<2,(sid,width,'vertical placement',c,g)
                    bottoms[col]+=c['h']+16
                assert abs(box['h']-(max(bottoms)-16))<2,(sid,width,'group height',g)
            for wide in d['wide']:
                assert abs(wide['w']-d['section']['w'])<2,(sid,width,'wide squeezed',wide)
            checks+=1
    page.set_viewport_size({'width':1440,'height':900})
    open_section(page,'core');q=page.locator('#core .quantity-group > .metric').all();assert len(q)==4
    assert max(e.bounding_box()['y'] for e in q)-min(e.bounding_box()['y'] for e in q)<2
    for sid in ('wheel','kalacakra'):
        open_section(page,sid);a=page.locator('#'+sid+' .module-visual').bounding_box();b=page.locator('#'+sid+' .module-data').bounding_box()
        assert a and b and abs(a['y']-b['y'])<8 and abs(a['x']-b['x'])>200,(sid,a,b)
    open_section(page,'source-library');rows=page.locator('#source-library .reference-grid > .panel').all();assert len(rows)==4
    r=[e.bounding_box() for e in rows];assert max(x['x'] for x in r)-min(x['x'] for x in r)<2 and max(x['width'] for x in r)-min(x['width'] for x in r)<2
    open_section(page,'difficult-readings','y14-quarter');assert page.locator('#quarter-table tbody tr:visible').count()==4;assert page.locator('#y14-quarter').evaluate("e=>!e.closest('.flow-pack')")
    open_section(page,'exile');assert page.locator('#exile .flow-pack > [data-layout-role=card]').count()==4
    open_section(page,'rule-appendix');a=page.locator('#rule-appendix .appendix-shell').bounding_box();b=page.locator('#rule-appendix').bounding_box();assert abs(a['x']-b['x'])<2 and abs(a['width']-b['width'])<2
    emit(log,logging.INFO,'browser.layout.passed',sections=len(sections),viewports=8,checks=checks)

try:
    import urllib.request
    for i in range(0 if IN_MEMORY else 50):
        try:
            urllib.request.urlopen('http://127.0.0.1:8765/docs/',timeout=1).close()
            break
        except OSError: time.sleep(.1)
    expected=[]
    for d in range(7320):
        s=lagadha.state(d)
        expected.append([str(s['yuga']+1),s['day_in_yuga'],s['ayana'],s['rtu'],s['amanta'],s['paksha'],str(s['tithi']),s['tithi_fraction'],str(s['half_tithi_index']),s['moon_nak'],s['sun_nak'],s['elongation_deg']+'°',s['daylight_muhurta']])
    with sync_playwright() as p:
        browser=p.chromium.launch(**({"executable_path":os.environ["LAGADHA_CHROMIUM"],"args":["--no-sandbox"]} if os.getenv("LAGADHA_CHROMIUM") else {}))
        page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
        page.set_default_timeout(5000)
        page.set_default_navigation_timeout(10000)
        errors=[];failed_requests=[]
        page.on('response',lambda r:failed_requests.append(r.status) if r.url.startswith('http://127.0.0.1:8765/') and r.status>=400 else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        open_page(page)
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        expect(page.locator('#overview')).to_be_visible()
        assert page.locator('.research-card').count()==10
        assert page.locator('.research-card').first.locator('.research-icon svg').count()==1
        assert page.locator('.research-card').first.locator('.research-metric').inner_text()!=''
        assert page.locator('#atlas-nav .group-toggle[aria-expanded="true"]').count()==0
        def navigate(section):
            link=page.locator(f'#atlas-nav a[data-section="{section}"]')
            assert link.count()==1,(section,link.count())
            if page.locator('#menu-toggle').is_visible() and page.locator('#atlas-nav').is_hidden():
                page.locator('#menu-toggle').click()
            if not link.is_visible():
                link.locator('xpath=ancestor::div[@data-nav-group][1]').locator('.group-toggle').click()
            link.click()
            expect(page.locator(f'#{section}')).to_be_visible()
        navigate('wheel')
        expect(page.locator('#wheel')).to_be_visible()
        assert page.locator('#overview').is_hidden()
        expect(page.locator('#atlas-nav a[data-section="wheel"]')).to_have_attribute('aria-current','page')
        # Accordion only: starts closed, opening another group closes the first.
        assert page.get_by_role('button',name='Expand all',exact=True).count()==0
        assert page.get_by_role('button',name='Collapse all',exact=True).count()==0
        page.get_by_role('button',name='Rules Inventory',exact=True).first.click()
        expect(page.locator('#atlas-nav a[data-section="wheel"]')).to_be_hidden()
        expect(page.locator('#atlas-nav a[data-section="rule-inventory"]')).to_be_visible()
        assert page.locator('#atlas-nav .group-toggle[aria-expanded="true"]').count()==1
        page.get_by_role('button',name='Start here',exact=False).first.click()
        expect(page.locator('#atlas-nav a[data-section="wheel"]')).to_be_visible()
        page.locator('#nav-search').fill('Apollo')
        expect(page.locator('#atlas-nav a[href="#apollo-bidirectional"]')).to_be_visible()
        page.locator('#nav-search').fill('')
        assert page.locator('#atlas-nav .group-toggle[aria-expanded="true"]').count()==0
        page.locator('#atlas-nav [data-nav-group="Use cases"] .group-toggle').click()
        page.get_by_role('button',name='Subtopics for Worldwide events').click()
        expect(page.locator('#atlas-nav a[href="#apollo-bidirectional"]')).to_be_visible()
        page.locator('#atlas-nav [data-nav-group="Reference library"] .group-toggle').click()
        expect(page.locator('#atlas-nav a[href="#apollo-bidirectional"]')).to_be_hidden()
        page.get_by_role('button',name='Subtopics for PDFs, documents & authors').click()
        expect(page.locator('#atlas-nav a[href="#reference-authors"]')).to_be_visible()
        page.locator('#atlas-nav [data-nav-group="Use cases"] .group-toggle').click()
        expect(page.locator('#atlas-nav a[href="#apollo-bidirectional"]')).to_be_hidden()
        assert page.locator('#atlas-nav .group-toggle[aria-expanded="true"]').count()==1
        page.locator('#sidebar-width-toggle').click()
        expect(page.locator('#atlas-nav')).to_be_hidden()
        expect(page.locator('#sidebar-width-toggle')).to_be_visible()
        expect(page.locator('#sidebar-width-toggle')).to_have_attribute('aria-expanded','false')
        page.locator('#sidebar-width-toggle').click()
        expect(page.locator('#atlas-nav')).to_be_visible()
        # Exercise the actual UI update callback for every day, then compare rendered table cells.
        actual=page.evaluate("""() => {const result=[]; for(let d=0;d<7320;d++){const x=document.getElementById('day');x.value=String(d);x.dispatchEvent(new Event('input'));result.push([...document.querySelectorAll('#state tr td')].map(e=>e.textContent));}return result}""")
        for d,(a,e) in enumerate(zip(actual,expected)):
            assert a==e,(d,a,e)
        assert len(actual)==len(expected)
        emit(log,logging.INFO,'browser.calendar_parity.passed',states=len(actual),fields_per_state=13)
        layout_sweep(page,log)
        open_section(page,'patterns-arithmetic','correction-patterns')
        for y in (0,1,2,3,4,5,13,18,1000):
            page.locator('#correction-years').fill(str(y))
            c=12*y;m,r=divmod(c,30);h=2*r
            for key,value in [('omissions',6*y),('surplus',c),('months',m),('halves',h),('remainder',r),('binary',format(h,'06b'))]:
                assert page.locator('#correction-'+key).inner_text()==str(value),(y,key)
            from fractions import Fraction
            assert page.locator('#correction-duration').inner_text()==str(Fraction(r*61,62)),y
        page.locator('#correction-years').fill('-1')
        assert page.locator('#correction-error').inner_text()
        assert page.locator('#correction-surplus').inner_text()=='12000'
        page.locator('#correction-years').fill('13')
        assert not page.locator('#correction-error').inner_text()
        open_section(page,'patterns-metrology','pattern-cross-reckoning')
        for y in (0,1,3,5,13,18,1000):
            page.locator('#cross-years').fill(str(y))
            for n in (60,61,62,67):
                page.locator('#cross-system').select_option(str(n))
                length=Fraction(1830,n);count=Fraction(2*y,5)
                duration=Fraction(366*y,31);converted=duration/length
                r=(count%1)*length;cr=(converted%1)*length
                checks={'length':length,'count':count,'converted':converted,'count-duration':count*length,'duration':duration,'whole':count//1,'converted-whole':converted//1,'residual':r,'converted-residual':cr,'unit':r/12,'converted-unit':cr/12,'offset':6-r,'converted-offset':6-cr,'n-binary':format(n,'08b'),'shift-binary':format(n<<1,'08b'),'shift':n<<1,'base-unit':Fraction(61,n<<1)}
                for key,value in checks.items():
                    assert page.locator('#cross-'+key).inner_text()==str(value),(y,n,key)
        page.locator('#cross-years').fill('-1')
        assert page.locator('#cross-error').inner_text()
        page.locator('#cross-years').fill('13')
        page.locator('#cross-system').select_option('61')
        assert not page.locator('#cross-error').inner_text()
        navigate('patterns-arithmetic')
        expect(page.locator('#atlas-nav [data-nav-group="Patterns"]')).to_be_visible()
        pattern_categories=["Arithmetic","Modular","Binary","Metrology","Temporal","Symmetry","Textual","Diagnostics"]
        pattern_nav=page.locator('#atlas-nav [data-nav-group="Patterns"]')
        assert pattern_nav.locator('a[data-section] .nav-en').all_text_contents()==pattern_categories
        assert pattern_nav.locator('a').filter(has_text='Numerical architecture').count()==0
        assert pattern_nav.locator('a[data-section] .nav-sa[lang="sa-Deva"]').count()==8
        assert pattern_nav.locator('a[data-section] .nav-sa').all_text_contents()==["अङ्कगणितम्","शेषगणितम्","द्वयाधारगणना","मानपद्धतिः","कालसम्बन्धाः","सममितिः","पाठसम्बन्धाः","दोषपरीक्षणम्"]
        # Build must use a content-versioned entry URL (also for local in-memory mode).
        import hashlib
        from pathlib import Path
        built_docs=Path(__file__).resolve().parents[1]/'public'/'docs'
        for filename,entry in (('index.html','atlas.js'),('corpus.html','corpus.js')):
            version=hashlib.sha256((built_docs/'ui'/entry).read_bytes()).hexdigest()[:20]
            assert f'./ui/{entry}?v={version}' in (built_docs/filename).read_text(encoding='utf-8')

        for category in pattern_categories:
            sid='patterns-'+category.lower()
            navigate(sid)
            expect(page.locator('#'+sid)).to_be_visible()
            assert page.locator('#'+sid+' article[data-pattern-id]').count()>0
            for width in (1440,820,390):
                page.set_viewport_size({'width':width,'height':900})
                open_section(page,sid)
                for formula in page.locator('#'+sid+' .pattern-equation math').all():
                    z=formula.evaluate("""m=>{const r=m.getBoundingClientRect(),p=m.parentElement.getBoundingClientRect();return {w:r.width,h:r.height,available:p.width,scroll:m.parentElement.scrollWidth,client:m.parentElement.clientWidth}}""")
                    assert z['w']>0 and 0<z['h']<160,(sid,width,z)
                    assert z['w']<=z['available']+2 or z['scroll']>z['client'],(sid,width,z)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(sid,width)
            page.set_viewport_size({'width':1440,'height':900})

        assert page.locator('article[data-pattern-id]').count()==42
        open_section(page,'patterns-arithmetic','patterns')

        open_section(page,'wheel')
        print("old=page.locator('#state').inner_text()",flush=True)
        old=page.locator('#state').inner_text()
        page.locator('#day').fill('')
        assert page.locator('#day-validation').inner_text()
        assert page.locator('#state').inner_text()==old
        page.locator('#day').fill('7320')
        assert page.locator('#day-validation').inner_text()
        page.locator('#day').fill('183')
        assert not page.locator('#day-validation').inner_text()
        parsed=page.evaluate('''() => parseCSV('a,b\\n"a,b","c""d"\\n')''')
        assert parsed==[['a','b'],['a,b','c"d']]
        print("navigate('files')",flush=True)
        navigate('files')
        page.locator('#dataset').select_option('four_yuga_daily.csv')
        page.locator('#load').click()
        page.wait_for_function("document.getElementById('status').textContent.includes('7320 rows')")
        assert page.locator('#preview tr').count()==101
        print("navigate('difficult-readings')",flush=True)
        navigate('difficult-readings')
        assert page.locator('#quarter-table tbody tr').count()==4
        titles=page.locator('#difficult-readings .flow-pack > [data-layout-role=card] > h3, #y14-quarter > h3').all_text_contents()
        assert titles[0].startswith('Y30') and titles[1].startswith('R12') and titles[-1].startswith('Y14'),titles
        q=rules.y14_quarter_table()[1:]
        from math import floor
        def mixed(v):
            v=F(v); return str(floor(v))+{F(0):'',F(1,4):'¼',F(1,2):'½',F(3,4):'¾'}[v%1]
        quarter_expected=[[str(x['P']),mixed(lagadha.event('parvan',x['P'])),str(x['day_parts']),mixed(x['elapsed_lunar_sectors']),str(x['lunar_parts'])] for x in q]
        assert page.locator('#quarter-table tbody tr').evaluate_all("(rows)=>rows.map(r=>[...r.cells].map(c=>c.textContent))")==quarter_expected
        # Check chart selectors and rendered sequence against Python.
        print("navigate('javadi-visuva')",flush=True)
        navigate('javadi-visuva')
        for j in range(1,28):
            page.locator('#javadi-index').evaluate("(e,j)=>{e.value=j;e.dispatchEvent(new Event('input'))}",j)
            assert page.locator('#javadi-value').inner_text()==str(j)
        assert page.locator('#visuva-table tr').count()==11
        print("navigate('difficult-readings')",flush=True)
        navigate('difficult-readings')
        # Full-page width and table containment at desktop and mobile sizes.
        for width in (1440,768,390):
            page.set_viewport_size({'width':width,'height':900})
            box=page.locator('#y14-quarter').bounding_box()
            assert box['x']>=0 and box['x']+box['width']<=width+1,(width,box)
            assert page.locator('#quarter-table').evaluate("(e)=>e.parentElement.scrollWidth>=e.scrollWidth")
        # Verify mobile menu, selected content, deep links, and browser history.
        assert page.locator('#menu-toggle').is_visible()
        expect(page.locator('#atlas-nav')).to_be_hidden()
        page.locator('#menu-toggle').click()
        expect(page.locator('#atlas-nav')).to_be_visible()
        print("navigate('observations')",flush=True)
        navigate('observations')
        expect(page.locator('#observations')).to_be_visible()
        assert page.locator('#atlas-nav').is_hidden()
        expect(page.locator('#menu-toggle')).to_have_attribute('aria-expanded','false')
        page.set_viewport_size({'width':1440,'height':900})
        # R34 external evidence worksheet uses the same outcome as the Python predicate.
        page.locator('#obs-sun').fill('2025-01-29T07:11:00+05:30')
        page.locator('#obs-moon').fill('2025-01-29T07:14:00+05:30')
        page.locator('#obs-tithi').fill('30')
        page.locator('#obs-tol').fill('10')
        page.locator('#obs-run').click()
        assert 'fails caturdashi' in page.locator('#obs-result').inner_text()
        page.locator('#obs-tithi').fill('29')
        page.locator('#obs-tol').fill('')
        page.locator('#obs-run').click()
        assert 'after sunrise tolerance unspecified' in page.locator('#obs-result').inner_text()
        page.locator('#obs-sun').fill('2025-02-30T07:11:00+05:30')
        page.locator('#obs-run').click()
        assert 'Invalid input' in page.locator('#obs-result').inner_text()
        diag=page.evaluate('window.LagadhaDiagnostics.entries()')
        assert any(x['event']=='calendar.invalid_day' for x in diag)
        assert any(x['event']=='observation.invalid_input' for x in diag)
        assert not any(x['level']=='error' for x in diag),diag
        print("navigate('corpus')",flush=True)
        navigate('corpus')
        page.locator('#verse-filter').fill('Y14')
        assert page.locator('#verse-count').inner_text().endswith('of 81 records')
        navigate('philology')
        assert page.locator('.half-tithi-figure').bounding_box()['width']<=581
        navigate('source-library')
        assert page.locator('#reference-editions a').count()>=4
        print("navigate('rule-inventory')",flush=True)
        navigate('rule-inventory')
        assert page.locator('#rule-inventory article[data-rule-number]').count()==36
        assert page.locator('#rule-inventory article.derived-guide').count()==6
        assert page.locator('#rules-part-i').count()==0
        assert page.locator('#atlas-nav a[data-section="rules"]').count()==0
        assert page.locator('#rule-inventory a[href="corpus.html#Y37"]').count()>=1
        navigate('rule-appendix')
        assert page.locator('#appendix-table tbody tr').count()==36
        assert page.locator('#derived-appendix-table tbody tr').count()==6
        page.locator('#appendix-table a[href="#rule-25"]').first.click()
        expect(page.locator('#rule-inventory')).to_be_visible()
        expect(page.locator('#rule-25')).to_be_visible()
        assert '93 completed parvans' in page.locator('#rule-25 .worked-example').inner_text()
        assert page.locator('#rule-25 .math-formula math').count()==2
        assert page.locator('#rule-25 .math-formula mfrac').count()==1
        assert page.locator('#rule-25 .math-formula mo').all_text_contents().count('⌊')==1
        assert page.locator('#atlas-nav [data-nav-group="Calendrical rules"]').count()==0
        assert page.locator('#atlas-nav [data-nav-group="Rules Inventory"]').count()==1
        assert page.locator('#atlas-nav a').filter(has_text='All rules').count()==0
        assert page.locator('#atlas-nav [data-nav-group="Rules Inventory"] .sub-toggle').count()==0
        # Render geometry, not only markup: catch full-width fractions and vertically stacked tokens.
        def check_math(p,fallback_mode=False):
            open_section(p,'rule-inventory','rule-05',fallback=fallback_mode)
            expect(p.locator('#rule-05')).to_be_visible()
            for width in (1440,390):
                p.set_viewport_size({'width':width,'height':900})
                geometry=p.locator('#rule-05 .math-formula math').evaluate("""m=>{let r=x=>{const b=x.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height}};const f=m.querySelector('mfrac');return {math:r(m),tokens:[...m.children].map(r),fraction:r(f),numerator:r(f.firstElementChild),denominator:r(f.lastElementChild),line:r(m.parentElement)}}""")
                z=geometry
                assert z['fraction']['w']<z['math']['w']*.4,z
                assert z['numerator']['y']<z['denominator']['y'],z
                assert z['tokens'][0]['x']<z['tokens'][1]['x']<z['tokens'][2]['x']<z['tokens'][4]['x'],z
                assert z['math']['h']<110,z
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),width
            p.set_viewport_size({'width':1440,'height':900})
            open_section(p,'rule-inventory','rule-06',fallback=fallback_mode)
            expect(p.locator('#rule-06')).to_be_visible()
            for m in p.locator('#rule-06 .math-formula math').all():
                z=m.evaluate("m=>[...m.children].map(e=>{let b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]})")
                assert all(z[i][0]<z[i+1][0] for i in range(len(z)-1)),z
            open_section(p,'rule-inventory','rule-25',fallback=fallback_mode)
            expect(p.locator('#rule-25')).to_be_visible()
            z=p.locator('#rule-25 .math-formula math').last.evaluate("m=>{const r=e=>e.getBoundingClientRect();return [r(m).width,r(m.querySelector('mfrac')).width,r(m).height]}")
            assert z[1]<z[0]*.5 and z[2]<110,z
        print('check_math(page)',flush=True)
        check_math(page)
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        print("navigate('drift')",flush=True)
        navigate('drift')
        assert page.locator('#drift-results tbody tr').count()==4
        assert page.locator('#drift-results tbody tr').first.locator('td').last.inner_text()=='15.156200'
        page.locator('#drift-yugas').evaluate("e=>{e.value=1;e.dispatchEvent(new Event('input'))}")
        assert page.locator('#drift-count').inner_text()=='1'
        assert page.locator('#drift-results tbody tr').first.locator('td').last.inner_text()=='3.789050'
        # Every menu item must resolve to exactly one visible panel.
        for section in page.locator('#atlas-nav [data-section]').evaluate_all('(es)=>es.map(e=>e.dataset.section)'):
            navigate(section)
            expect(page.locator(f'#{section}')).to_be_visible()
            assert page.locator('main > section:visible').count()==1,section
        open_section(page,'world-use-cases','capability-boundary')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        expect(page.locator('#world-use-cases')).to_be_visible()
        expect(page.locator('#atlas-nav a[data-section="world-use-cases"]')).to_have_attribute('aria-current','page')
        navigate('core')
        page.go_back()
        expect(page.locator('#world-use-cases')).to_be_visible()
        print("open_page(page,BASE+'corpus.html')",flush=True)
        open_page(page,BASE+'corpus.html')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('.translation-text').count()==81
        assert page.locator('#corpus-nav a[href="index.html#corpus"]').count()==0
        page.get_by_role('button',name='संस्कृतम्',exact=True).click()
        expect(page.locator('#R1 .translation-column')).to_be_hidden()
        page.get_by_role('button',name='English',exact=True).click()
        expect(page.locator('#R1 .sanskrit-column')).to_be_hidden()
        page.get_by_role('button',name='Parallel',exact=True).click()
        expect(page.locator('#R1 .sanskrit-column')).to_be_visible()
        page.locator('#reader-recension').select_option('Y')
        expect(page.locator('#reader-count')).to_have_text('45 / 81 verses')
        page.locator('#reader-recension').select_option('all')
        page.locator('#reader-jump').select_option('Y14')
        page.wait_for_function("location.hash==='#Y14'")
        wanted=[f'R{i}' for i in range(1,37)]+[f'Y{i}' for i in range(1,5)]+['Y4-0']+[f'Y{i}' for i in range(5,43)]+['Y42-0','Y43']
        assert page.locator('[data-verse]').evaluate_all("(es)=>es.map(e=>e.dataset.verse)")==wanted
        expect(page.locator('#corpus-nav')).to_be_visible()
        page.set_viewport_size({'width':390,'height':844})
        expect(page.locator('#corpus-nav')).to_be_hidden()
        page.locator('#corpus-toggle').click()
        page.locator('#corpus-nav button').first.click()
        page.locator('#corpus-nav a[href="#yajus"]').click()
        assert page.locator('#corpus-nav').is_hidden()
        expect(page.locator('#Y1')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        emit(log,logging.INFO,'browser.react_ui.passed',translations=81)
        # Simulate branch-published HTML with no Vite assets: block module scripts without HTTP errors.
        print('fallback=browser.new_page',flush=True)
        fallback=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
        fallback.set_default_timeout(5000)
        fallback.set_default_navigation_timeout(10000)
        fallback.route('**/ui/**',lambda route:route.fulfill(status=200,content_type='application/javascript',body=''))
        open_page(fallback,BASE,fallback=True)
        fallback.wait_for_function("document.documentElement.dataset.fallbackReady==='true'")
        assert fallback.locator('#atlas-nav .group-toggle[aria-expanded="true"]').count()==0
        fallback.locator('#atlas-nav [data-nav-group="Start here"] .group-toggle').click()
        fallback.locator('#atlas-nav a[data-section="wheel"]').click()
        expect(fallback.locator('#wheel')).to_be_visible()
        fallback.locator('#atlas-nav [data-nav-group="Use cases"] .group-toggle').click()
        expect(fallback.locator('#atlas-nav a[data-section="wheel"]')).to_be_hidden()
        fallback.get_by_role('button',name='Subtopics for Worldwide events').click()
        fallback.locator('#atlas-nav a[href="#apollo-bidirectional"]').click()
        expect(fallback.locator('#world-use-cases')).to_be_visible()
        fallback.locator('#sidebar-width-toggle').click()
        expect(fallback.locator('#atlas-nav')).to_be_hidden()
        fallback.locator('#sidebar-width-toggle').click()
        expect(fallback.locator('#atlas-nav')).to_be_visible()
        fallback.set_viewport_size({'width':390,'height':844})
        fallback.locator('#menu-toggle').click()
        fallback.locator('#atlas-nav [data-nav-group="Start here"] .group-toggle').click()
        fallback.locator('#atlas-nav a[data-section="core"]').click()
        expect(fallback.locator('#core')).to_be_visible()
        expect(fallback.locator('#atlas-nav')).to_be_hidden()
        check_math(fallback,True)
        fallback.close()
        emit(log,logging.INFO,'browser.navigation_fallback.passed')
        assert not errors,errors
        assert not failed_requests,failed_requests
        emit(log,logging.INFO,'browser.validation.passed',runtime_errors=len(errors),failed_http_responses=len(failed_requests))
        browser.close()
    print('PASS: 7,320 rendered browser states vs Python (13 fields each), Y14 table, chart controls, responsive containment and canonical corpus order, sidebar navigation, responsive menu, deep links and browser history')
except Exception as exc:
    emit(log,logging.ERROR,'browser.validation.failed',error_type=type(exc).__name__)
    raise
finally:
    if server:
        server.terminate()
        server.wait()
