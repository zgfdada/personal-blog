(()=>{
const root=document.querySelector('#project-desk');
if(!root)return;
const list=root.querySelector('#project-list'),detail=root.querySelector('#project-detail');
let data=[],headings=[],tocLinks=[],groups=[],frame=0,lastActive=-1,scroller;
const toc=document.createElement('nav');toc.className='pj-toc';toc.setAttribute('aria-label','文章目录');detail.after(toc);
function revealActive(){
 const link=tocLinks[lastActive];if(!link||!scroller)return;
 const r=link.getBoundingClientRect(),box=scroller.getBoundingClientRect();
 if(r.top<box.top+8)scroller.scrollTop+=r.top-box.top-8;
 else if(r.bottom>box.bottom-8)scroller.scrollTop+=r.bottom-box.bottom+8;
}
function highlight(){
 frame=0;if(!headings.length)return;
 const offset=(parseFloat(getComputedStyle(document.body).getPropertyValue('--bar-h'))||90)+90;
 let current=0;headings.forEach((h,i)=>{if(h.getBoundingClientRect().top<=offset)current=i});
 tocLinks.forEach((a,i)=>{if(i===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
 if(current!==lastActive){lastActive=current;groups.forEach(g=>{g.box.open=g.indices.includes(current)});revealActive()}
}
window.addEventListener('scroll',()=>{if(!frame)frame=requestAnimationFrame(highlight)},{passive:true});
window.addEventListener('resize',()=>{highlight();revealActive()});
function outline(){
 toc.replaceChildren();headings=[...detail.querySelectorAll('.pj-body h2,.pj-body h3')];tocLinks=[];groups=[];lastActive=-1;
 toc.hidden=!headings.length;if(!headings.length)return;
 const shell=add(toc,'details','','pj-toc-shell');shell.open=!matchMedia('(max-width:980px)').matches;
 const label=add(shell,'summary','文章目录');add(label,'span',headings.length+' 节','pj-toc-count');
 scroller=add(shell,'div','','pj-toc-scroll');scroller.tabIndex=0;scroller.setAttribute('aria-label','可滚动的文章目录');
 let group=null;
 headings.forEach((h,i)=>{
  h.id='project-section-'+i;
  if(h.tagName==='H2'){
   const box=add(scroller,'details','','pj-toc-group'),summary=add(box,'summary','');
   group={box,indices:[],summary,children:add(box,'div','','pj-toc-children')};groups.push(group);
  }
  const parent=h.tagName==='H2'?group.summary:(group?group.children:scroller);
  const link=add(parent,'a',h.textContent,h.tagName==='H3'?'pj-toc-sub':'');link.href='#'+h.id;
  if(group)group.indices.push(i);
  link.onclick=e=>{e.preventDefault();e.stopPropagation();
   h.tabIndex=-1;h.focus({preventScroll:true});h.scrollIntoView({behavior:'instant',block:'start'});highlight();
  };tocLinks.push(link);
 });
 groups.forEach(g=>{if(g.indices.length===1){g.box.classList.add('pj-toc-leaf');g.summary.setAttribute('aria-label',g.summary.textContent)}});
 shell.addEventListener('toggle',()=>{if(shell.open)revealActive()});detail.querySelectorAll('img').forEach(img=>img.addEventListener('load',highlight,{once:true}));highlight();
}
function add(parent,type,text,cls=''){let el=document.createElement(type);el.textContent=text;el.className=cls;parent.append(el);return el}
function markdown(text){
 const template=document.createElement('template');
 template.innerHTML=marked.parse(text);
 const body=add(detail,'div','','pj-body');
 const allowed=new Set('p h1 h2 h3 h4 h5 h6 div span ul ol li pre code strong em a img blockquote br hr table thead tbody tr th td del b i'.split(' '));
 function safe(node,parent){
  if(node.nodeType===3){parent.append(node.textContent);return}
  if(!allowed.has(node.localName))return;
  const el=document.createElement(node.localName);
  if(['img','a'].includes(node.localName)){
   const attr=node.localName==='img'?'src':'href',raw=node.getAttribute(attr)||'';
   if(!/^https?:\/\//i.test(raw)){if(node.localName==='a')parent.append(node.textContent);else parent.append(node.getAttribute('alt')||'');return}
   let dest;try{dest=new URL(raw)}catch{return}
   if(dest.username||dest.password)return;
   if(node.localName==='img'){el.loading='lazy';el.alt=node.getAttribute('alt')||''}
   else{el.target='_blank';el.rel='noopener noreferrer';el.dataset.routerIgnore=''}
   el[attr]=dest.href
  }
  parent.append(el);for(const child of node.childNodes)safe(child,el)
 }
 for(const child of template.content.childNodes)safe(child,body);
 const h=body.firstElementChild;
 if(h?.tagName==='H1'&&h.textContent.trim()===detail.querySelector('h1').textContent)h.remove()
}
function render(){
 const id=new URLSearchParams(location.hash.slice(1)).get('project');
 const current=data.find(p=>p.id===id)||data[0];
 list.replaceChildren();detail.replaceChildren();toc.replaceChildren();toc.hidden=true;headings=[];tocLinks=[];
 root.querySelector('#project-count').textContent=data.length;
 if(!current){add(detail,'h1','项目与实践');add(detail,'p','暂无公开项目。','pj-intro');return}
 for(const p of data){
  const btn=add(list,'button',p.title);btn.type='button';
  if(p===current)btn.setAttribute('aria-current','true');
  btn.onclick=()=>{location.hash='project='+p.id;detail.scrollIntoView({block:'start'})}
 }
 add(detail,'h1',current.title);
 if(current.content)markdown(current.content);else add(detail,'p','暂无正文。','pj-intro');outline()
}
async function refresh(){
 try{
  const res=await fetch('/personal-blog/static/project-index.json',{cache:'no-store'});
  if(!res.ok)throw Error();
  const next=await res.json();if(JSON.stringify(next)!==JSON.stringify(data)||!detail.childElementCount){data=next;render()}
 }catch{detail.textContent='项目读取失败，请刷新重试。'}
}
window.addEventListener('hashchange',render);
window.addEventListener('pageshow',e=>{if(e.persisted)refresh()});
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
refresh();
})();