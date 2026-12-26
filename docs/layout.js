/* Content-aware research layout. All source nodes and reading order are preserved. */
(() => {
  'use strict';
  const main = document.getElementById('atlas-main');
  if (!main) return;
  const css = `
.atlas-content .flow-pack{position:relative;display:grid!important;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));align-items:start;gap:16px;column-count:auto!important;margin:16px 0 20px;min-width:0;min-height:0;height:auto}
.atlas-content .flow-pack[data-packed="true"]{display:block!important;gap:0}
.atlas-content .flow-pack>[data-layout-role="card"]{display:block!important;box-sizing:border-box;min-width:0;min-height:0!important;height:auto!important;max-width:none!important;margin:0!important;padding:clamp(16px,1.5vw,24px);overflow-wrap:break-word;align-self:start;break-inside:avoid}
.atlas-content .flow-pack[data-packed="true"]>[data-layout-role="card"]{position:absolute;inset:auto}
.atlas-content [data-layout-role="wide"]{display:block;min-width:0;width:100%;height:auto!important;min-height:0!important;margin:0 0 16px!important}
.atlas-content .flow-pack h3:first-child,.atlas-content [data-layout-role="wide"]>h3:first-child{margin-top:0}
.atlas-content .flow-pack p,.atlas-content [data-layout-role="wide"] p{overflow-wrap:break-word}
.atlas-content .flow-pack svg,.atlas-content [data-layout-role="wide"] svg{max-width:100%;height:auto}
.atlas-content .flow-pack .table-wrap,.atlas-content [data-layout-role="wide"] .table-wrap,.atlas-content .flow-pack .scroll{width:100%;min-width:0;max-width:100%;margin-top:10px!important;overflow-x:auto}
.atlas-content table{overflow-wrap:normal;word-break:normal;table-layout:auto}
.atlas-content table th,.atlas-content table td{overflow-wrap:normal;word-break:normal;padding:9px 12px}
.atlas-content table th{hyphens:none}
.atlas-content table[data-columns="2"]{min-width:min(100%,280px)}
.atlas-content table[data-columns="3"]{min-width:340px}
.atlas-content table[data-columns="4"]{min-width:480px}
.atlas-content table[data-columns="5"]{min-width:610px}
.atlas-content table[data-columns="6"]{min-width:730px}
.atlas-content table[data-columns="7"],.atlas-content table[data-columns="8"]{min-width:900px}
.atlas-content table td[data-number]{white-space:nowrap}
.atlas-content #wheel .module-shell,.atlas-content #kalacakra .module-shell,.atlas-content #wheel .split-module,.atlas-content #kalacakra .split-module{height:auto!important;min-height:0!important;align-items:start}
.atlas-content #wheel .module-visual,.atlas-content #kalacakra .module-visual{justify-content:flex-start;align-items:center}
.atlas-content #wheel .module-visual svg,.atlas-content #kalacakra .module-visual svg{max-width:420px;max-height:none}
.atlas-content #wheel .module-controls{border:0;box-shadow:none;padding:0}
.atlas-content #wheel #day-validation:empty,.atlas-content #observations #obs-result:empty{display:none}
.atlas-content .split-module .table-wrap{height:auto;max-height:none}
.atlas-content .reference-grid{gap:12px!important}
.atlas-content .reference-grid>.panel,.atlas-content .reference-grid>.panel#reference-astronomy{display:grid;grid-template-columns:minmax(0,210px) minmax(0,1fr);grid-auto-rows:max-content;align-content:start;align-items:start;gap:10px 22px;height:auto!important;padding:18px}
.atlas-content .reference-grid>.panel>h3{grid-column:1;grid-row:1 / span var(--reference-rows,1);margin:0;overflow-wrap:normal}
.atlas-content .reference-grid>.panel .reference-entry,.atlas-content .reference-grid>#reference-editions .reference-entry,.atlas-content .reference-grid>#reference-corpora .reference-entry{display:block;min-width:0;height:auto!important;margin:0;grid-column:2;overflow-wrap:break-word}
.atlas-content .reference-grid .reference-entry h4{margin:3px 0 6px!important;overflow-wrap:break-word}
.atlas-content .reference-grid .reference-entry p{max-width:none;margin:0 0 8px!important;font-size:.85rem;line-height:1.5}
.atlas-content .reference-grid .reference-entry>a{display:inline-block;white-space:normal;margin-right:8px}
.atlas-content .reference-grid .ref-links{display:flex;flex-wrap:wrap;gap:7px;margin:8px 0 0!important}
.atlas-content .reference-grid .ref-links a{white-space:normal;overflow-wrap:break-word;max-width:100%}
.atlas-content .reference-grid .reference-authors{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:12px 20px;align-items:start;grid-column:2}
.atlas-content .reference-authors>div{min-width:0}
.atlas-content .reference-authors>div dt{margin:0 0 3px;font-size:.87rem}
.atlas-content .reference-authors>div dd{margin:0;font-size:.8rem;line-height:1.45}
.atlas-content .research-grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,205px),1fr));align-items:stretch}
.atlas-content .research-card{min-height:0;gap:12px}
.atlas-content .research-card-bottom{grid-template-columns:minmax(0,1fr) auto}
.atlas-content .research-card-foot{display:none}
.atlas-content .research-metric{justify-self:start;white-space:normal}
.atlas-content .research-card-top,.atlas-content .research-card-bottom{margin:0}
@media(max-width:1180px){.atlas-content .reference-grid>.panel,.atlas-content .reference-grid>.panel#reference-astronomy{grid-template-columns:minmax(0,170px) minmax(0,1fr)}}
@media(max-width:820px){.atlas-content .reference-grid>.panel,.atlas-content .reference-grid>.panel#reference-astronomy{grid-template-columns:minmax(0,1fr);gap:10px}.atlas-content .reference-grid>.panel>h3{grid-row:auto}.atlas-content .reference-grid>.panel .reference-entry,.atlas-content .reference-grid>#reference-editions .reference-entry,.atlas-content .reference-grid>#reference-corpora .reference-entry,.atlas-content .reference-grid .reference-authors,.atlas-content .reference-grid>.panel#reference-astronomy p,.atlas-content .reference-grid>.panel#reference-astronomy .ref-links{grid-column:1}}
@media(max-width:560px){.atlas-content .research-grid{grid-template-columns:minmax(0,1fr)}.atlas-content table th,.atlas-content table td{padding:8px 9px}}
@media print{.atlas-content .flow-pack[data-packed="true"]{display:block!important;height:auto!important}.atlas-content .flow-pack[data-packed="true"]>[data-layout-role="card"]{position:static!important;width:100%!important;margin-bottom:12px!important;break-inside:avoid}}
`;
  const style = document.createElement('style'); style.textContent = css; document.head.append(style);
  const groups = [];
  function add(group, min, max) {
    if (!group) return;
    group.classList.remove('masonry-grid','card-grid','compact-grid','runtime-masonry');
    group.classList.add('flow-pack'); group.dataset.layoutRole = 'group';
    const cards = [...group.children];
    cards.forEach(c => c.dataset.layoutRole = 'card');
    groups.push({group,cards,min,max});
  }
  function direct(id) { return [...document.querySelectorAll(`#${id} > .panel`)]; }
  function wide(el) { if(el) el.dataset.layoutRole='wide'; }
  function pair(cards,min) {
    if(cards.length !== 2) return;
    const group=document.createElement('div');cards[0].before(group);cards.forEach(c=>group.append(c));add(group,min,2);
  }
  add(main.querySelector('.usecase-masonry'),280,4);
  add(main.querySelector('.audit-masonry'),310,3);
  add(main.querySelector('.reading-masonry'),320,3);
  add(main.querySelector('.javadi-masonry'),430,2);
  add(main.querySelector('#deficit > .compact-grid'),420,2);
  add(main.querySelector('#observations > .compact-grid'),620,2);
  direct('drift').forEach(wide);
  const crit=direct('critical-apparatus'); pair(crit.slice(0,2),470);wide(crit[2]);
  const world=direct('world-use-cases');wide(world[0]);pair(world.slice(1,3),570);world.slice(3).forEach(wide);
  ['#y14-quarter','.visuva-module','.usecase-result','#completion > .floating-card','.appendix-shell','.appendix-derived-card'].forEach(s=>wide(main.querySelector(s)));
  for(const row of main.querySelectorAll('.reference-grid > .panel'))row.style.setProperty('--reference-rows',String(Math.max(1,row.children.length-1)));
  const dl=main.querySelector('.reference-authors');
  if(dl) for(const dt of [...dl.querySelectorAll(':scope > dt')]){const dd=dt.nextElementSibling;if(dd?.tagName==='DD'){const cell=document.createElement('div');dt.before(cell);cell.append(dt,dd)}}
  // Protect tables without changing their data; numeric tokens never wrap mid-value.
  for(const table of main.querySelectorAll('table')){
    if(!table.closest('.table-wrap,.scroll')){const wrap=document.createElement('div');wrap.className='table-wrap';wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Research table');table.before(wrap);wrap.append(table)}
    const count=table.rows[0]?.cells.length||0;table.dataset.columns=String(count);
    for(const td of table.querySelectorAll('td'))if(/^[+−-]?[\d,.]+(?:\/\d+|[¼½¾°%])?$|^\d{2}:\d{2}$/.test(td.textContent.trim()))td.dataset.number='';
  }
  const GAP=16;let frame=0;
  function pack({group,cards,min,max}){
    if(!group.getClientRects().length || !cards.length)return;
    const W=group.clientWidth;if(!W)return;
    let n=Math.max(1,Math.min(max,cards.length,Math.floor((W+GAP)/(min+GAP))));
    // Avoid a single orphan when a balanced two-column or four-column group fits.
    if(cards.length===4&&n===3)n=2;
    const w=(W-(n-1)*GAP)/n;
    group.dataset.packed='true';group.dataset.columns=String(n);
    const bottoms=Array(n).fill(0);
    for(const card of cards){
      const col=bottoms.indexOf(Math.min(...bottoms));
      card.style.width=`${w}px`;
      card.style.left=`${col*(w+GAP)}px`;
      card.style.top=`${bottoms[col]}px`;
      bottoms[col]+=card.getBoundingClientRect().height+GAP;
    }
    const height=Math.max(...bottoms)-GAP;
    if(Math.abs(group.getBoundingClientRect().height-height)>.5)group.style.height=`${height}px`;
  }
  function layout(){frame=0;for(const g of groups)pack(g);document.documentElement.dataset.cardLayoutReady='true'}
  function schedule(){if(!frame)frame=requestAnimationFrame(layout)}
  // Observe natural dimensions, including fonts, content, hidden-to-visible and sidebar resize.
  const ro=new ResizeObserver(schedule);ro.observe(main);for(const {cards} of groups)cards.forEach(c=>ro.observe(c));
  new MutationObserver(schedule).observe(main,{subtree:true,attributes:true,attributeFilter:['hidden']});
  window.addEventListener('resize',schedule,{passive:true});document.fonts?.ready.then(schedule);layout();
  window.LagadhaLayout={refresh:schedule};
})();
