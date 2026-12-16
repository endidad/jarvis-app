import os, requests
from flask import Flask, request, jsonify, render_template_string
app = Flask(__name__)
GROQ_KEY = os.environ.get("GROQ_API_KEY")

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>JARVIS</title><style>
body{background:#000;color:#00e5ff;font-family:sans-serif;text-align:center;padding:20px}
button{padding:13px 20px;border-radius:50px;border:none;background:#00e5ff;font-size:16px;font-weight:bold;margin:6px}
#chat{background:#111;padding:15px;border-radius:15px;text-align:left;min-height:200px;margin-top:15px}
input{width:80%;padding:12px;border-radius:10px;border:none}
.seccion{margin-top:15px;border:1px solid #00e5ff;border-radius:15px;padding:10px}
</style></head><body>
<h1>J.A.R.V.I.S</h1><p>Elviz, ¿en qué te ayudo?</p>
<p style="font-size:13px;color:#aaa;">Cada usuario abre SU propia cuenta. No se guardan contraseñas.</p>

<button onclick="hablar()">🎤 HABLAR - UN TOQUE</button>

<div class="seccion">
<p>🎵 MÚSICA</p>
<button onclick="abrirSpotify()">🎵 SPOTIFY</button>
<button onclick="abrirYoutube()">▶️ YOUTUBE</button>
<button onclick="abrirMusicaLocal()">🎶 MI MÚSICA</button>
</div>

<div class="seccion">
<p>📱 MIS APPS - Abre TU cuenta personal</p>
<button onclick="abrirWhatsApp()">💬 WHATSAPP</button>
<button onclick="abrirGmail()">📧 GMAIL</button>
<button onclick="abrirSpotify()">🎵 SPOTIFY</button>
</div>

<div class="seccion">
<p>🖥️ MI COMPUTADORA</p>
<button onclick="controlarLap()">🖥️ CONTROLAR MI LAP</button>
</div>

<div id="chat"></div>
<input id="txt" placeholder="Escribe o habla..."><button onclick="enviar()">Enviar</button>

<script>
function hablar(){
  var rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  rec.lang='es-MX'; rec.start();
  rec.onresult=function(e){document.getElementById('txt').value=e.results[0][0].transcript; enviar();}
}

// --- PERMISOS: Cada usuario da su propio permiso, abre SU cuenta ---
function pedirPermiso(app){
  return confirm('¿Me das permiso para abrir TU ' + app + '?\\nSe va a abrir TU cuenta personal, no la de nadie más.\\nNo guardo contraseñas.');
}
function abrirWhatsApp(){ if(pedirPermiso('WhatsApp')) window.open('https://wa.me/', '_blank'); }
function abrirGmail(){ if(pedirPermiso('Gmail')) window.open('https://mail.google.com/', '_blank'); }
function abrirSpotify(){ if(pedirPermiso('Spotify')) window.open('https://open.spotify.com/', '_blank'); }
function abrirYoutube(){ if(pedirPermiso('YouTube')) window.open('https://www.youtube.com/', '_blank'); }
function abrirMusicaLocal(){
  if(!pedirPermiso('Reproductor de Música')) return;
  window.open('intent://#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_MUSIC;end', '_blank');
  setTimeout(()=>{ window.open('https://music.youtube.com/', '_blank'); }, 1000);
}
function controlarLap(){
  if(!pedirPermiso('Control de TU Lap')) return;
  document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> Abriendo control de TU lap... 🖥️ Usa TU ID de RustDesk, es tu cuenta, nadie más entra.</p>';
  var voz=new SpeechSynthesisUtterance('Abriendo control de tu computadora'); voz.lang='es-MX'; speechSynthesis.speak(voz);
  window.open('https://rustdesk.com/download', '_blank');
}

function musica(texto){
  texto = texto.toLowerCase();
  if(texto.includes('pausa') || texto.includes('pausar') || texto.includes('deten') || texto.includes('para la música')){
    document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> Pausando... ⏸️</p>';
    return true;
  }
  if(texto.includes('whatsapp') || texto.includes('whats')){
    abrirWhatsApp(); return true;
  }
  if(texto.includes('gmail') || texto.includes('correo') || texto.includes('mi correo')){
    abrirGmail(); return true;
  }
  if(texto.includes('spotify')){
    if(!pedirPermiso('Spotify')) return true;
    var busqueda = texto.replace('quiero escuchar','').replace('quiero música de','').replace('quiero musica de','').replace('música de','').replace('musica de','').replace('spotify','').replace('con un mix de','').replace('con un mix','').replace('con','').trim();
    if(!busqueda) busqueda = 'mix';
    window.open('https://open.spotify.com/search/' + encodeURIComponent(busqueda), '_blank');
    document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> Abriendo TU Spotify con '+busqueda+' 🎵</p>';
    return true;
  }
  if(texto.includes('quiero escuchar a') || texto.includes('escuchar a') || texto.includes('pon en youtube')){
    if(!texto.includes('spotify')){
      if(!pedirPermiso('YouTube')) return true;
      var artista = texto.replace('quiero escuchar a','').replace('quiero escuchar','').replace('escuchar a','').replace('pon en youtube','').replace('en youtube','').trim();
      if(artista){
        window.open('https://www.youtube.com/results?search_query=' + encodeURIComponent(artista), '_blank');
        document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> Abriendo YouTube con '+artista+' ▶️</p>';
        return true;
      }
    }
  }
  if(texto.includes('quiero música') || texto.includes('quiero musica') || texto.trim() === 'música' || texto.trim() === 'musica'){
    abrirMusicaLocal();
    document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> Abriendo TU reproductor, dale play a la que tenías en pausa 🎶</p>';
    return true;
  }
  if(texto.includes('controlar mi lap') || texto.includes('mi computadora') || texto.includes('mi lap')){
    controlarLap(); return true;
  }
  return false;
}

async function enviar(){
  var t=document.getElementById('txt').value; if(!t) return;
  document.getElementById('chat').innerHTML+='<p><b>Tú:</b> '+t+'</p>';
  document.getElementById('txt').value='';
  if(musica(t)){
    var voz2=new SpeechSynthesisUtterance('Listo, abriendo tu aplicación'); voz2.lang='es-MX'; speechSynthesis.speak(voz2);
    return;
  }
  var r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:t})});
  var d=await r.json();
  document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> '+d.respuesta+'</p>';
  var voz=new SpeechSynthesisUtterance(d.respuesta); voz.lang='es-MX'; speechSynthesis.speak(voz);
}
</script></body></html>
"""

@app.route("/")
def home(): return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    msg = request.json.get("msg","")
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type":"application/json"},
            json={"model":"llama-3.3-70b-versatile","messages":[{"role":"system","content":"Eres JARVIS, asistente de Elviz, hablas español, eres divertido y ayudas con todo. Si piden traducción, tradúcelo y dilo claro. Nunca pidas contraseñas."},{"role":"user","content":msg}]}, timeout=20)
        return jsonify({"respuesta": r.json()["choices"][0]["message"]["content"]})
    except Exception as e:
        return jsonify({"respuesta": "Bro, hubo un error, revisa tu llave en Render. Error: "+str(e)})

if __name__=="__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
