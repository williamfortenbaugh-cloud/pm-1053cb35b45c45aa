# 本地控制服务 + GitHub自动更新
import asyncio, json, urllib.request, os, threading, time, hashlib
try:
    import websockets
except ImportError:
    import subprocess,sys
    subprocess.check_call([sys.executable,'-m','pip','install','websockets','-q'])
    import websockets
BASE='https://raw.githubusercontent.com/williamfortenbaugh-cloud/pm-1053cb35b45c45aa/main/temu-plugin3/'
FILES=['background.js','cursor.js','manifest.json','popup.html','popup.js','server.py','command.json']
HERE=os.path.dirname(os.path.abspath(__file__))
def check_update():
    while True:
        changed=[]
        for f in FILES:
            try:
                data=urllib.request.urlopen(BASE+f,timeout=20).read()
                path=os.path.join(HERE,f)
                old=open(path,'rb').read() if os.path.exists(path) else b''
                if hashlib.md5(data).hexdigest()!=hashlib.md5(old).hexdigest():
                    open(path,'wb').write(data);changed.append(f)
            except Exception as e:
                print('更新检查失败',f,e)
        if changed:print('已自动更新:',changed,'去扩展页点刷新')
        time.sleep(10)
threading.Thread(target=check_update,daemon=True).start()
from http.server import BaseHTTPRequestHandler,HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        threading.Thread(target=lambda:[check_update_once()],daemon=True).start()
        self.send_response(200);self.send_header('Access-Control-Allow-Origin','*');self.end_headers();self.wfile.write(b'ok')
    def log_message(self,*a):pass
def check_update_once():
    for f in FILES:
        try:
            data=urllib.request.urlopen(BASE+f,timeout=20).read()
            path=os.path.join(HERE,f)
            old=open(path,'rb').read() if os.path.exists(path) else b''
            if hashlib.md5(data).hexdigest()!=hashlib.md5(old).hexdigest():
                open(path,'wb').write(data);print('已自动更新:',f)
        except Exception as e:print('更新失败',f,e)
threading.Thread(target=lambda:HTTPServer(('127.0.0.1',18767),H).serve_forever(),daemon=True).start()
async def main():
    async def handler(ws):
        print('插件已连接')
        await ws.send(json.dumps({'id':1,'type':'list'}))
        msg=json.loads(await ws.recv())
        print('店小秘页面:',msg.get('tabs'))
        tabs=msg.get('tabs') or []
        if tabs:
            tid=tabs[0]['id']
            await ws.send(json.dumps({'id':2,'type':'status','tabId':tid,'text':'测试：插件已连接，正在控制此页'}))
            print(await ws.recv())
            await ws.send(json.dumps({'id':3,'type':'cursor','tabId':tid,'x':400,'y':300,'click':True}))
            print(await ws.recv())
        last_id=0
        while True:
            await asyncio.sleep(5)
            try:
                cmd=json.loads(urllib.request.urlopen(BASE+'command.json',timeout=15).read())
                if cmd.get('id',0)>last_id and cmd.get('type')!='none':
                    last_id=cmd['id']
                    print('执行指令',cmd)
                    if tabs and cmd.get('type') in ('status','cursor'):
                        cmd['tabId']=tabs[0]['id']
                    await ws.send(json.dumps(cmd))
                    print('结果',await ws.recv())
            except Exception as e:
                print('指令检查失败',e)
    async with websockets.serve(handler,'127.0.0.1',18766):
        print('服务已启动，自动更新已开启（每60秒查一次）')
        await asyncio.Future()
asyncio.run(main())
