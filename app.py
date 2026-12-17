from flask import Flask, request, jsonify
import requests, os, re, datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get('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','')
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
#contextoBar{background:#eef4ff;padding:8px;border-radius:12px;font-size:12px;color:#333;margin-top:8px}
.bar{display:flex;align-items:center;background:#f1f1f1;border-radius:25px;padding:6px 6px 6px 12px;gap:6px}
.bar input{flex:1;border:none;background:transparent;outline:none;font-size:14px;padding:10px 0}
.bar button{border:none;background:#fff;width:38px;height:38px;border-radius:50%;font-size:18px;cursor:pointer}
.btnVoz{background:#111!important;color:#fff}
#estado{font-size:12px;color:#00aa55;text-align:center}
</style></head>
<body>
<div class="phone">
<div class="top"><span id="horaTop"></span><span><span id="estadoVoz">Voz OFF</span> <button onclick="toggleVoz()" style="border:1px solid #ddd;border-radius:15px;padding:4px 8px">Hablar</button></span></div>
<img class="avatar" src="https://i.imgur.com/8Qm8X7a.png" alt="JARVIZ">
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
<button class="pill" onclick="activarUrgente()" style="background:#ff2222;color:#fff;border-color:#ff2222">🚨 URGENTE ></button>
</div>
<div id="contextoBar">🧠 Contexto: <span id="ctxText">Sin contexto</span> <button onclick="editarContexto()">✏️</button></div>
<div id="chat">Hola, soy JARVIZ. Bienvenido. Como te llamas? Dime tu nombre, si eres hombre o mujer y tu edad para atenderte como se debe. En que te ayudo hoy?</div>
<div id="estado">🎤 Mic listo</div>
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
let contexto=localStorage.getItem('jarviz_contexto')||'';
let miUbicacion=null; let modoUrgente=false;
function saludoHora(){ let h=new Date().getHours(); if(h>=6&&h<12) return 'Buenos dias'; if(h>=12&&h<19) return 'Buenas tardes'; return 'Buenas noches'; }
document.getElementById('horaTop').innerText = saludoHora() + ' - ' + new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'});
if(nombre){ document.getElementById('titulo').innerText = saludoHora() + ', ' + nombre + '. Soy JARVIZ, en que te ayudo?'; }
document.getElementById('ctxText').innerText = contexto || 'Sin contexto';
if(navigator.geolocation){ navigator.geolocation.getCurrentPosition(p=>{ miUbicacion={lat:p.coords.latitude, lon:p.coords.longitude}; }, ()=>{}, {enableHighAccuracy:true}); }
function abrir(url){ window.open(url, '_blank'); }
function toggleVoz(){ vozActiva=!vozActiva; document.getElementById('estadoVoz').innerText = vozActiva ? 'Voz ON' : 'Voz OFF'; if(!vozActiva) speechSynthesis.cancel(); }
function hablar(t,forzar=false){ if(!vozActiva && !forzar) return; speechSynthesis.cancel(); let u=new SpeechSynthesisUtterance(t); u.lang='es-MX'; speechSynthesis.speak(u); }
async function escuchar(){
  try{ await navigator.mediaDevices.getUserMedia({audio:true}); }catch(e){ alert('Dale permiso al micro en el candado'); return; }
  try{
    let rec=new (window.SpeechRecognition||window.webkitSpeechRecognition)(); rec.lang='es-MX';
    rec.onresult=e=>{ document.getElementById('txt').value=e.results[0][0].transcript; enviar(); };
    rec.onerror=()=>{ alert('No pude escucharte. Permite el microfono.'); };
    rec.start(); document.getElementById('estado').innerText='🔴 Escuchando...';
  }catch(e){ alert('Tu navegador no soporta microfono, escribe por favor.'); }
}
function editarContexto(){ let n=prompt("Tu contexto:", contexto); if(n!==null){ contexto=n; localStorage.setItem('jarviz_contexto', contexto); document.getElementById('ctxText').innerText=contexto||'Sin contexto'; } }
function activarUrgente(){ modoUrgente=true; enviarTexto('URGENTE'); }
function recomendar(){ let t='Te recomiendo: 1) Preguntame el clima 2) Pideme musica 3) Abre Gmail con el boton 4) Preguntame la hora 5) Si quieres que te hable, activa Hablar'; let c=document.getElementById('chat'); c.innerText+='\\n\\nJARVIZ: '+t; c.scrollTop=c.scrollHeight; hablar(t); }
function clima(){ if(!miUbicacion){ alert('Permite tu ubicacion para darte tu clima exacto'); return; } enviarTexto('Dame el clima de mi ubicacion, avisame si va a llover. Mi lat es '+miUbicacion.lat+' y lon '+miUbicacion.lon); }
function pedirMusica(cancion=""){ if(!confirm("🎵 ¿Le doy permiso a JARVIZ de abrir tu reproductor?")) return; window.open(cancion?`https://open.spotify.com/search/${encodeURIComponent(cancion)}`:"https://open.spotify.com/",'_blank'); }
async function enviar(){ let v=document.getElementById('txt').value; if(!v) return; enviarTexto(v); }
async function enviarTexto(v){
 let chat=document.getElementById('chat'); chat.innerText+='\\n\\nTu: '+v; document.getElementById('txt').value='';
 let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v, message:v, nombre:nombre,genero:genero,edad:edad, contexto:contexto, lat:miUbicacion?miUbicacion.lat:null,lon:miUbicacion?miUbicacion.lon:null, urgente:modoUrgente})});
 let d=await r.json();
 chat.innerText+='\\n\\nJARVIZ: '+d.resp;
 chat.scrollTop=chat.scrollHeight; hablar(d.resp, modoUrgente);
 if(d.accion=='musica') pedirMusica(d.cancion);
 if(d.accion=='llamar') window.location.href='tel:'+d.numero;
 if(d.nombre){ nombre=d.nombre; localStorage.setItem('jarviz_nombre',nombre); }
 if(d.genero){ genero=d.genero; localStorage.setItem('jarviz_genero',genero); }
 if(d.edad){ edad=d.edad; localStorage.setItem('jarviz_edad',edad); }
 if(d.nuevo_contexto){ contexto=d.nuevo_contexto; localStorage.setItem('jarviz_contexto', contexto); document.getElementById('ctxText').innerText=contexto; }
}
document.getElementById('txt').addEventListener('keydown',e=>{ if(e.key==='Enter') enviar(); });
if(!contexto){ setTimeout(()=>{ let c=prompt("👋 Soy JARVIZ, dime tu contexto: ¿Cómo te llamas? ¿Qué estás haciendo?"); if(c){ contexto=c; localStorage.setItem('jarviz_contexto', contexto); document.getElementById('ctxText').innerText=contexto; } },600); }
</script></body></html>
'''

@app.route('/')
def inicio(): return HTML

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json or {}
    msg_original = data.get('msg') or data.get('message','')
    msg = msg_original.lower()
    nombre = data.get('nombre',''); genero=data.get('genero',''); edad=data.get('edad','')
    contexto=data.get('contexto',''); lat=data.get('lat'); lon=data.get('lon'); urgente=data.get('urgente',False)

    malas = ('xxx', 'porno', 'http://', 'https://', 'www.', 'free money', 'ganar dinero facil')
    if any(x in msg for x in malas) and 'youtube' not in msg and 'gmail' not in msg:
        return jsonify({'resp':'Lo siento, por seguridad no puedo abrir ese tipo de enlaces. Te ayudo con clima, YouTube, Gmail o recomendaciones?','nombre':nombre,'genero':genero,'edad':edad})

    if 'me llamo' in msg:
        try: nombre = msg.split('me llamo')[1].strip().split()[0].capitalize()
        except: pass
    if 'soy hombre' in msg: genero='hombre'
    if 'soy mujer' in msg: genero='mujer'
    if 'tengo' in msg and 'anos' in msg:
        try: edad = msg.split('tengo')[1].split('anos')[0].strip()
        except: pass

    # MUSICA con permiso
    if "pon musica" in msg or "pon música" in msg or "reproduce" in msg:
        cancion = msg_original.lower().replace("pon música","").replace("pon musica","").replace("de","").strip()
        return jsonify({'resp':f"Va, te pido permiso para abrir Spotify con {cancion if cancion else 'música'}",'accion':'musica','cancion':cancion,'nombre':nombre,'genero':genero,'edad':edad})
    # LLAMADAS
    if "llam" in msg or "marca" in msg:
        for n,num in CONTACTOS.items():
            if n in msg: return jsonify({'resp':f"Va, le marco a {n}",'accion':'llamar','nombre':nombre,'genero':genero,'edad':edad,'numero':num})
        nums=re.findall(r'\d{7,13}', msg_original)
        if nums: return jsonify({'resp':f"Va, marco al {nums[0]}",'accion':'llamar','nombre':nombre,'genero':genero,'edad':edad,'numero':nums[0]})

    # CLIMA
    if 'clima' in msg:
        if lat and lon:
            try:
                c = requests.get(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,weather_code&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto', timeout=6).json()
                temp=c['current']['temperature_2m']; lluvia=c['daily']['precipitation_probability_max'][0]
                aviso='Va a llover, lleva paraguas.' if lluvia>40 else 'Hay mucho sol, usa bloqueador.' if temp>=28 else 'El clima esta tranquilo.'
                return jsonify({'resp':f'En tu ubicacion ahorita hay {temp} grados. Max {c["daily"]["temperature_2m_max"][0]} Min {c["daily"]["temperature_2m_min"][0]} Lluvia {lluvia}%. {aviso}','nombre':nombre,'genero':genero,'edad':edad})
            except: pass
        else: return jsonify({'resp':'Para darte tu clima exacto, permite tu ubicacion y pica de nuevo Clima.','nombre':nombre,'genero':genero,'edad':edad})

    if 'hora' in msg:
        return jsonify({'resp':'Tu hora es la que ves arriba en JARVIZ, esa es la de tu ubicacion.','nombre':nombre,'genero':genero,'edad':edad})

    # Pide contexto si es vago
    if msg.strip() in ["hazlo","ponla","ponlo","eso","esto","lo mismo","sigue"] and not contexto:
        return jsonify({'resp':'¿De qué bro? No me dijiste el contexto 😅 ¿De qué estábamos hablando? Dime quién eres y qué quieres que haga.','accion':'pedir_contexto','nombre':nombre,'genero':genero,'edad':edad})

    sistema = f'Eres JARVIZ, asistente formal estilo Alexa. Habla de usted, con respeto. Usuario: nombre={nombre or "usuario"}, genero={genero}, edad={edad}, contexto={contexto}. Si es urgente responde SUPER corto, paso a paso y di si debe llamar al 911. Si no sabes algo di: Lo siento, no he llegado a esa actualizacion. Nunca cortes el texto, responde COMPLETO. Si pregunta clima pide ubicacion.'
    try:
        if not GROQ_KEY: raise ValueError('Falta GROQ_KEY')
        r = requests.post('https://api.groq.com/openai/v1/chat/completions',
            headers={'Authorization': 'Bearer ' + GROQ_KEY, 'Content-Type': 'application/json'},
            json={'model': 'llama-3.1-8b-instant' if urgente else 'llama-3.3-70b-versatile', 'messages': [{'role': 'system', 'content': sistema}, {'role': 'user', 'content': msg_original}], 'max_tokens': 2000, 'temperature': 0.2 if urgente else 0.7}, timeout=20)
        r.raise_for_status()
        resp = r.json()['choices'][0]['message']['content']
    except Exception as e:
        print('ERROR JARVIZ:', type(e).__name__, str(e))
        resp = 'Lo siento, tuve un problema de conexion. Intente nuevamente.'
    nuevo_ctx=None
    if "me llamo" in msg or "soy " in msg or "vivo en" in msg:
        nuevo_ctx = (contexto + " | " + msg_original).strip(" |") if contexto else msg_original
    return jsonify({'resp':resp,'nombre':nombre,'genero':genero,'edad':edad,'nuevo_contexto':nuevo_ctx})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
