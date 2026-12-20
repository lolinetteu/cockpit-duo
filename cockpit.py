import queue
import ctypes as c, struct, time, threading, json, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

state = None
status = "Initialisation"
def report(message):
    global status
    if status != message:
        status = message
        print(message, flush=True)

fields = [('TITLE',None),('AIRSPEED INDICATED','knots'),('PLANE PITCH DEGREES','degrees'),
          ('PLANE BANK DEGREES','degrees'),('INDICATED ALTITUDE','feet'),
          ('PLANE HEADING DEGREES MAGNETIC','degrees'),('VERTICAL SPEED','feet per second'),
          ('GENERAL ENG RPM:1','rpm'),('KOHLSMAN SETTING MB:1','millibars'),('PLANE LATITUDE','degrees'),('PLANE LONGITUDE','degrees'),('GROUND VELOCITY','knots'),('FUEL TOTAL QUANTITY','liters'),('PLANE HEADING DEGREES TRUE','degrees')]
extras = [
    ('ELEVATOR TRIM PCT','percent over 100'), ('TURN INDICATOR RATE','radians per second'),
    ('TURN COORDINATOR BALL','position'), ('COM ACTIVE FREQUENCY:1','MHz'),
    ('NAV ACTIVE FREQUENCY:1','MHz'), ('GENERAL ENG OIL TEMPERATURE:1','celsius'),
    ('GENERAL ENG OIL PRESSURE:1','psi'), ('ELECTRICAL MAIN BUS VOLTAGE','volts'),
    ('FLAPS HANDLE PERCENT','percent'),
    ('GENERAL ENG FUEL PRESSURE:1','psi'), ('FLAPS HANDLE INDEX','number'),
    ('FUEL TOTAL CAPACITY','liters'),
    ('GPS GROUND MAGNETIC TRACK','radians'), ('GENERAL ENG FUEL PUMP ON:1','bool'),
    ('GENERAL ENG GENERATOR ACTIVE:1','bool'), ('PITOT HEAT','bool'),
    ('LIGHT LANDING ON','bool'), ('TRAILING EDGE FLAPS LEFT PERCENT','percent over 100'),
    ('GENERAL ENG FUEL PUMP SWITCH:1','bool'),
    ('LIGHT BEACON','bool'), ('LIGHT NAV','bool'), ('LIGHT LANDING','bool'),
    ('LIGHT TAXI','bool'), ('ELECTRICAL MASTER BATTERY:1','bool'),
    ('GENERAL ENG GENERATOR SWITCH:1','bool'), ('AVIONICS MASTER SWITCH:1','bool'),
    ('NAV STANDBY FREQUENCY:1','MHz'), ('NAV ACTIVE FREQUENCY:2','MHz'),
    ('NAV STANDBY FREQUENCY:2','MHz'), ('COM STANDBY FREQUENCY:1','MHz'),
    ('COM ACTIVE FREQUENCY:2','MHz'), ('COM STANDBY FREQUENCY:2','MHz'),
    ('AIRSPEED TRUE','knots'), ('ENG FUEL FLOW GPH:1','gallons per hour'),
    ('GENERAL ENG EXHAUST GAS TEMPERATURE:1','fahrenheit'), ('SUCTION PRESSURE','inHg'),
    ('GENERAL ENG ELAPSED TIME:1','hours'), ('ELECTRICAL BATTERY LOAD','amperes'),
    ('AMBIENT TEMPERATURE','celsius'), ('ZULU TIME','seconds'),
    ('TRANSPONDER CODE:1','BCO16'), ('GPS IS ACTIVE WAY POINT','bool'),
    ('GPS WP DISTANCE','meters'), ('GPS WP BEARING','radians'),
    ('GPS WP DESIRED TRACK','radians'), ('GPS WP CROSS TRK','meters'),
    ('GPS WP PREV ID',None), ('GPS WP NEXT ID',None),
    ('AUTOPILOT HEADING LOCK DIR','degrees'), ('TRANSPONDER STATE:1','number'),
    ('PROP RPM:1','rpm'), ('GENERAL ENG THROTTLE LEVER POSITION:1','percent'),
    ('RECIP ENG CYLINDER HEAD TEMPERATURE:1','celsius'), ('LIGHT STROBE','bool')
]

# Index in the telemetry array and whitelisted simulator event.
controls = {
    'beacon': (33,'TOGGLE_BEACON_LIGHTS'),
    'nav': (34,'TOGGLE_NAV_LIGHTS'),
    'landing': (35,'LANDING_LIGHTS_SET'),
    'taxi': (36,'TOGGLE_TAXI_LIGHTS'),
    'battery': (37,'TOGGLE_MASTER_BATTERY'),
    'alt': (38,'TOGGLE_ALTERNATOR1'),
    'pump': (32,'TOGGLE_ELECT_FUEL_PUMP1'),
    'strobe': (67,'STROBES_SET'),
    'radio': (39,'AVIONICS_MASTER_SET')
}
commands = queue.Queue(maxsize=8)

def dispatch(values, call, remember, mapped):
    # Execute only on the SimConnect thread, against fresh aircraft data.
    try:
        when,title,key,target = commands.get_nowait()
    except queue.Empty:
        return
    index,event = controls[key]
    if time.monotonic()-when>1 or title!=values[0] or values[index] is None:
        return
    if bool(values[index]) == target:
        return
    event_id = 100+index
    try:
        if key not in mapped:
            call('MapClientEventToSimEvent',event_id,event.encode())
            remember(event,True)
            mapped.add(key)
        call('TransmitClientEvent',0,event_id,int(target),1,0x10)
        remember(event,True)
    except RuntimeError as err:
        print(event,err)

