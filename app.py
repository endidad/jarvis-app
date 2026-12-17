from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

GROQ_KEY = os.environ.get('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', '')

HTML = '''
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIZ</title>
<style>
*{box-sizing:border-box}
body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}
.phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px 16px 10px;display:flex;flex-direction:column;border-radius:28px}
.top{display:flex;justify-content:space-between;font-size:12px;color:#888}
.avatar{width:80px;height:80px;border-radius:50%;object-fit:cover;margin:30px auto 12px;display:block;border:2px solid #000}
h1{text-align:center;font-size:28px;margin:0;color:#111}
p.sub{text-align:center;color:#777;font-size:14px;line-height:1.5;padding:0 18px}
.pills{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:16px}
.pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;font-size:12px;cursor:pointer}
#chat{flex:1;overflow-y:auto;margin:14px 0;text-align:left;font-size:14px;line-height:1.6;white-space:pre-wrap;word-wrap:break-word;color:#222;max-height:340px;padding:10px;background:#fafafa;border-radius:15px}
.bar{display:flex;align-items:center;background:#f1f1f1;border-radius:25px;padding:6px 6px 6px 12px;gap:6px}
.bar input{flex:1;border:none;background:transparent;outline:none;font-size:14px;padding:10px 0}
.bar button{border:none;background:#fff;width:38px;height:38px;border-radius:50%;font-size:18px;cursor:pointer}
.btnVoz{background:#111!important;color:#fff}
</style></head>
<body>
<div class="phone">
<div class="top"><span id="horaTop"></span><span><span id="estadoVoz">Voz OFF</span> <button onclick="toggleVoz()" style="border:1px solid #ddd;border-radius:15px;padding:4px 8px">Hablar</button></span></div>
<img class="avatar" src="jarviz.png" alt="JARVIZ">
<h1 id="titulo">I am JARVIZ! How can I help you?</h1>
<p class="sub">Hola, soy JARVIZ. Como te llamas? Eres hombre o mujer y cuantos anos tienes? Asi te atiendo mejor y te hablo con respeto.</p>
<div class="pills">
<button class="pill" onclick="clima()">Clima de mi ubicacion ></button>
<button class="pill" onclick="abrir('https://www.youtube.com')">YouTube ></button>
<button class="pill" onclick="abrir('https://mail.google.com')">Gmail ></button>
<button class="pill" onclick="abrir('https://open.spotify.com')">Spotify ></button>
<button class="pill" onclick="abrir('https://wa.me/')">WhatsApp ></button>
<button class="pill" onclick="recomendar()">Recomendaciones ></button>
<button class="pill" onclick="enviarTexto('Que hora es en mi ubicacion?')">Mi hora ></button>
</div>
<div id="chat">Hola, soy JARVIZ. Bienvenido. Como te llamas? Dime tu nombre, si eres hombre o mujer y tu edad para atenderte como se debe. En que te ayudo hoy?</div>
<div class="bar">
<span style="font-size:20px">+</span>
<input id="txt" placeholder="Ask me something... Preguntame algo...">
<button onclick="escuchar()">Micro</button>
<button class="btnVoz" onclick="enviar()">Enviar</button>
</div>
</div>
<script>
let vozActiva=false;
let nombre=localStorage.getItem('jarviz_nombre')||'';
let genero=localStorage.getItem('jarviz_genero')||'';
let edad=localStorage.getItem('jarviz_edad')||'';
let miUbicacion=null;
function saludoHora(){ let h=new Date().getHours(); if(h>=6&&h<12) return 'Buenos dias'; if(h>=12&&h<19) return 'Buenas tardes'; return 'Buenas noches'; }
document.getElementById('horaTop').innerText = saludoHora() + ' - ' + new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'});
if(nombre){ document.getElementById('titulo').innerText = saludoHora() + ', ' + nombre + '. Soy JARVIZ, en que te ayudo?'; }
if(navigator.geolocation){ navigator.geolocation.getCurrentPosition(p=>{ miUbicacion={lat:p.coords.latitude, lon:p.coords.longitude}; }, ()=>{}, {enableHighAccuracy:true}); }
function abrir(url){ window.open(url, '_blank'); }
function toggleVoz(){ vozActiva=!vozActiva; document.getElementById('estadoVoz').innerText = vozActiva ? 'Voz ON' : 'Voz OFF'; if(!vozActiva) speechSynthesis.cancel(); }
function hablar(t){ if(!vozActiva) return; speechSynthesis.cancel(); let u=new SpeechSynthesisUtterance(t); u.lang='es-MX'; u.rate=1; speechSynthesis.speak(u); }
function escuchar(){
  try{
    let rec=new (window.SpeechRecognition||window.webkitSpeechRecognition)(); rec.lang='es-MX';
    rec.onresult=e=>{ document.getElementById('txt').value=e.results[0][0].transcript; enviar(); };
    rec.onerror=()=>{ alert('No pude escucharte. Permite el microfono y vuelve a intentar.'); };
    rec.start();
  }catch(e){ alert('Tu navegador no soporta microfono, escribe por favor.'); }
}
function recomendar(){ let t='Te recomiendo: 1) Preguntame el clima de tu ubicacion 2) Pideme musica en YouTube 3) Abre tu Gmail con el boton 4) Preguntame la hora de tu ciudad 5) Si quieres que te hable, activa el boton Hablar'; let c=document.getElementById('chat'); c.innerText+='\\n\\nJARVIZ: '+t; c.scrollTop=c.scrollHeight; hablar(t); }
function clima(){ if(!miUbicacion){ alert('Permite tu ubicacion para darte tu clima exacto'); return; } enviarTexto('Dame el clima de mi ubicacion, avisame si va a llover o si hay mucho sol. Mi lat es '+miUbicacion.lat+' y lon '+miUbicacion.lon); }
async function enviar(){ let v=document.getElementById('txt').value; if(!v) return; enviarTexto(v); }
async function enviarTexto(v){
 let chat=document.getElementById('chat'); chat.innerText+='\\n\\nTu: '+v; document.getElementById('txt').value='';
 let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v,nombre:nombre,genero:genero,edad:edad,lat:miUbicacion?miUbicacion.lat:null,lon:miUbicacion?miUbicacion.lon:null})});
 let d=await r.json();
 chat.innerText+='\\n\\nJARVIZ: '+d.resp;
 chat.scrollTop=chat.scrollHeight; hablar(d.resp);
 if(d.nombre){ nombre=d.nombre; localStorage.setItem('jarviz_nombre',nombre); }
 if(d.genero){ genero=d.genero; localStorage.setItem('jarviz_genero',genero); }
 if(d.edad){ edad=d.edad; localStorage.setItem('jarviz_edad',edad); }
}
document.getElementById('txt').addEventListener('keydown',e=>{ if(e.key==='Enter') enviar(); });
</script></body></html>
'''

