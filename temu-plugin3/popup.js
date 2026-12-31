document.getElementById('b').onclick=()=>{chrome.runtime.sendMessage({type:'connect'},()=>{document.getElementById('s').textContent='已发起连接';});};
