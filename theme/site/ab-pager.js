(()=>{
const cards=[...document.querySelectorAll('.ab-card')],pager=document.querySelector('.ab-pager');
if(!pager)return;
if(!cards.length){pager.remove();return;}
const size=20,pages=Math.max(1,Math.ceil(cards.length/size));
function clamp(n){return Math.max(1,Math.min(pages,Math.trunc(Number(n))||1))}
function draw(n,scroll=false){
 const page=clamp(n);
 cards.forEach((card,i)=>card.hidden=Math.floor(i/size)!==page-1);
 pager.replaceChildren();
 function go(p){
  const u=new URL(location.href);const target=clamp(p);
  if(target===page)return;
  if(target===1)u.searchParams.delete('page');else u.searchParams.set('page',target);
  u.hash='';history.pushState(history.state,'',u);draw(target,true)
 }
 function btn(text,fn,root=pager){const b=document.createElement('button');b.type='button';b.textContent=text;b.onclick=fn;root.append(b);return b}
 if(page>1)btn('‹ 上一页',()=>go(page-1));
 let prev=0;
 for(let p=1;p<=pages;p++){
  if(p!==1&&p!==pages&&Math.abs(p-page)>2)continue;
  if(p-prev>1)btn('…',()=>{}).disabled=true;prev=p;
  const b=btn(String(p),()=>go(p));if(page===p)b.setAttribute('aria-current','page')
 }

 btn('下一页 ›',()=>go(page+1)).disabled=page===pages;
 const wrap=document.createElement('span');wrap.className='jump';pager.append(wrap);
 const input=document.createElement('input');input.type='text';input.inputMode='numeric';input.autocomplete='off';
 input.setAttribute('aria-label','跳转页码');input.placeholder='1';input.title='可输入 1 至 '+pages;wrap.append(input);
 const trigger=btn('跳转 »',jump,wrap);
 function state(open){
  wrap.className=open?'jump open':'jump';trigger.textContent=open?'»':'跳转 »';
  trigger.setAttribute('aria-expanded',String(open));input.value='';
  if(open)input.focus()
 }
 function jump(){
  if(wrap.className==='jump'){state(true);return}
  if(!/^\d+$/.test(input.value.trim())){input.focus();return}
  const target=clamp(input.value);state(false);go(target)
 }
 state(false);
 input.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();jump()}else if(e.key==='Escape'){state(false);trigger.focus()}};
 wrap.onfocusout=e=>{if(!wrap.contains(e.relatedTarget))state(false)};
 if(scroll)document.querySelector('.ab-heading').scrollIntoView({block:'start'})
}
const current=()=>new URL(location.href).searchParams.get('page');
draw(current());window.addEventListener('popstate',()=>draw(current(),true));
})();
(()=>{const copy=document.querySelector('#ab-copy');
if(copy)copy.onclick=async()=>{try{await navigator.clipboard.writeText(copy.previousElementSibling.textContent);copy.textContent='已复制'}catch{copy.textContent='请手动复制'}};
})();
