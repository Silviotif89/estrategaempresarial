(()=>{
  const root=document.querySelector('[data-session]');
  if(!root)return;
  const q=id=>document.getElementById(id), build=(tag,value)=>{const o=document.createElement(tag);o.textContent=value;return o};
  let terms;try{terms=JSON.parse(q('termsData')?.textContent||'[]')}catch{terms=[]}
  const fold=t=>t.toLocaleLowerCase('es').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  function definitions(){
    const needle=fold(q('lookup').value.trim());const rows=terms.filter(([key,value])=>fold(key+' '+value).includes(needle));
    q('definitions').replaceChildren(...rows.flatMap(([key,value])=>[build('dt',key),build('dd',value)]));
    q('noTerms').hidden=!!rows.length;
  }
  q('lookup').addEventListener('input',definitions);definitions();
  for(const button of document.querySelectorAll('[data-dialog]'))button.addEventListener('click',()=>{
    const d=q(button.dataset.dialog);if(d&&!d.open)d.showModal();
  });
  const timerDialog=q('classClock');
  const selector=q('clockMode'), time=q('clockTime'), mini=q('clockMini'), btn=q('clockRun');
  let anchor=null,elapsed=0,mode=0;
  function draw(){
    const ms=elapsed+(anchor===null?0:performance.now()-anchor);
    const rem=mode?Math.max(0,mode*60000-ms):ms;
    const sec=mode?Math.ceil(rem/1000):Math.floor(rem/1000);
    const fmt=n=>String(n).padStart(2,'0');
    const display=fmt(Math.floor(sec/60))+':'+fmt(sec%60);
    time.textContent=display;mini.textContent=display;
    mini.hidden=anchor===null&&elapsed===0;
    if(mode&&rem<=0&&anchor!==null){anchor=null;elapsed=mode*60000;btn.textContent='Iniciar';q('clockStatus').textContent='Tiempo terminado.'}
  }
  function reset(){anchor=null;elapsed=0;btn.textContent='Iniciar';q('clockStatus').textContent='';draw()}
  selector.addEventListener('change',()=>{mode=Number(selector.value);reset()});
  btn.addEventListener('click',()=>{
    if(anchor!==null){elapsed+=performance.now()-anchor;anchor=null;btn.textContent='Continuar'}
    else {if(mode&&elapsed>=mode*60000)elapsed=0;anchor=performance.now();btn.textContent='Pausar';q('clockStatus').textContent=''}
    draw();
  });
  q('clockReset').addEventListener('click',reset);setInterval(draw,160);draw();
  const stage=document.querySelector('.stage');
  for(const pause of document.querySelectorAll('.class-pause')){
    const out=pause.querySelector('[data-feedback]');
    const opts=[...pause.querySelectorAll('[data-explain]')];
    for(const opt of opts)opt.addEventListener('click',()=>{
      for(const choice of opts)choice.setAttribute('aria-pressed',String(choice===opt));
      out.dataset.correct=opt.dataset.correct;out.hidden=false;out.textContent=opt.dataset.explain;
    });
  }
  const slides=[...document.querySelectorAll('[data-slide]')];
  if(!slides.length)return;
  let i=0;
  function address(){const value=Number(new URLSearchParams(location.hash.slice(1)).get('p'));return Number.isInteger(value)&&value>0?value-1:0}
  function go(next,update=true,focus=false){
    i=Math.max(0,Math.min(next,slides.length-1));
    for(let k=0;k<slides.length;k++){slides[k].hidden=k!==i;slides[k].classList.toggle('enter',k===i)}
    if(stage) stage.dataset.tone=slides[i].dataset.tone||'theory';
    if(update)history.replaceState(null,'','#p='+(i+1));
    q('count').textContent=(i+1)+' / '+slides.length;q('prevSlide').disabled=i===0;q('nextSlide').disabled=i===slides.length-1;
    q('progress').style.width=((i+1)*100/slides.length)+'%';
    if(focus)slides[i].querySelector('h1').focus({preventScroll:true});
  }
  go(address(),false);addEventListener('hashchange',()=>go(address(),false));
  q('prevSlide').onclick=()=>go(i-1);q('nextSlide').onclick=()=>go(i+1);
  for(const b of document.querySelectorAll('[data-jump]'))b.onclick=()=>{q('classIndex').close();go(Number(b.dataset.jump),true,true)};
  function projection(){
    const active=document.body.classList.toggle('full');q('project').setAttribute('aria-pressed',String(active));q('project').textContent=active?'Mostrar visual':'Proyección';
    if(v){if(active)v.pause();else if(!isPaused&&!document.hidden)v.play().catch(()=>{})}
  }
  const v=q('visualVideo'), m=q('visualMotion');let isPaused=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function motion(){
    m.textContent=isPaused?'Reproducir animación':'Pausar animación';m.setAttribute('aria-pressed',String(isPaused));
    if(isPaused||document.hidden||document.body.classList.contains('full'))v.pause();else v.play().catch(()=>{});
  }
  if(v){m.onclick=()=>{isPaused=!isPaused;motion()};document.addEventListener('visibilitychange',motion);motion()}
  q('project').onclick=projection;
  addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.defaultPrevented||document.querySelector('dialog[open]')||e.target.closest('input,textarea,select,[contenteditable]'))return;
    if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();go(i+1)}
    if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();go(i-1)}
    if(e.key.toLowerCase()==='i')q('classIndex').showModal();
    if(e.key.toLowerCase()==='d')q('classGlossary').showModal();
    if(e.key.toLowerCase()==='t')timerDialog.showModal();
    if(e.key.toLowerCase()==='f')projection();
  });
})();
