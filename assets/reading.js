/* Native anchors and details work without this enhancement. */
(()=>{
 const menus=[...document.querySelectorAll('.wl-contents,.wl-site-menu')];
 menus.forEach(menu=>menu.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{menu.open=false})));
 document.addEventListener('click',e=>menus.forEach(m=>{if(!m.contains(e.target))m.open=false}));
 document.addEventListener('keydown',e=>{if(e.key==='Escape')menus.forEach(m=>{if(m.open){m.open=false;m.querySelector('summary').focus()}})});
 const links=[...document.querySelectorAll('.wl-shortcuts a')];
 if(links.length){
  let queued=false;
  function update(){let current=links[0],nearest=-Infinity;for(const a of links){const target=document.getElementById(a.hash.slice(1));if(target){const top=target.getBoundingClientRect().top;if(top<=130&&top>nearest){nearest=top;current=a}}}links.forEach(a=>{if(a===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});queued=false}
  addEventListener('scroll',()=>{if(!queued){queued=true;requestAnimationFrame(update)}},{passive:true});document.addEventListener('toggle',()=>requestAnimationFrame(update),true);update();
 }
 let printClosed=[];
 addEventListener('beforeprint',()=>{printClosed=[...document.querySelectorAll('details:not([open])')].filter(d=>!menus.includes(d));printClosed.forEach(d=>{d.open=true})});
 addEventListener('afterprint',()=>printClosed.forEach(d=>{d.open=false}));
})();
