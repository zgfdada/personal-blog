(()=>{
const links=[...document.querySelectorAll('.reader .toc-reader a')],heads=links.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1)))),bar=document.querySelector('#progress'),aside=document.querySelector('.reader .toc-reader'),dialog=document.querySelector('#viewer');
function tick(){
 const max=document.documentElement.scrollHeight-innerHeight;
 bar.style.width=Math.min(100,100*scrollY/Math.max(1,max))+'%';
 let n=scrollY>=max-2?heads.length-1:Math.max(0,heads.findLastIndex(h=>h&&h.getBoundingClientRect().top<=document.querySelector('#sitebar').offsetHeight+60));
 links.forEach((a,i)=>a.classList.toggle('on',i===n))
}
addEventListener('scroll',tick,{passive:true});addEventListener('resize',tick);tick();
aside.querySelector('strong').onclick=()=>aside.classList.toggle('open');
aside.querySelector('button').onclick=()=>scrollTo({top:0,behavior:'smooth'});
for(const a of links)a.onclick=()=>aside.classList.remove('open');
dialog.onclick=()=>dialog.close();
for(const img of document.querySelectorAll('.reader .copy img')){
 img.tabIndex=0;img.onclick=()=>{dialog.replaceChildren(img.cloneNode());dialog.showModal()};img.onkeydown=e=>{if(e.key==='Enter')img.click()}
}
})();
(()=>{const copy=document.querySelector('#ab-copy');
if(copy)copy.onclick=async()=>{try{await navigator.clipboard.writeText(copy.previousElementSibling.textContent);copy.textContent='已复制'}catch{copy.textContent='请手动复制'}};})();

document.querySelector('.tip-code')?.addEventListener('click',e=>{
 const viewer=document.querySelector('#viewer'),qr=e.currentTarget.querySelector('img').cloneNode();
 qr.loading='eager';viewer.replaceChildren(qr);viewer.showModal()
})
