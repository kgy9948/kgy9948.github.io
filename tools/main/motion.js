/* 움직이는 그림 (namu/site): 보이는 동안만 움직임. 움직임 줄이기를 켜면 그려 둔 그대로 멈춰 있음 */
(()=>{if(window.kgyMo||matchMedia('(prefers-reduced-motion:reduce)').matches)return;const E={l:t=>t,i:t=>t**3,io:t=>t<.5?4*t**3:1-(2-2*t)**3/2,b:t=>(t-=1)*t*(2.5*t+1.5)+1,o:t=>1-(1-t)**3},P=Math.PI,on=new Set;let run=0,last=0;
const parse=e=>{const o={e,x:54,y:54,m:[]};for(const q of e.dataset.m.split(';')){const w=q.trim().split(' '),k=w[0],n=w.slice(1).filter(v=>!E[v]).map(Number);if(k==='p')[o.x,o.y]=n;else if(k&&k!=='mod')o.m.push([k,n,E[w[5]]||E.o])}return o};
const draw=(s,ms)=>{for(const p of s.p){let x=0,y=0,r=0,X=1,Y=1,a=1;for(const[k,n,f]of p.m){let v;if(k[0]==='w')v=n[0]*Math.sin((ms+(n[2]||0))/n[1]*2*P);else{const t=Math.min(1,Math.max(0,(ms-n[0])/(n[1]-n[0])));if(k==='sh'){if(t>0&&t<1)r+=Math.sin((ms-n[0])/1e3*P*22)*n[2]*(1-t);continue}v=n[2]+(n[3]-n[2])*f(t)}
if(k==='x'||k==='wx')x+=v;else if(k==='y'||k==='wy')y+=v;else if(k==='r'||k==='wr')r+=v;else if(k==='a')a*=v;else{if(k!=='sy')X*=v;if(k!=='sx')Y*=v}}
a=Math.max(0,Math.min(1,a));if(p.a!==a)p.e.setAttribute('opacity',p.a=a);if(a||p.m.length<2)p.e.setAttribute('transform',`translate(${p.x+x} ${p.y+y}) rotate(${r}) scale(${X} ${Y}) translate(${-p.x} ${-p.y})`)}};
const tick=n=>{const d=Math.min(50,n-last);last=n;for(const s of on){s.ms+=d;if(s.once){if(s.ms>s.t){on.delete(s);continue}}else s.ms%=s.t;draw(s,s.ms)}run=on.size?requestAnimationFrame(tick):0};
const go=()=>{if(!run&&on.size){last=performance.now();run=requestAnimationFrame(tick)}},io=new IntersectionObserver(l=>{for(const i of l){const s=i.target.kmo;i.isIntersecting?on.add(s):on.delete(s)}go()},{rootMargin:'40px'});
const add=v=>{if(v.kmo)return;v.querySelectorAll('.s').forEach(g=>{const c=g.firstElementChild.cloneNode();c.setAttribute('fill','#000');c.setAttribute('fill-opacity','.26');c.setAttribute('transform','translate(1.1 1.9)');g.prepend(c)});
const s=v.kmo={v,t:+v.dataset.t,once:'once'in v.dataset,ms:+v.dataset.from||0,p:[...v.querySelectorAll('[data-m]')].map(parse)};if(s.once){on.add(s);go()}else io.observe(v)};
window.kgyMo={add,scan(){document.querySelectorAll('svg.kmo').forEach(add)},replay(r){r.querySelectorAll('svg.kmo[data-once]').forEach(v=>{add(v);v.kmo.ms=0;on.add(v.kmo)});go()},at(v,ms){add(v);on.delete(v.kmo);io.unobserve(v);draw(v.kmo,ms)}};
kgyMo.scan();document.addEventListener('DOMContentLoaded',kgyMo.scan)})();