def decode(data):
    title = data[40:168].split(b'\0')[0].decode('utf8','replace')
    values = [title,*struct.unpack_from('<13d',data,168)]
    values[6] *= 60
    return values

def session(dll):
    global state
    h=c.c_void_p()
    def call(name,*args):
        hr=getattr(dll,'SimConnect_'+name)(h,*args)
        if hr<0: raise RuntimeError(name,hex(hr & 0xffffffff))
    # SIMCONNECT_OPEN_CONFIGINDEX_LOCAL ignores remote SimConnect.cfg settings.
    failures = []
    for index,mode in [(-1,"local"),(0,"défaut")]:
        h = c.c_void_p()
        hr = dll.SimConnect_Open(c.byref(h),b'Cockpit Duo',None,0,None,index)
        if hr >= 0 and h.value:
            break
        failures.append(f"{mode} 0x{hr & 0xffffffff:08X}")
    else:
        raise RuntimeError("SimConnect_Open — " + ", ".join(failures) +
                           ". Nouvelle tentative toutes les 2 s.")
    try:
        report("SimConnect ouvert. En attente des données de vol…")
        packets = {}
        def remember(label, extra=False):
            packet = c.c_uint()
            if dll.SimConnect_GetLastSentPacketID(h,c.byref(packet)) >= 0:
                packets[packet.value] = label
                if extra: optional.add(packet.value)
        for name,unit in fields:
            call('AddToDataDefinition',1,name.encode(),unit.encode() if unit else None,
                 4 if unit else 8,c.c_float(0),-1)
            remember(name)
        call('RequestDataOnSimObject',1,1,0,3,0,0,1,0)
        remember("requête de vol")
        mapped = set()
        optional = set()
        readings = [None] * len(extras)
        for key,(name,unit) in enumerate(extras,2):
            try:
                call('AddToDataDefinition',key,name.encode(),unit.encode() if unit else None,
                     4 if unit else 8,c.c_float(0),-1)
                remember(name, True)
                call('RequestDataOnSimObject',key,key,0,3,0,0,4,0)
                remember(name, True)
            except RuntimeError as err:
                print(name,err)
        ptr,size=c.c_void_p(),c.c_uint()
        last=time.monotonic()
        while time.monotonic()-last<8:
            if dll.SimConnect_GetNextDispatch(h,c.byref(ptr),c.byref(size))<0:
                time.sleep(.01)
                continue
            data=c.string_at(ptr,size.value)
            kind=struct.unpack_from('<I',data,8)[0]
            if kind==3: raise RuntimeError('FS2024 a fermé la connexion.')
            if kind==1:
                code,packet,index = struct.unpack_from('<III',data,12)
                field = packets.get(packet,f"paquet {packet}")
                if packet in optional:
                    print("Instrument indisponible",field,code)
                    continue
                raise RuntimeError(f"Erreur SimConnect {code} — {field} (index {index})")
            if kind==8:
                key = struct.unpack_from('<I',data,12)[0]
                if 2 <= key < len(extras)+2:
                    if extras[key-2][1] is None:
                        readings[key-2] = data[40:168].split(b'\0')[0].decode('utf8','replace')
                    elif len(data)>=48:
                        value = struct.unpack_from('<d',data,40)[0]
                        if key == 2: value *= 100
                        if key == 3: value *= 180 / 3.141592653589793
                        readings[key-2] = value if abs(value)<1e9 else None
                    continue
                values = decode(data) + readings
                dispatch(values,call,remember,mapped)
                state=json.dumps(values,allow_nan=False).encode()
                report("Données reçues — " + (values[0] or "titre vide"))
                last=time.monotonic()
        raise RuntimeError("Aucune donnée depuis 8 s. Vérifie la pause et le chargement du vol. Reconnexion…")
    finally:
        state=None
        dll.SimConnect_Close(h)

def reader(dll):
    while True:
        try: session(dll)
        except Exception as error: report(str(error))
        time.sleep(2)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        origin = f'http://127.0.0.1:{self.server.server_port}'
        if self.path!='/switch' or self.headers.get('Origin')!=origin or self.headers.get('Content-Type')!='application/json':
            return self.send_error(403)
        snapshot = state
        if not snapshot:
            return self.send_error(409)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0<size<=1024:
                raise ValueError
            item = json.loads(self.rfile.read(size))
            key,target = item['key'],item['target']
            values = json.loads(snapshot)
            if type(target)!=bool or item['title']!=values[0] or values[controls[key][0]] is None:
                return self.send_error(409)
            commands.put_nowait((time.monotonic(),values[0],key,target))
        except (ValueError,TypeError,KeyError):
            return self.send_error(400)
        except queue.Full:
            return self.send_error(429)
        self.send_response(202)
        self.end_headers()

    def do_GET(self):
        if self.path=='/data': body,mime=state or b'null','application/json'
        elif self.path=='/status': body,mime=json.dumps(status).encode(),'application/json'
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
    bundled = Path(importlib.util.find_spec('SimConnect').origin).with_name('SimConnect.dll')
    sdk = Path('C:/MSFS 2024 SDK/SimConnect SDK/lib/SimConnect.dll')
    library = sdk if sdk.is_file() else bundled
    print("Bibliothèque SimConnect", library)
    dll = c.WinDLL(str(library))
    dll.SimConnect_Open.argtypes = [c.POINTER(c.c_void_p), c.c_char_p, c.c_void_p,
                                    c.c_uint32, c.c_void_p, c.c_uint32]
    dll.SimConnect_Open.restype = c.c_int32
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=reader,args=(dll,),daemon=True).start()
    url='http://127.0.0.1:'+str(server.server_port)
    print(url,'- Fermez cette fenetre pour quitter.')
    webbrowser.open(url)
    server.serve_forever()
