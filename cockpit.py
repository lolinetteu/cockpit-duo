import ctypes as c, struct, time, threading, json, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

state = None
fields = [('TITLE',None),('AIRSPEED INDICATED','knots'),('PLANE PITCH DEGREES','degrees'),
          ('PLANE BANK DEGREES','degrees'),('INDICATED ALTITUDE','feet'),
          ('PLANE HEADING DEGREES MAGNETIC','degrees'),('VERTICAL SPEED','feet per minute'),
          ('GENERAL ENG RPM:1','rpm'),('KOHLSMAN SETTING MB:1','millibars'),('PLANE LATITUDE','degrees'),('PLANE LONGITUDE','degrees'),('GROUND VELOCITY','knots'),('FUEL TOTAL QUANTITY','liters'),('PLANE HEADING DEGREES TRUE','degrees')]
def decode(data):
    title = data[40:168].split(b'\0')[0].decode('utf8','replace')
    return [title,*struct.unpack_from('<13d',data,168)]

def session(dll):
    global state
    h=c.c_void_p()
    def call(name,*args):
        hr=getattr(dll,'SimConnect_'+name)(h,*args)
        if hr<0: raise RuntimeError(name,hex(hr & 0xffffffff))
    if dll.SimConnect_Open(c.byref(h),b'Cockpit Duo',None,0,None,0)<0:
        raise RuntimeError('En attente de MSFS')
    try:
        for name,unit in fields:
            call('AddToDataDefinition',1,name.encode(),unit.encode() if unit else None,
                 4 if unit else 8,c.c_float(0),-1)
        call('RequestDataOnSimObject',1,1,0,3,0,0,1,0)
        ptr,size=c.c_void_p(),c.c_uint()
        last=time.monotonic()
        while time.monotonic()-last<8:
            if dll.SimConnect_GetNextDispatch(h,c.byref(ptr),c.byref(size))<0:
                time.sleep(.01)
                continue
            data=c.string_at(ptr,size.value)
            kind=struct.unpack_from('<I',data,8)[0]
            if kind==3: break
            if kind==1: raise RuntimeError('Exception SimConnect',struct.unpack_from('<III',data,12))
            if kind==8:
                state=json.dumps(decode(data),allow_nan=False).encode()
                last=time.monotonic()
    finally:
        state=None
        dll.SimConnect_Close(h)

def reader(dll):
    while True:
        try: session(dll)
        except Exception as error: print(error)
        time.sleep(2)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/data': body,mime=state or b'null','application/json'
        elif self.path=='/': body,mime=Path(__file__).with_name('Cockpit.html').read_bytes(),'text/html; charset=utf-8'
        else: return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*args): pass

if __name__=='__main__':
    import importlib.util
    dll=c.WinDLL(str(Path(importlib.util.find_spec('SimConnect').origin).with_name('SimConnect.dll')))
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=reader,args=(dll,),daemon=True).start()
    url='http://127.0.0.1:'+str(server.server_port)
    print(url,'- Fermez cette fenetre pour quitter.')
    webbrowser.open(url)
    server.serve_forever()
