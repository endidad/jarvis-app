import os, requests, datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)
GROQ_KEY = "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"

HTML = """
<!DOCTYPE html>
<html>
<head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIS</title>
<style>
body{background:#000;color:#00ffcc;font-family:Arial;text-align:center;padding:15px}
#circulo{width:90px;height:90px;border-radius:50%;background:#00ffcc;margin:auto;box-shadow:0 0 30px #00ffcc;animation:pulso 2s infinite}
@keyframes pulso{0%{transform:scale(1)}50%{transform:scale(1.1)}100%{transform:scale(1)}}
input,button{padding:12px;border-radius:10px;border:none;margin:5px;width:90%;max-width:420px}
button{background:#00ffcc;font-weight:bold}
.mic{background:#ff0055;color:white;font-size:18px}
.borrar{background:#333;color:white}
#chat{text-align:left;max-width:500px;margin:auto;background:#111;padding:15px;border-radius:15px;min-height:220px;max-height:400px;overflow-y:auto}
</style>
</head>
<body>
<div id="circulo"></div>
<h1>🤖 JARVIS</h1>
<p id="saludo">Cargando...</p>
<input id="email" placeholder="Tu correo">
<br>
<div id="chat">Hola, soy JARVIS. ¿En qué te ayudo?</div>
<br>
<input id="msg" placeholder="Pregúntale algo...">
<br>
<button onclick="send()">Enviar</button>
<br>
<button class="mic" onclick="mic()">🎤 Hablar</button>
<button class="borrar" onclick="borrar()">🗑️ Borrar chat</button>
<p id="estado"></p>
<script>
let nombre = localStorage.getItem('jarvis_email') || '';
if(nombre){ document.getElementById('email').value = nombre; }
function saludo(){
  let h = new Date().getHours();
  let s = h < 12 ? 'Buenos días' : h < 19 ? 'Buenas tardes' : 'Buenas noches';
  document.getElementById('saludo').innerText = s + ' 👋 Son las ' + new Date().toLocaleTimeString('es-MX',{hour:'2-digit',minute:'2-digit'});
}
saludo();
setInterval(saludo, 30000);
function guardarEmail(){
  let e = document.getElementById('email').value;
  if(e) localStorage.setItem('jarvis_email', e);
}
function borrar(){
  document.getElementById('chat').innerHTML = 'Hola, soy JARVIS. ¿En qué te ayudo?';
}
function mic(){
  let SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR){ alert('Usa Chrome para el micrófono'); return; }
  let rec = new SR();
  rec.lang = 'es-MX';
  document.getElementById('estado').innerText = '🎤 Escuchando... habla';
  rec.start();
  rec.onresult = function(e){
    let texto = e.results[0][0].transcript;
    document.getElementById('msg').value = texto;
    document.getElementById('estado').innerText = 'Escuché: ' + texto;
    send();
  };
  rec.onerror = function(){ document.getElementById('estado').innerText = 'No te escuché, intenta de nuevo'; };
}
async function send(){
  let m=document.getElementById('msg').value;
  let e=document.getElementById('email').value;
  if(!m) return;
  guardarEmail();
  document.getElementById('chat').innerHTML += '<p><b>Tú:</b> '+m+'</p>';
  document.getElementById('msg').value='';
  document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m,email:e})});
  let d=await r.json();
  document.getElementById('chat').innerHTML += '<p><b>JARVIS:</b> '+d.reply+'</p>';
  document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
  let voz = new SpeechSynthesisUtterance(d.reply);
  voz.lang = 'es-MX';
  speechSynthesis.speak(voz);
}
document.getElementById('msg').addEventListener('keydown', function(e){ if(e.key==='Enter') send(); });
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    msg = data.get('message','')
    email = data.get('email','')
    # Comandos rápidos sin gastar IA
    low = msg.lower()
    if 'hora' in low:
        return jsonify({"reply": f"Son las {datetime.datetime.now().strftime('%H:%M')}"})
    if 'fecha' in low:
        return jsonify({"reply": f"Hoy es {datetime.datetime.now().strftime('%d/%m/%Y')}"})
    if 'quien eres' in low or 'quién eres' in low:
        return jsonify({"reply": "Soy JARVIS, tu asistente personal creado para ti."})
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {"role":"system","content":f"Eres JARVIS, asistente de {email}. Responde en español, corto, divertido, como amigo mexicano."},
                    {"role":"user","content":msg}
                ]
            },
            timeout=30
        )
        j = r.json()
        if "choices" in j:
            return jsonify({"reply": j["choices"][0]["message"]["content"]})
        else:
            return jsonify({"reply": f"Error de Groq: {j}"})
    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
