(()=>{
 const root=document.querySelector('#ride');
 if(!root)return;
 const link=root.querySelector('.ride-intro a[href*="wechat.jpg"]');
 if(link){
  link.dataset.routerIgnore='';
  link.href='/personal-blog/service-media/wechat.jpg';
  const dialog=document.createElement('dialog'),img=new Image();
  img.alt='图哥的个人微信二维码';dialog.setAttribute('aria-label','微信联系图哥，点击关闭');
  dialog.append(img);root.append(dialog);
  link.onclick=e=>{e.preventDefault();img.src=link.href;dialog.showModal()};
  dialog.onclick=()=>dialog.close();
 }
 for(const num of root.querySelectorAll('.ride-intro strong')){
  const id=num.textContent.trim();if(!/^\d{5,12}$/.test(id))continue;
  num.tabIndex=0;num.role='button';num.title='点击复制 QQ 群号';
  num.onclick=async()=>{try{await navigator.clipboard.writeText(id);num.textContent='已复制';setTimeout(()=>num.textContent=id,1600)}catch{getSelection().selectAllChildren(num)}};
  num.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();num.click()}};
 }
 for(const card of root.querySelectorAll('.ride-grid > section')){
  card.classList.add('car');
  const title=card.querySelector('h2');
  if(!title)continue;
  const label=title.dataset.heading||title.textContent;
  const parts=label.match(/^(.+?)\s+[|｜]\s+(.+)$/);
  if(parts){
   title.textContent=parts[1];
   const badge=document.createElement('span');
   badge.className='capacity';badge.textContent=parts[2];title.append(badge);
  }
  let panel=null;
  for(const node of [...card.children]){
   if(node.tagName==='H3'){
    panel=document.createElement('details');panel.className='rules';
    const summary=document.createElement('summary');
    summary.textContent=node.dataset.heading||node.textContent;
    if(node.id)panel.id=node.id;
    panel.append(summary);node.replaceWith(panel);continue;
   }
   if(panel)panel.append(node);
   if(node.tagName==='P' && !panel && node.children.length===1 && node.firstElementChild.matches('strong') && node.textContent.trim()===node.firstElementChild.textContent.trim())node.classList.add('highlight-value');
   if(node.tagName!=='UL')continue;
   for(const li of node.children){
    const text=li.firstChild;
    if(text?.nodeType!==Node.TEXT_NODE)continue;
    const match=text.data.match(/^([^：:\n]+)(?:：\s*|:\s+)/);
    if(!match)continue;
    const value=document.createElement('span');
    text.deleteData(0,match[0].length);
    value.append(...li.childNodes);
    const key=document.createElement('span');key.textContent=match[1].trim();
    li.classList.add('field');li.append(key,value);
   }
   if(node.children.length && [...node.children].every(li=>li.classList.contains('field')))node.classList.add('fields');
  }
 }
})();
