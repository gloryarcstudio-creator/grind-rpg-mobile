// Экран загрузки страницы: тот же, что рисует сама игра (Loading.cs). Нужен раньше неё, пока скачиваются файлы. Советы собирает pack.py из Loading.cs и словаря.
{const $=i=>document.getElementById(i),look=new URLSearchParams(location.search),get=k=>{try{return look.has('test')?null:localStorage.getItem(k)}catch{return null}};
const lang=look.get('lang')||get('ember.lang')||'ru',land=Math.min(5,Math.max(0,+(look.get('land')??get('ember.land'))||0)),tips=self.tips[lang]||self.tips.en;
for(const[id,end]of[['back','.jpg'],['mid','.webp'],['front','.webp']]){const i=$(id);i.onload=()=>i.classList.add('on');i.src='loading/'+id+land+end;}
$('logo').src='loading/logo_'+(self.tips[lang]?lang:'en')+'.webp';$('msg').textContent=tips[(+get('ember.tip')||0)%tips.length];
for(let n=0;n<16;n++){const b=document.createElement('b'),s=8+Math.random()*16;b.style.cssText=`left:${Math.random()*100}%;bottom:-3%;width:calc(var(--u)*${s});height:calc(var(--u)*${s});animation-duration:${3.2+Math.random()*2.6}s;animation-delay:-${Math.random()*6}s`;$('load').insertBefore(b,$('front'));}}
