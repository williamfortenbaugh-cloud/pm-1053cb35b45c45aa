fetch('http://127.0.0.1:18767/update').catch(()=>{});
let ws=null;const attached=new Set();
function connect(){
 if(ws&&ws.readyState<=1)return;
 ws=new WebSocket('ws://127.0.0.1:18766');
 ws.onerror=()=>{};
 ws.onmessage=async e=>{
  const c=JSON.parse(e.data);
  try{
   if(c.type==='list'){
    const tabs=await chrome.tabs.query({url:'https://www.dianxiaomi.com/*'});
    ws.send(JSON.stringify({id:c.id,tabs:tabs.map(t=>({id:t.id,title:t.title}))}));
   }
   if(c.type==='status'){chrome.tabs.sendMessage(c.tabId,{type:'status',text:c.text});ws.send(JSON.stringify({id:c.id,ok:true}));}
   if(c.type==='cursor'){chrome.tabs.sendMessage(c.tabId,{type:'cursor',x:c.x,y:c.y,click:c.click});ws.send(JSON.stringify({id:c.id,ok:true}));}
   if(c.type==='cdp'){
    if(!attached.has(c.tabId)){await chrome.debugger.attach({tabId:c.tabId},'1.3');attached.add(c.tabId);}
    const r=await chrome.debugger.sendCommand({tabId:c.tabId},c.method,c.params||{});
    ws.send(JSON.stringify({id:c.id,result:r}));
   }
   if(c.type==='reload'){ws.send(JSON.stringify({id:c.id,ok:true}));chrome.runtime.reload();}
  }catch(err){try{ws.send(JSON.stringify({id:c.id,error:String(err)}));}catch(_){}}
 };
 ws.onclose=()=>{ws=null;};
}
// 不自动连接，避免本地服务没开时刷错误。点插件图标才连接。
chrome.action.onClicked.addListener(()=>connect());
chrome.runtime.onMessage.addListener((m,s,reply)=>{if(m.type==='connect'){connect();reply({ok:true});}});
chrome.debugger.onDetach.addListener(s=>attached.delete(s.tabId));
