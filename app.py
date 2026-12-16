import requests, datetime
from flask import Flask, request, jsonify
aplicacion = Flask(__name__)

# PON TU KEY AQUI - no la dejes en la captura
GROQ_KEY = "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"

HTML = """
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIZ</title>
<style>
body{background:#000;color:#00e5ff;font-family:Arial;text-align:center;padding:10px}
h1{color:#00e5ff}
.caja{border:1px solid #00e5ff;border-radius:15px;padding:10px;max-width:500px;margin:auto}
.btn{background:#00e5ff;color:#000;border:none;padding:10px 14px;border-radius:20px;margin:4px;font-weight:bold}
.btn:active{transform:scale(0.95)}
#chat{text-align:left;background:#111;color:#fff;border-radius:15px;padding:12px;height:380px;overflow-y:auto;white-space:pre-wrap;word-wrap:break-word}
input{padding:13px;border-radius:25px;border:none;width:70%}
.mic{font-size:20px}
</style></head>
<body>
<h1>🤖 JARVIZ</h1>
<p id="saludo">Cargando...</p>
<div class="caja">
<div id="chat">Hola, soy JARVIZ. ¿Cómo te llamas? ¿Eres hombre o mujer y cuántos años tienes? Así te atiendo mejor. ¿En qué te ayudo hoy?</div><br>
<input id="txt" placeholder="Escríbele a JARVIZ...">
<button class="btn" onclick="enviar()">Enviar</button>
<button class="btn mic" onclick="escuchar()">🎤</button>
<button class="btn" onclick="toggleVoz()">🔇 Voz: <span id="estadoVoz">OFF</span></button><br><br>
<button class="btn" onclick="abrir('https://www.youtube.com')">▶️ YouTube</button>
<button class="btn" onclick="abrir('https://open.spotify.com')">🎵 Spotify</button>
<button class="btn" onclick="abrir('https://mail.google.com')">📧 Gmail</button>
<button class="btn" onclick="abrir('https://wa.me/')">💬 WhatsApp</button><br>
<button class="btn" onclick="recomendar()">✨ Recomendaciones</button>
<button class="btn" onclick="clima()">🌤️ Clima de mi ubicación</button>
</div>
<script>
let vozActiva = false;
let nombre = localStorage.getItem('jarviz_nombre') || '';
let miUbicacion = null;

function horaSaludo(){
  let h = new Date().getHours();
  if(h>=6 && h<12) return 'Buenos días';
  if(h>=12 && h<19) return 'Buenas tardes';
  return 'Buenas noches';
}
document.getElementById('saludo').innerText = horaSaludo() + (nombre ? ', ' + nombre : '') + '. Soy JARVIZ, a tus órdenes.';
if(navigator.geolocation){
  navigator.geolocation.getCurrentPosition(p=>{ miUbicacion={lat:p.coords.latitude, lon:p.coords.longitude}; });
}
function abrir(url){ window.open(url, '_blank'); }
function toggleVoz(){
  vozActiva = !vozActiva;
  document.getElementById('estadoVoz').innerText = vozActiva ? 'ON' : 'OFF';
  if(!vozActiva) speechSynthesis.cancel();
}
function hablar(texto){
  if(!vozActiva) return;
  speechSynthesis.cancel();
  let u = new SpeechSynthesisUtterance(texto);
  u.lang = 'es-MX'; u.rate = 1;
  speechSynthesis.speak(u);
}
function escuchar(){
  let rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  rec.lang = 'es-MX';
  rec.onresult = e => { document.getElementById('txt').value = e.results[0][0].transcript; enviar(); };
  rec.onerror = () => { alert('No pude escucharte, intenta de nuevo y permite el micrófono'); };
  rec.start();
}
function recomendar(){
  let t = 'Te recomiendo: 1) Pregúntame el clima de tu ubicación 2) Pídeme música en YouTube 3) Pregúntame la hora 4) Dime "háblame" si quieres que te hable';
  document.getElementById('chat').innerText += '\\n\\nJARVIZ: ' + t;
  hablar(t);
}
function clima(){
  if(!miUbicacion){ alert('Permite tu ubicación para darte tu clima exacto'); return; }
  enviarTexto('Dame el clima de mi ubicación, avísame si va a llover o si hay mucho sol y qué debo llevar. Mi lat es '+miUbicacion.lat+' y lon '+miUbicacion.lon);
}
async function enviar(){ let v=document.getElementById('txt').value; if(!v) return; enviarTexto(v); }
async function enviarTexto(v){
  let chat=document.getElementById('chat');
  chat.innerText += '\\n\\nTú: ' + v;
  document.getElementById('txt').value='';
  let r = await fetch('/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({msg:v, nombre:nombre, lat: miUbicacion?miUbicacion.lat:null, lon: miUbicacion?miUbicacion.lon:null})});
  let d = await r.json();
  // TEXTO COMPLETO, sin cortar
  chat.innerText += '\\n\\nJARVIZ: ' + d.resp;
  chat.scrollTop = chat.scrollHeight;
  hablar(d.resp);
  if(d.nombre){ nombre=d.nombre; localStorage.setItem('jarviz_nombre', nombre); }
}
document.getElementById('txt').addEventListener('keydown', e=>{ if(e.key==='Enter') enviar(); });
</script></body></html>
"""

