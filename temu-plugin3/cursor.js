const cur=document.createElement('div');
cur.innerHTML='➤';
cur.style.cssText='position:fixed;z-index:999999;font-size:36px;color:#000;text-shadow:0 0 3px #fff;pointer-events:none;transition:all .35s;left:0;top:0;display:none;transform:rotate(-45deg)';
document.body.appendChild(cur);
const bar=document.createElement('div');
bar.style.cssText='position:fixed;bottom:20px;left:50%;transform:translateX(-50%);z-index:999999;background:#111;color:#fff;padding:6px 16px;border-radius:0 0 10px 10px;font-size:14px;display:none';
document.body.appendChild(bar);
chrome.runtime.onMessage.addListener(m=>{
 if(m.type==='cursor'){cur.style.display='block';cur.style.left=m.x+'px';cur.style.top=m.y+'px';
  if(m.click){cur.style.fontSize='30px';setTimeout(()=>cur.style.fontSize='22px',200);}}
 if(m.type==='status'){bar.style.display='block';bar.textContent=m.text;}
});
