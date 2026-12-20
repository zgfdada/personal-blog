(()=>{
 const bar=document.querySelector('#sitebar'),menu=bar.querySelector('details');
 document.addEventListener('click',e=>{if(!menu.contains(e.target))menu.open=false});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')menu.open=false});
 if(document.body.dataset.slug==='recommendations'){
  bar.querySelector('.darkmode').onclick=()=>{
   const r=document.documentElement,t=r.getAttribute('saved-theme')==='dark'?'light':'dark';
   r.setAttribute('saved-theme',t);localStorage.setItem('theme',t);
  };
 }
 const dialog=bar.querySelector('#bar-search');
 if(!dialog)return;
 const q=dialog.querySelector('input'),out=dialog.querySelector('div'),btn=bar.querySelector('#bar-go');
 btn.onclick=async()=>{
  dialog.showModal();btn.setAttribute('aria-expanded','true');q.focus();out.textContent='正在读取文章…';
  try{
   const data=await (await fetch('/personal-blog/static/contentIndex.json')).json();
   q.oninput=()=>{
    out.replaceChildren();
    for(const [path,d] of Object.entries(data)){
     if(!path.startsWith('notes/')||path.endsWith('/index')||![d.title,d.content,...(d.tags||[])].some(t=>(t||'').toLowerCase().includes(q.value.trim().toLowerCase())))continue;
     const a=document.createElement('a');a.textContent=d.title;a.href='/personal-blog/'+path;a.dataset.routerIgnore='';out.append(a)
    }
    if(!out.children.length)out.textContent='没有匹配文章';
   };q.oninput();
  }catch{out.textContent='文章索引加载失败，请刷新重试。'}
 };
 dialog.onclose=()=>btn.setAttribute('aria-expanded','false');
})();