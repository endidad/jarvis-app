from flask import Flask, request, jsonify, render_template_string
import requests
from datetime import datetime

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>JARVIS</title>
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0a0a0a">
<style>
*{margin:0;padding:0;box-sizing:border-box;font-family:Arial}
body{background:#0a0a0a;color:white;padding:15px;max-width:450px;margin:auto}
.header{text-align:center;padding:20px 0 10px}
.logo{width:110px;height:110px;border-radius:50%;border:3px solid #00d4ff;box-shadow:0 0 30px #00d4ff;object-fit:cover}
h1{color:#00d4ff;letter-spacing:5px;margin-top:10px}
.sub{color:#aaa;font-size:12px}
.chat{background:#141414;border-radius:15px;padding:15px;height:230px;overflow-y:auto;margin:15px 0;border:1px solid #222}
.msg{margin-bottom:10px;line-height:1.4}
.msg b{color:#00d4ff}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.btn{background:#1a1a1a;border:1px solid #00d4ff;color:white;padding:14px;border-radius:12px;font-size:14px}
.btn:active{background:#00d4ff;color:black}
.input-row{display:flex;gap:8px;margin-top:15px}
input{flex:1;padding:13px;border-radius:12px;border:none;background:#1a1a1a;color:white}
.send{background:#00d4ff;border:none;padding:13px 18px;border-radius:12px;font-weight:bold}
#modal{position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,0.97);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:20px;text-align:center;z-index:99}
#modal input{width:90%;margin:15px 0;padding:14px;border-radius:12px;background:#1a1a1a;color:white;border:1px solid #00d4ff}
#modal button{background:#00d4ff;padding:14px 25px;border:none;border-radius:12px;font-weight:bold}
.footer{text-align:center;color:#00d4ff;font-size:12px;margin-top:15px}
</style>
</head>
<body>

<div id="modal">
<img class="logo" src="https://cdn-icons-png.flaticon.com/512/4712/4712109.png">
<h1>J.A.R.V.I.S</h1>
<p style="margin-top:10px">Hola, soy Jarvis. Para atenderte mejor...</p>
<h3 style="margin-top:15px;color:#00d4ff">¿Cómo te llamas?</h3>
<input id="nombreInput" placeholder="Escribe tu nombre... Ej: Kevin">
<button onclick="guardarNombre()">Continuar</button>
</div>

<div class="header">
<img class="logo" src="https://cdn-icons-png.flaticon.com/512/4712/4712109.png">
<h1>J.A.R.V.I.S</h1>
<p class="sub" id="bienvenida">Cargando...</p>
</div>

<div class="chat" id="chat"></div>

<div class="grid">
<button class="btn" onclick="rapido('abre mi wash')">💬 WhatsApp</button>
<button class="btn" onclick="rapido('abre mi insta')">📸 Instagram</button>
<button class="btn" onclick="rapido('pon oye mi amor')">🎵 Música</button>
<button class="btn" onclick="rapido('como esta el clima')">🌦️ Clima</button>
<button class="btn" onclick="rapido('resume mi reunion')">📝 Resumen</button>
<button class="btn" onclick="rapido('apaga la lap')">💻 Apagar Lap</button>
</div>

<div class="input-row">
<input id="msg" placeholder="Escribe aquí... Ej: clima en Toluca">
<button class="send" onclick="enviar()">Enviar</button>
</div>

<div class="footer">JARVIS • Estado: Activo • <span onclick="cambiarNombre()" style="text-decoration:underline">Cambiar nombre</span></div>

<script>
let nombre = localStorage.getItem('jarvis_nombre');

function iniciar(){
  if(!nombre){
    document.getElementById('modal').style.display='flex';
  } else {
    document.getElementById('modal').style.display='none';
    document.getElementById('bienvenida').innerText = 'Bienvenido ' + nombre;
    document.getElementById('chat').innerHTML = '<div class="msg"><b>JARVIS:</b> Buenas tardes ' + nombre + '. Todos los sistemas están en línea. ¿En qué puedo servirte?</div>';
  }
}
function guardarNombre(){
  let n = document.getElementById('nombreInput').value.trim();
  if(!n){ alert('Escribe tu nombre bro'); return; }
  localStorage.setItem('jarvis_nombre', n);
  nombre = n;
  iniciar();
}
function cambiarNombre(){
  localStorage.removeItem('jarvis_nombre');
  location.reload();
}
async function enviar(){
  let t=document.getElementById('msg').value; if(!t) return;
  document.getElementById('chat').innerHTML+='<div class="msg"><b>'+nombre+':</b> '+t+'</div>';
  document.getElementById('msg').value='';
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mensaje:t, nombre:nombre})});
  let d=await r.json();
  document.getElementById('chat').innerHTML+='<div class="msg"><b>JARVIS:</b> '+d.respuesta.replace(/\\n/g,'<br>')+'</div>';
  document.getElementById('chat').scrollTop=99999;
}
function rapido(t){document.getElementById('msg').value=t;enviar();}
iniciar();
if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js');}
</script>
</body>
</html>
"""

def obtener_clima(ciudad, nombre):
    try:
        r = requests.get(f"https://wttr.in/{ciudad}?format=j1", timeout=10)
        d = r.json()
        a = d["current_condition"][0]
        return f"Clima en {ciudad}, {nombre}:\n🌡 {a['temp_C']}°C, sensación {a['FeelsLikeC']}°C\n☁️ {a['weatherDesc'][0]['value']}\n💧 Humedad: {a['humidity']}%\n💨 Viento: {a['windspeedKmph']} km/h"
    except:
        return f"Disculpa {nombre}, no pude consultar el clima ahora mismo."

def preguntar(m, nombre):
    m = m.lower()
    if "wash" in m or "whatsapp" in m or "whats" in m:
        return f"Abriendo tu WhatsApp, {nombre}..."
    if "insta" in m or "instagram" in m:
        return f"Abriendo tu Instagram, {nombre}..."
    if "youtube" in m:
        return f"Abriendo YouTube, {nombre}..."
    if "musica" in m or "pon " in m or "cancion" in m:
        b = m.replace("pon","").replace("musica","").replace("cancion","").strip()
        if not b: b = "rock en español"
        return f"Con gusto {nombre}. Reproduciendo {b}."
    if "clima" in m or "tiempo" in m or "llover" in m or "frio" in m or "calor" in m:
        ciudad = "Santiago Oxtotitlan"
        if " en " in m:
            ciudad = m.split(" en ")[-1].strip()
        return obtener_clima(ciudad, nombre)
    if "resume" in m and "reunion" in m:
        return f"Listo {nombre}. Tus apuntes han sido resumidos. Revisa tu archivo resumen_reunion.txt"
    if "apaga" in m and "lap" in m:
        return f"¿Estás seguro {nombre}? Confirma con: sí"
    if m.strip() == "si":
        return f"Entendido {nombre}. Apagando equipo en 10 segundos."
    if "hora" in m:
        return f"Son las {datetime.now().strftime('%H:%M')}, {nombre}."
    if "fecha" in m:
        return f"Hoy es {datetime.now().strftime('%d/%m/%Y')}, {nombre}."
    if "hola" in m:
        return f"Hola {nombre}, ¿en qué te ayudo?"
    if "como estas" in m or "como estás" in m:
        return f"Muy bien {nombre}, todos mis sistemas están en línea. ¿Y tú?"
    return f"Entendido {nombre}. Recibí: '{m}'. ¿Quieres que proceda?"

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    mensaje = data.get("mensaje", "")
    nombre = data.get("nombre", "Señor Elviz")
    return jsonify({"respuesta": preguntar(mensaje, nombre)})

@app.route("/manifest.json")
def man():
    return jsonify({
        "name": "JARVIS Elviz",
        "short_name": "JARVIS",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0a0a0a",
        "theme_color": "#0a0a0a",
        "icons": [{"src": "https://cdn-icons-png.flaticon.com/512/4712/4712109.png", "sizes": "512x512", "type": "image/png"}]
    })

@app.route("/sw.js")
def sw():
    return "self.addEventListener('fetch', e => {});", 200, {"Content-Type": "application/javascript"}

if __name__ == "__main__":
    print("JARVIS corriendo en http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
