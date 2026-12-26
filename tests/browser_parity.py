"""Real Chromium checks against generated Python records. Run after scripts/build.py."""
import csv,json,sys,subprocess,time,logging
from fractions import Fraction as F
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import lagadha
import lagadha_rules as rules
from lagadha_logging import configure_logging,get_logger,emit
configure_logging();log=get_logger('browser')
server=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','--directory',str(root/'public')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    import urllib.request
    for i in range(50):
        try:
            urllib.request.urlopen('http://127.0.0.1:8765/docs/',timeout=1).close()
            break
        except OSError: time.sleep(.1)
    expected=[]
    for d in range(7320):
        s=lagadha.state(d)
        expected.append([str(s['yuga']+1),s['day_in_yuga'],s['ayana'],s['rtu'],s['amanta'],s['paksha'],str(s['tithi']),s['tithi_fraction'],str(s['half_tithi_index']),s['moon_nak'],s['sun_nak'],s['elongation_deg']+'°',s['daylight_muhurta']])
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':900})
        errors=[];failed_requests=[]
        page.on('response',lambda r:failed_requests.append(r.status) if r.url.startswith('http://127.0.0.1:8765/') and r.status>=400 else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8765/docs/')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('main > section:visible').count()==1
        assert page.locator('#overview').is_visible()
        page.wait_for_function("document.documentElement.dataset.cardLayoutReady==='true'")
        for sec in ['kalacakra','exile','drift','difficult-readings','critical-apparatus','observations','world-use-cases','source-library','rule-appendix']:
            el=page.locator(f'#{sec}')
            if el.count():
                grids=el.locator(':scope > .card-grid').count()
                panels=el.locator(':scope > .card-grid > .panel').count()
                if grids:
                    assert panels>=2,(sec,panels)
        page.goto('http://127.0.0.1:8765/docs/corpus.html')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('.verse-columns').count()==81
        for v in page.locator('.verse-columns').all():
            assert v.bounding_box()['width']>300

        # Return to the atlas before testing atlas-specific layout modules.
        page.goto('http://127.0.0.1:8765/docs/#overview')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        page.wait_for_function("document.documentElement.dataset.cardLayoutReady==='true'")
        expect(page.locator('#overview')).to_be_visible()

        page.goto('http://127.0.0.1:8765/docs/#core')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        expect(page.locator('#core .quantity-group')).to_be_visible()
        assert page.locator('#core .quantity-group > .metric').count()==4
        page.goto('http://127.0.0.1:8765/docs/#wheel')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#wheel .split-module').count()==1
        page.goto('http://127.0.0.1:8765/docs/#kalacakra')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#kalacakra .split-module').count()==1
        page.goto('http://127.0.0.1:8765/docs/#rule-appendix')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        expect(page.locator('#rule-appendix .appendix-shell')).to_be_visible()
        assert page.locator('#rule-appendix #appendix-table').count()==1
        page.goto('http://127.0.0.1:8765/docs/#source-library')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#source-library .reference-grid > .panel').count()==4
        page.goto('http://127.0.0.1:8765/docs/#deficit')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#deficit .compact-grid > .panel, #deficit .compact-grid > .floating-card').count()==2
        page.goto('http://127.0.0.1:8765/docs/#observations')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#observations .compact-grid > .panel, #observations .compact-grid > .floating-card').count()==2
        page.goto('http://127.0.0.1:8765/docs/#javadi-visuva')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#javadi-visuva .javadi-masonry .floating-card').count()==2
        page.goto('http://127.0.0.1:8765/docs/#difficult-readings')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('#difficult-readings #y14-quarter .quarter-table').count()==1
        for width in (1440,1024,390):
            page.set_viewport_size({'width':width,'height':900})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),width
        assert page.locator('#exile .usecase-masonry .floating-card').count()==4
        assert page.locator('#completion .audit-masonry .floating-card').count()>=6
        assert page.locator('#difficult-readings .reading-masonry .floating-card').count()>=2
        assert page.locator('#exile .usecase-result').count()==1
        # Natural-height audit: no floating card may have a forced full-row height.
        # Content-aware layout invariants: natural height, readable width, no artificial row stretching.
        layout_targets=[
            '#exile .floating-card',
            '#completion .floating-card',
            '#difficult-readings .floating-card',
            '#javadi-visuva .floating-card',
            '#drift .panel',
            '#critical-apparatus .panel, #critical-apparatus .floating-card',
            '#observations .floating-card'
        ]
        target_routes={
            '#exile':'#exile',
            '#completion':'#completion',
            '#difficult-readings':'#difficult-readings',
            '#javadi-visuva':'#javadi-visuva',
            '#drift':'#drift',
            '#critical-apparatus':'#critical-apparatus',
            '#observations':'#observations'
        }
        for width in (1440, 1180, 1024, 820, 560, 390):
            page.set_viewport_size({'width':width,'height':900})
            for selector in layout_targets:
                route=target_routes[selector.split(' ')[0]]
                page.goto('http://127.0.0.1:8765/docs/'+route)
                page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
                page.wait_for_function("document.documentElement.dataset.cardLayoutReady==='true'")
                els=page.locator(selector).all()
                assert els,(selector,width,'no elements')
                for el in els:
                    box=el.bounding_box()
                    assert box and box['width']>0 and box['height']>0,(selector,width,box)
                    if width>=820 and box['width']<220:
                        raise AssertionError((selector,width,box))
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(selector,width)

        # Masonry cards should not be artificially equalized by the first/second card.
        page.set_viewport_size({'width':1440,'height':900})
        natural_groups={
            '#exile .floating-card':'#exile',
            '#completion .floating-card':'#completion',
            '#difficult-readings .floating-card':'#difficult-readings',
            '#javadi-visuva .floating-card':'#javadi-visuva'
        }
        for selector,route in natural_groups.items():
            page.goto('http://127.0.0.1:8765/docs/'+route)
            page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
            page.wait_for_function("document.documentElement.dataset.cardLayoutReady==='true'")
            hs=[]
            for x in page.locator(selector).all():
                box=x.bounding_box()
                assert box,(selector,route,'hidden card')
                hs.append(box['height'])
            if len(hs)>=3:
                # Natural content height should be allowed to differ; reject a forced one-size row.
                assert max(hs)-min(hs)>4, (selector,hs)

        # Measure computed column width rather than relying only on media-query labels.
        for width in (1440,1180,1024,820,560,390):
            page.set_viewport_size({'width':width,'height':900})
            cols=page.locator('#exile .masonry-grid').evaluate("e=>getComputedStyle(e).columnCount")
            assert int(cols)==(3 if width>=1181 else 2 if width>=821 else 1),(width,cols)

        # Special modules remain aligned pairs and are not converted to masonry.
        page.set_viewport_size({'width':1440,'height':900})
        page.goto('http://127.0.0.1:8765/docs/#wheel')
        wv=page.locator('#wheel .module-visual').bounding_box(); wd=page.locator('#wheel .module-data').bounding_box()
        assert abs(wv['x']-wd['x'])>200,(wv,wd)
        page.goto('http://127.0.0.1:8765/docs/#kalacakra')
        kv=page.locator('#kalacakra .module-visual').bounding_box(); kd=page.locator('#kalacakra .module-data').bounding_box()
        assert abs(kv['x']-kd['x'])>200,(kv,kd)

        for selector in ['#exile .floating-card','#completion .floating-card','#difficult-readings .floating-card','#javadi-visuva .floating-card']:
            for el in page.locator(selector).all():
                assert el.evaluate("e=>getComputedStyle(e).height") not in ('100%','auto') or el.bounding_box()['height']>0
        page.goto('http://127.0.0.1:8765/docs/#exile')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        cards=page.locator('#exile .floating-card').all()
        assert len(cards)==4
        for width in (1440,1024,390):
            page.set_viewport_size({'width':width,'height':900})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),width
        assert page.locator('.research-card').count()==10
        assert page.locator('.research-card').first.locator('.research-icon svg').count()==1
        assert page.locator('.research-card').first.locator('.research-metric').inner_text()!=''
        page.set_viewport_size({'width':1440,'height':900})
        assert page.evaluate("getComputedStyle(document.querySelector('.research-grid')).gridTemplateColumns.split(' ').length>=4")
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate("getComputedStyle(document.querySelector('.research-grid')).gridTemplateColumns.split(' ').length===1")
        assert page.locator('#atlas-nav .group-toggle[aria-expanded="true"]').count()==0
        def navigate(section):
            link=page.locator(f'#atlas-nav a[data-section="{section}"]')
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
        # Full atlas alignment sweep: open every major section at desktop, tablet and mobile widths.
        alignment_sections=['overview','pdf-audit','extended','core','wheel','deficit','exile','drift','files','audit','kalacakra','javadi-visuva','completion','philology','corpus','difficult-readings','review-41','critical-apparatus','observations','world-use-cases','diagnostics','source-library','rule-inventory','rule-appendix']
        for width in (1440,1024,390):
            page.set_viewport_size({'width':width,'height':900})
            for sid in alignment_sections:
                page.goto(f'http://127.0.0.1:8765/docs/#{sid}')
                page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
                sec=page.locator(f'#{sid}')
                expect(sec).to_be_visible()
                sb=sec.bounding_box(); mb=page.locator('#atlas-main').bounding_box()
                assert sb and mb
                assert sb['x'] >= mb['x']-1 and sb['x']+sb['width'] <= mb['x']+mb['width']+1,(sid,width,sb,mb)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(sid,width)
        page.set_viewport_size({'width':1440,'height':900})
        page.goto('http://127.0.0.1:8765/docs/#core')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        qmetrics=page.locator('#core .quantity-group > .metric').all()
        assert len(qmetrics)==4
        qy=[m.bounding_box()['y'] for m in qmetrics]; assert max(qy)-min(qy)<2,qy
        page.goto('http://127.0.0.1:8765/docs/#wheel')
        wv=page.locator('#wheel .module-visual').bounding_box();wd=page.locator('#wheel .module-data').bounding_box()
        assert abs(wv['y']-wd['y'])<8,(wv,wd)
        page.goto('http://127.0.0.1:8765/docs/#kalacakra')
        kv=page.locator('#kalacakra .module-visual').bounding_box();kd=page.locator('#kalacakra .module-data').bounding_box()
        assert abs(kv['y']-kd['y'])<8,(kv,kd)
        page.goto('http://127.0.0.1:8765/docs/#source-library')
        refs=page.locator('#source-library .reference-grid > .panel').all(); assert len(refs)==4
        rb=[x.bounding_box() for x in refs]; assert max(x['x'] for x in rb)-min(x['x'] for x in rb)<2
        page.goto('http://127.0.0.1:8765/docs/#rule-appendix')
        ap=page.locator('#rule-appendix .appendix-shell').bounding_box();mb=page.locator('#atlas-main').bounding_box()
        assert abs(ap['x']-mb['x'])<2 and abs(ap['width']-mb['width'])<2,(ap,mb)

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
        navigate('files')
        page.locator('#dataset').select_option('four_yuga_daily.csv')
        page.locator('#load').click()
        page.wait_for_function("document.getElementById('status').textContent.includes('7320 rows')")
        assert page.locator('#preview tr').count()==101
        navigate('difficult-readings')
        assert page.locator('#quarter-table tbody tr').count()==4
        titles=page.locator('#difficult-readings .grid > .panel > h3').all_text_contents()
        assert titles[0].startswith('Y30') and titles[1].startswith('R12') and titles[-1].startswith('Y14'),titles
        q=rules.y14_quarter_table()[1:]
        from math import floor
        def mixed(v):
            v=F(v); return str(floor(v))+{F(0):'',F(1,4):'¼',F(1,2):'½',F(3,4):'¾'}[v%1]
        quarter_expected=[[str(x['P']),mixed(lagadha.event('parvan',x['P'])),str(x['day_parts']),mixed(x['elapsed_lunar_sectors']),str(x['lunar_parts'])] for x in q]
        assert page.locator('#quarter-table tbody tr').evaluate_all("(rows)=>rows.map(r=>[...r.cells].map(c=>c.textContent))")==quarter_expected
        # Check chart selectors and rendered sequence against Python.
        navigate('javadi-visuva')
        for j in range(1,28):
            page.locator('#javadi-index').evaluate("(e,j)=>{e.value=j;e.dispatchEvent(new Event('input'))}",j)
            assert page.locator('#javadi-value').inner_text()==str(j)
        assert page.locator('#visuva-table tr').count()==11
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
        navigate('corpus')
        page.locator('#verse-filter').fill('Y14')
        assert page.locator('#verse-count').inner_text().endswith('of 81 records')
        navigate('philology')
        assert page.locator('.half-tithi-figure').bounding_box()['width']<=581
        navigate('source-library')
        assert page.locator('#reference-editions a').count()>=4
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
        def check_math(p):
            p.goto('http://127.0.0.1:8765/docs/#rule-05')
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
            p.goto('http://127.0.0.1:8765/docs/#rule-06')
            expect(p.locator('#rule-06')).to_be_visible()
            for m in p.locator('#rule-06 .math-formula math').all():
                z=m.evaluate("m=>[...m.children].map(e=>{let b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]})")
                assert all(z[i][0]<z[i+1][0] for i in range(len(z)-1)),z
            p.goto('http://127.0.0.1:8765/docs/#rule-25')
            expect(p.locator('#rule-25')).to_be_visible()
            z=p.locator('#rule-25 .math-formula math').last.evaluate("m=>{const r=e=>e.getBoundingClientRect();return [r(m).width,r(m.querySelector('mfrac')).width,r(m).height]}")
            assert z[1]<z[0]*.5 and z[2]<110,z
        check_math(page)
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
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
        page.goto('http://127.0.0.1:8765/docs/#capability-boundary')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        expect(page.locator('#world-use-cases')).to_be_visible()
        expect(page.locator('#atlas-nav a[data-section="world-use-cases"]')).to_have_attribute('aria-current','page')
        navigate('core')
        page.go_back()
        expect(page.locator('#world-use-cases')).to_be_visible()
        page.goto('http://127.0.0.1:8765/docs/corpus.html')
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
        expect(page).to_have_url('http://127.0.0.1:8765/docs/corpus.html#Y14')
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
        fallback=browser.new_page(viewport={'width':1440,'height':900})
        fallback.route('**/ui/**',lambda route:route.fulfill(status=200,content_type='application/javascript',body=''))
        fallback.goto('http://127.0.0.1:8765/docs/')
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
        check_math(fallback)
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
    server.terminate()
    server.wait()