@aplicacion.route('/')
def inicio(): return HTML

@aplicacion.route('/chat', methods=['POST'])
def chat():
    data = request.json
    msg = data.get('msg','').lower()
    nombre_guardado = data.get('nombre','')
    lat = data.get('lat'); lon = data.get('lon')

    # Bloquear spam / groserías
    malas = ['http://','https://','www.','xxx','porno']
    if any(x in msg for x in malas):
        return jsonify({'resp':'Lo siento, no puedo abrir ese tipo de enlaces por seguridad. ¿Te ayudo con algo más?','nombre':nombre_guardado})

    # Hora según ubicación del usuario
    if 'hora' in msg:
        # Se usa hora del navegador, no del servidor
        return jsonify({'resp':'Tu hora local es la que ves en tu celular, JARVIZ siempre usa la hora de tu ubicación. Si me dices tu ciudad te la confirmo exacta.','nombre':nombre_guardado})

    # Si pregunta algo que no sabe
    no_se = ['hackear','espiar','contraseña de','ubicación de otra persona']
    if any(x in msg for x in no_se):
        return jsonify({'resp':'Lo siento, no he llegado a esa actualización. Pero sí te puedo ayudar con clima, hora, YouTube, Gmail y recomendaciones.','nombre':nombre_guardado})

    # Guardar nombre
    nuevo_nombre = nombre_guardado
    if 'me llamo' in msg:
        try: nuevo_nombre = msg.split('me llamo')[1].strip().split()[0].capitalize()
        except: pass

    # Clima con ubicación
    if 'clima' in msg and lat and lon:
        try:
            c = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,weather_code&timezone=auto", timeout=5).json()
            temp = c['current']['temperature_2m']
            lluvia = c['current']['precipitation']
            aviso = "Va a llover, lleva paraguas." if lluvia>0 else "No va a llover. Si hay mucho sol, usa bloqueador y gorra."
            return jsonify({'resp':f"En tu ubicación ahorita hay {temp}°C. {aviso} ¿Quieres que te avise mañana temprano? ",'nombre':nuevo_nombre})
        except: pass

    # Prompt formal estilo Alexa, con nombre y trato
    sistema = f"Eres JARVIZ, asistente formal y amable estilo Alexa. Habla de usted. Usuario se llama {nuevo_nombre or 'usuario'}. Si no sabes algo di: 'Lo siento, no he llegado a esa actualización'. Siempre responde texto completo. Si pregunta por Gmail, YouTube, Spotify dile que use los botones que abren en otra pestaña sin cerrar JARVIZ."
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization":f"Bearer {GROQ_KEY}","Content-Type":"application/json"},
            json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":sistema},{"role":"user","content":msg}]}, timeout=15)
        resp = r.json()['choices'][0]['message']['content']
    except:
        resp = "Lo siento, no he llegado a esa actualización en este momento. Intente de nuevo."
    return jsonify({'resp':resp,'nombre':nuevo_nombre})

if __name__ == '__main__':
    aplicacion.run(host='0.0.0.0', port=10000)
