(()=>{
const root=document.querySelector('#project-desk');
if(!root)return;
const list=root.querySelector('#project-list'),detail=root.querySelector('#project-detail');
let data=[];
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
 list.replaceChildren();detail.replaceChildren();
 root.querySelector('#project-count').textContent=data.length;
 if(!current){add(detail,'h1','项目与实践');add(detail,'p','暂无公开项目。','pj-intro');return}
 for(const p of data){
  const btn=add(list,'button',p.title);btn.type='button';
  if(p===current)btn.setAttribute('aria-current','true');
  btn.onclick=()=>{location.hash='project='+p.id;detail.scrollIntoView({block:'start'})}
 }
 add(detail,'h1',current.title);
 if(current.content)markdown(current.content);else add(detail,'p','暂无正文。','pj-intro')
}
async function refresh(){
 try{
  const res=await fetch('/personal-blog/static/project-index.json',{cache:'no-store'});
  if(!res.ok)throw Error();
  data=await res.json();render();
 }catch{detail.textContent='项目读取失败，请刷新重试。'}
}
window.addEventListener('hashchange',render);
window.addEventListener('pageshow',e=>{if(e.persisted)refresh()});
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
refresh();
})();