import React,{useEffect,useLayoutEffect,useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {flushSync} from 'react-dom';
const GROUPS=[{"title":"Start here","items":[{"href":"#overview","label":"Overview","id":"overview"},{"href":"#core","label":"Five-year architecture","id":"core"},{"href":"#wheel","label":"Calendar explorer","id":"wheel"},{"href":"#kalacakra","label":"Internal kālacakra","id":"kalacakra"}]},{"title":"Calendrical rules","items":[{"href":"#rules","label":"Rules & derivations","id":"rules"},{"href":"#extended","label":"Extended rules","id":"extended"},{"href":"#deficit","label":"Half-tithi & intercalation","id":"deficit"},{"href":"#javadi-visuva","label":"Jāvādi & Viṣuva","id":"javadi-visuva"},{"href":"#drift","label":"Mean-period drift","id":"drift"}]},{"title":"Sanskrit & sources","items":[{"href":"#text","label":"Primary texts","id":"text"},{"href":"corpus.html","label":"मूलपाठसङ्ग्रहः · Sanskrit","id":null},{"href":"#corpus","label":"Verse analysis","id":"corpus"},{"href":"#pdf-audit","label":"PDF rule audit","id":"pdf-audit"},{"href":"#philology","label":"Textual audit","id":"philology"},{"href":"#difficult-readings","label":"Difficult readings · Y14","id":"difficult-readings","children":[{"href":"#y14-quarter","label":"Y14 quarter-yuga checks"}]},{"href":"#review-41","label":"41-reading audit","id":"review-41"},{"href":"#critical-apparatus","label":"Critical apparatus","id":"critical-apparatus"}]},{"title":"Use cases","items":[{"href":"#exile","label":"Mahābhārata","id":"exile"},{"href":"#world-use-cases","label":"Worldwide events","id":"world-use-cases","children":[{"href":"#apollo-bidirectional","label":"Apollo 11"},{"href":"#season-residual-audit","label":"Seasonal residual audit"},{"href":"#capability-boundary","label":"Planetary limitations"}]},{"href":"#observations","label":"Observational evidence","id":"observations"}]},{"title":"Research & validation","items":[{"href":"#files","label":"Research data","id":"files"},{"href":"#completion","label":"Computational audit","id":"completion"},{"href":"#audit","label":"Validation & open research","id":"audit"},{"href":"#diagnostics","label":"Engine diagnostics","id":"diagnostics"}]},{"title":"Reference library","items":[{"id":"source-library","href":"#source-library","label":"PDFs, documents & authors","children":[{"href":"#reference-editions","label":"Primary editions & PDFs"},{"href":"#reference-corpora","label":"Digital Sanskrit documents"},{"href":"#reference-authors","label":"Authors & editors"},{"href":"#reference-astronomy","label":"Astronomical references"}]}]}];
const main=document.getElementById('atlas-main'), work=document.getElementById('atlas-workspace');
const all=GROUPS.flatMap(g=>g.items.map(x=>({...x,group:g.title}))).filter(x=>x.id);
const sections=[...main.querySelectorAll(':scope > section[id]')];
const previous=document.getElementById('previous-section'),next=document.getElementById('next-section');
function stored(key,fallback){try{const v=localStorage.getItem(key);return v===null?fallback:JSON.parse(v)}catch{return fallback}}
function save(key,value){try{localStorage.setItem(key,JSON.stringify(value))}catch{}}
function getTarget(){let id='';try{id=decodeURIComponent(location.hash.slice(1))}catch{}const target=id?document.getElementById(id):null;const section=target?sections.find(s=>s===target||s.contains(target)):null;return {section:section||sections.find(s=>s.id==='overview'),target:section?target:null}}
function pager(a,item,prefix){a.hidden=!item;if(item){a.href=item.href;a.textContent=prefix+item.label}else{a.removeAttribute('href');a.textContent=''}}
function App(){
 const [active,setActive]=useState(()=>getTarget().section.id),[hash,setHash]=useState(location.hash);
 const [expanded,setExpanded]=useState(null);
 const [sub,setSub]=useState({}),[query,setQuery]=useState(''),[compact,setCompact]=useState(()=>stored('lagadha.sidebar.compact',false)),[mobile,setMobile]=useState(false);
 const routeRef=useRef(null);
 const route=(scroll=true)=>{
  const {section,target}=getTarget();sections.forEach(s=>s.hidden=s!==section);
  setActive(section.id);setHash(location.hash);setMobile(false);
  const selected=all.find(x=>x.id===section.id);const i=all.indexOf(selected);
  if(selected){document.getElementById('active-section').textContent=selected.label;document.getElementById('active-group').textContent=selected.group;document.title=selected.label+' | Lagadha Research Atlas';// Routing must not automatically open a menu; only explicit user toggles do so.
  if(target&&target!==section&&selected.children?.some(x=>x.href===location.hash))setSub(old=>old[selected.id]?old:{})}
  pager(previous,all[i-1],'← ');pager(next,all[i+1],'Next: ');
  if(scroll){if(target&&target!==section){const d=target.closest('details');if(d)d.open=true;requestAnimationFrame(()=>target.scrollIntoView({block:'start'}))}else window.scrollTo(0,0)}
 };
 routeRef.current=route;
 useLayoutEffect(()=>{
  const toggle=document.getElementById('menu-toggle'),widthToggle=document.getElementById('sidebar-width-toggle');
  const onMobile=()=>setMobile(v=>!v),onWidth=()=>setCompact(v=>!v);
  const onKey=e=>{if(e.key==='Escape'){setMobile(false);if(matchMedia('(max-width:820px)').matches)toggle.focus()}};
  const onRoute=()=>flushSync(()=>routeRef.current(true));
  const onClick=e=>{const a=e.target.closest('a[href^="#"]');if(!a||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;const href=a.getAttribute('href');if(!href||href==='#')return;e.preventDefault();if(href!==location.hash)history.pushState(null,'',href);onRoute()};
  toggle.addEventListener('click',onMobile);widthToggle.addEventListener('click',onWidth);document.addEventListener('keydown',onKey);document.addEventListener('click',onClick);window.addEventListener('hashchange',onRoute);window.addEventListener('popstate',onRoute);
  for(const table of main.querySelectorAll('table')){if(table.closest('.table-wrap,.scroll'))continue;const wrap=document.createElement('div');wrap.className='table-wrap';wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Research table');table.parentNode.insertBefore(wrap,table);wrap.appendChild(table)}
  routeRef.current(true);window.LagadhaDiagnostics?.log('info','react.navigation.ready');document.documentElement.dataset.reactReady='true';
  const progress=document.querySelector('#reader-progress span');const onScroll=()=>{const max=document.documentElement.scrollHeight-innerHeight;progress.style.width=(max>0?Math.min(100,Math.max(0,scrollY/max*100)):0)+'%'};window.addEventListener('scroll',onScroll,{passive:true});onScroll();
  return()=>{toggle.removeEventListener('click',onMobile);widthToggle.removeEventListener('click',onWidth);document.removeEventListener('keydown',onKey);document.removeEventListener('click',onClick);window.removeEventListener('hashchange',onRoute);window.removeEventListener('popstate',onRoute);window.removeEventListener('scroll',onScroll)}
 },[]);
 useLayoutEffect(()=>{work.classList.toggle('menu-open',mobile);document.getElementById('menu-toggle').setAttribute('aria-expanded',String(mobile))},[mobile]);
 useLayoutEffect(()=>{work.classList.toggle('sidebar-compact',compact);const btn=document.getElementById('sidebar-width-toggle');btn.setAttribute('aria-expanded',String(!compact));btn.setAttribute('aria-label',compact?'Expand sidebar':'Collapse sidebar');btn.title=compact?'Show navigation':'Hide navigation';save('lagadha.sidebar.compact',compact)},[compact]);
 const q=query.trim().toLowerCase();
 const matches=(i,g)=>!q||[i.label,i.id||'',g.title,...(i.children||[]).map(x=>x.label)].join(' ').toLowerCase().includes(q);
 const groupRows=GROUPS.map((g,i)=>({...g,key:'nav-group-'+i,items:g.items.filter(x=>matches(x,g))})).filter(g=>g.items.length);
 return <><div className="nav-tools"><input className="nav-search" id="nav-search" type="search" aria-label="Search research menu" placeholder="Find a topic…" value={query} onChange={e=>setQuery(e.target.value)}/></div>{groupRows.map(g=>{const open=!!q||expanded===g.title;return <div className="nav-group" key={g.title}><button className="group-toggle" aria-expanded={!!open} aria-controls={g.key} onClick={()=>{setExpanded(v=>v===g.title?null:g.title);setSub({})}}><span>{g.title}</span><span className="chevron" aria-hidden="true">{open?'▾':'▸'}</span></button><div className="nav-group-list" id={g.key} hidden={!open}>{g.items.map(i=><React.Fragment key={i.href}><div className="nav-item-row"><a className="nav-link" href={i.href} data-section={i.id||undefined} data-group={g.title} aria-current={active===i.id?'page':undefined}>{i.label}{!i.id&&<span aria-hidden="true">↗</span>}</a>{i.children?.length>0&&<button type="button" className="sub-toggle" aria-label={'Subtopics for '+i.label} aria-expanded={!!(q||sub[i.id])} onClick={()=>setSub(v=>v[i.id]?{}:{[i.id]:true})}>{q||sub[i.id]?'▾':'▸'}</button>}</div>{i.children?.length>0&&<div className="sub-links" hidden={!q&&!sub[i.id]}>{i.children.map(x=><a key={x.href} href={x.href} className="nav-link" aria-current={hash===x.href?'location':undefined}>{x.label}</a>)}</div>}</React.Fragment>)}</div></div>})}{groupRows.length===0&&<p className="nav-empty">No matching topics.</p>}</>
}
flushSync(()=>createRoot(document.getElementById('atlas-nav')).render(<App/>));
