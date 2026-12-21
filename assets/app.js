(function(){
var root=document.body.dataset.root||'';
// mobile menu
var m=document.querySelector('.menu'),s=document.getElementById('side');
m.addEventListener('click',function(){m.setAttribute('aria-expanded',s.classList.toggle('open'))});
var cur=s.querySelector('[aria-current]');if(cur&&cur.offsetTop>s.clientHeight-60)s.scrollTop=cur.offsetTop-120;
// open a collapsed section when a link points at it
function openHash(){var id=decodeURIComponent(location.hash.slice(1)),d=id&&document.getElementById(id);if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView()}}
addEventListener('hashchange',openHash);openHash();
// search
var q=document.getElementById('q'),box=document.getElementById('hits'),on=-1;
function esc(t){return t.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function norm(t){return t.toLowerCase().replace(/[’']/g,'')}
var idx=null;
function run(){
  var w=norm(q.value).split(/\s+/).filter(Boolean);on=-1;
  if(!w.length){box.hidden=true;return}
  if(!idx)idx=(window.INDEX||[]).map(function(r){return{r:r,t:norm(r[0]+' '+r[3]+' '+r[2]),b:norm(r[4])}});
  var out=[];
  idx.forEach(function(x){var sc=0;for(var i=0;i<w.length;i++){var a=(' '+x.t).indexOf(' '+w[i]);if(a>=0)sc+=10;else if(x.t.indexOf(w[i])>=0)sc+=6;else if(x.b.indexOf(w[i])>=0)sc+=1;else return}
    if(x.r[3]==='Week page')sc+=.5;out.push([sc,x.r])});
  out.sort(function(a,b){return b[0]-a[0]});
  box.innerHTML=out.length?out.slice(0,30).map(function(o){var r=o[1],ext=/^https?:/.test(r[1]),file=/^files\//.test(r[1]);
    return '<a href="'+esc((ext?'':root)+r[1])+'"'+(ext||file?' target="_blank" rel="noopener"':'')+'><b>'+esc(r[0])+'</b><span class="src '+r[2]+'">'+({canvas:'Canvas',kat:'Kat',both:'Week'}[r[2]])+'</span><small>'+esc(r[3])+'</small></a>'}).join(''):'<p>No matches. Try a topic like “chain rule” or “flux”.</p>';
  box.hidden=false}
q.addEventListener('input',run);q.addEventListener('focus',run);
q.addEventListener('keydown',function(e){var a=box.querySelectorAll('a');
  if(e.key==='Escape'){box.hidden=true;return}
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(!a.length)return;on=(on+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach(function(x,i){x.classList.toggle('on',i===on)});a[on].scrollIntoView({block:'nearest'})}
  if(e.key==='Enter'&&a.length&&!box.hidden)a[Math.max(on,0)].click()});
document.addEventListener('click',function(e){if(!e.target.closest('.search'))box.hidden=true});
// zip downloads: fetch the listed files and pack them in the browser (stored, not recompressed)
var T=null;function crc(b){if(!T){T=new Uint32Array(256);for(var n=0;n<256;n++){var c=n;for(var k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;T[n]=c>>>0}}
  var r=0xFFFFFFFF;for(var i=0;i<b.length;i++)r=T[(r^b[i])&255]^(r>>>8);return(r^0xFFFFFFFF)>>>0}
function pack(files){var enc=new TextEncoder(),parts=[],cd=[],off=0,cdl=0;
  files.forEach(function(f){var n=enc.encode(f.name),c=crc(f.data),L=f.data.length;
    function head(sig,extra){var v=new DataView(new ArrayBuffer(sig===0x04034b50?30:46)),o=0;function u16(x){v.setUint16(o,x,true);o+=2}function u32(x){v.setUint32(o,x,true);o+=4}
      u32(sig);if(extra)u16(20);u16(20);u16(0x800);u16(0);u16(0);u16(0x5D95);u32(c);u32(L);u32(L);u16(n.length);u16(0);if(extra){u16(0);u16(0);u16(0);u32(0);u32(off)}return v.buffer}
    parts.push(head(0x04034b50),n,f.data);cd.push(head(0x02014b50,true),n);cdl+=46+n.length;off+=30+n.length+L});
  var v=new DataView(new ArrayBuffer(22));v.setUint32(0,0x06054b50,true);v.setUint16(8,files.length,true);v.setUint16(10,files.length,true);v.setUint32(12,cdl,true);v.setUint32(16,off,true);
  return new Blob(parts.concat(cd,[v.buffer]),{type:'application/zip'})}
document.querySelectorAll('.zip').forEach(function(b){b.addEventListener('click',async function(){
  var list=JSON.parse(b.dataset.files),msg=b.parentNode.querySelector('.zipmsg'),out=[];
  if(location.protocol==='file:'){msg.textContent='Zip downloads work once the site is on GitHub Pages. For now, use the download button next to each file.';return}
  b.disabled=true;
  try{for(var i=0;i<list.length;i++){msg.textContent='Getting file '+(i+1)+' of '+list.length+'…';var r=await fetch(root+list[i][0]);if(!r.ok)throw new Error(list[i][0]);out.push({name:list[i][1],data:new Uint8Array(await r.arrayBuffer())})}
    var a=document.createElement('a');a.href=URL.createObjectURL(pack(out));a.download=b.dataset.name+'.zip';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},60000);
    msg.textContent='Saved '+b.dataset.name+'.zip';
  }catch(err){msg.textContent='The download stopped partway. Check your connection and try again.'}
  b.disabled=false})});
})();