@app.route('/')
def inicio():
    return HTML

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json or {}
    msg_original = data.get('msg','')
    msg = msg_original.lower()
    nombre = data.get('nombre','')
    genero = data.get('genero','')
    edad = data.get('edad','')
    lat = data.get('lat')
    lon = data.get('lon')

    # CORRECCION COPILOT 1 - malas arreglada
    malas = ('xxx', 'porno', 'http://', 'https://', 'www.', 'free money', 'ganar dinero facil')
    if any(x in msg for x in malas) and 'youtube' not in msg and 'gmail' not in msg:
        return jsonify({'resp':'Lo siento, por seguridad no puedo abrir ese tipo de enlaces. Te ayudo con clima, YouTube, Gmail o recomendaciones?','nombre':nombre,'genero':genero,'edad':edad})

    if 'me llamo' in msg:
        try:
            nombre = msg.split('me llamo')[1].strip().split()[0].capitalize()
        except:
            pass
    if 'soy hombre' in msg or 'soy masculino' in msg:
        genero='hombre'
    if 'soy mujer' in msg or 'soy femenina' in msg:
        genero='mujer'
    if 'tengo' in msg and 'anos' in msg:
        try:
            edad = msg.split('tengo')[1].split('anos')[0].strip()
        except:
            pass

    if 'clima' in msg:
        if lat and lon:
            try:
                c = requests.get(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,weather_code&timezone=auto', timeout=6).json()
                temp = c['current']['temperature_2m']
                lluvia = c['current']['precipitation']
                if lluvia>0:
                    aviso='Aviso: Va a llover, lleva paraguas y no salgas sin impermeable.'
                elif temp>=28:
                    aviso='Aviso: Hay mucho sol, usa bloqueador, gorra y toma mucha agua.'
                else:
                    aviso='El clima esta tranquilo. Si sales, lleva algo ligero.'
                trato = 'senor' if genero=='hombre' else 'senora' if genero=='mujer' else ''
                return jsonify({'resp':f'Con mucho gusto {trato} {nombre}. En su ubicacion ahorita hay {temp} grados. {aviso} Quiere que le avise manana temprano?','nombre':nombre,'genero':genero,'edad':edad})
            except:
                pass
        else:
            return jsonify({'resp':'Para darle su clima exacto, permitame usar su ubicacion en su celular. Active la ubicacion y pique de nuevo Clima.','nombre':nombre,'genero':genero,'edad':edad})

    if 'hora' in msg:
        return jsonify({'resp':'Su hora es la que ve en la parte de arriba de JARVIZ, esa es la hora de su ubicacion, no la del servidor. Si me dice su ciudad se la confirmo exacta.','nombre':nombre,'genero':genero,'edad':edad})

    no_se = ['hackear','espiar','contrasena de otra','ubicacion de otra persona','robar']
    if any(x in msg for x in no_se):
        return jsonify({'resp':'Lo siento, no he llegado a esa actualizacion. Pero si le puedo ayudar con clima, hora, YouTube, Gmail, Spotify y recomendaciones.','nombre':nombre,'genero':genero,'edad':edad})

    sistema = f'Eres JARVIZ, asistente formal estilo Alexa. Habla de usted, con respeto. Usuario: nombre={nombre or "usuario"}, genero={genero}, edad={edad}. Si es nino/a habla mas sencillo y amable. Si no sabes algo di exactamente: Lo siento, no he llegado a esa actualizacion. Nunca cortes el texto. Si pregunta por Gmail, YouTube, Spotify dile que use los botones que abren en otra pestana sin cerrar JARVIZ. Si pregunta clima pide ubicacion.'

    # CORRECCION COPILOT 2 - Groq con error real
    try:
        if not GROQ_KEY:
            raise ValueError('Falta configurar GROQ_KEY')
        r = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={'Authorization': 'Bearer ' + GROQ_KEY, 'Content-Type': 'application/json'},
            json={'model': 'llama-3.1-8b-instant', 'messages': [{'role': 'system', 'content': sistema}, {'role': 'user', 'content': msg_original}]},
            timeout=15
        )
        r.raise_for_status()
        resp = r.json()['choices'][0]['message']['content']
    except Exception as e:
        print('ERROR JARVIZ:', type(e).__name__, str(e))
        resp = 'Lo siento, tuve un problema de conexion. Intente nuevamente.'
    return jsonify({'resp':resp,'nombre':nombre,'genero':genero,'edad':edad})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
