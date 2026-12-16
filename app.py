import requests, datetime
from flask import Flask, request, jsonify, render_template_string
app = Flask(__name__)
GROQ_KEY = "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"

HTML = """
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIS</title>
<style>
body{background:#000;color:#00e5ff;font-family:Arial;text-align:center;padding:15px;margin:0}
h1{color:#00e5ff}
.caja{border:1px solid #00e5ff;border-radius:20px;padding:15px;margin:12px auto;max-width:500px}
.btn{background:#00e5ff;color:#000;border:none;padding:13px 20px;border-radius:25px;font-weight:bold;font-size:15px;margin:5px;cursor:pointer}
.btn:active{transform:scale(0.95)}
#chat{text-align:left;background:#111;color:#fff;padding:15px;border-radius:15px;max-width:500px;margin:auto;min-height:150px;max-height:300px;overflow-y:auto}
input{padding:13px;border-radius:25px;border:none;width:85%;max-width:420px;margin:5px}
#barra{position:fixed;bottom:0;left:0;right:0;background:#111;padding:10px}
.micbtn{background:#00e5ff;border-radius:50%;width:50px;height:50px;font-size:22px;border:none}
</style></head>
<body>
<h1>🤖 JARVIS</h1>
<p id="saludo"></p>

<div class="caja">
<h3>🎵 MÚSICA</h3>
<button class="btn" onclick="window.open('https://open.spotify.com','_blank')">🎵 SPOTIFY</button>
<button class="btn" onclick="window.open('https://www.youtube.com','_blank')">▶️ YOUTUBE</button><br>
<button class="btn" onclick="window.open('https://music.youtube.com','_blank')">🎶 MI MÚSICA</button>
</div>

<div class="caja">
<h3>📱 MIS APPS - Abre TU cuenta personal</h3>
<button class="btn" onclick="window.open('https://web.whatsapp.com','_blank')">💬 WHATSAPP</button>
<button class="btn" onclick="window.open('https://mail.google.com','_blank')">📧 GMAIL</button><br>
<button class="btn" onclick="window.open('https://open.spotify.com','_blank')">🎵 SPOTIFY</button>
</div>

<div class="caja">
<h3>🖥️ MI COMPUTADORA</h3>
<button class="btn" onclick="alert('Para controlar tu LAP, deja tu LAP prendida y te explico como conectarla')">🖥️ CONTROLAR MI LAP</button>
</div>

<div id="chat">Hola, soy JARVIS. ¿En qué te ayudo?</div>
<br><br><br><br>
<div id="barra">
<input id="msg" placeholder="Escribe o habla...">
<button class="micbtn" onclick="mic()">🎤</button>
<br><button class="btn" onclick="send()">Enviar</button>
</div>

<script>
let h=new Date().getHours();
document.getElementById('saludo').innerText = (h<12?'Buenos días':h<19?'Buenas tardes':'Buenas noches')+' 👋';
function mic(){
  let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){alert('Usa Chrome');return;}
  let r=new SR(); r.lang='es-MX'; r.start();
  r.onresult=function(e){
    document.getElementById('msg').value=e.results[0][0].transcript;
    send();
  };
}
async function send(){
  let m=document.getElementById('msg').value; if(!m) return;
  document.getElementById('chat').innerHTML+='<p><b>Tú:</b> '+m+'</p>';
  document.getElementById('msg').value='';
  let res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})});
  let d=await res.json();
  document.getElementById('chat').innerHTML+='<p><b>JARVIS:</b> '+d.reply+'</p>';
  let v=new SpeechSynthesisUtterance(d.reply); v.lang='es-MX'; speechSynthesis.speak(v);
}
document.getElementById('msg').addEventListener('keydown',e=>{if(e.key==='Enter') send();});
</script></body></html>
"""

@app.route('/')
def home(): return render_template_string(HTML)

@app.route('/chat', methods=['POST'])
def chat():
    msg=request.json.get('message','')
    low=msg.lower()
    if 'hora' in low: return jsonify({"reply":f"Son las {datetime.datetime.now().strftime('%H:%M')}"})
    if 'fecha' in low: return jsonify({"reply":f"Hoy es {datetime.datetime.now().strftime('%d/%m/%Y')}"})
    try:
        r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":f"Bearer {GROQ_KEY}","Content-Type":"application/json"},json={"model":"openai/gpt-oss-20b","messages":[{"role":"system","content":"Eres JARVIS, responde en español, corto y como amigo mexicano."},{"role":"user","content":msg}]},timeout=30)
        j=r.json()
        if "choices" in j: return jsonify({"reply":j["choices"][0]["message"]["content"]})
        return jsonify({"reply":f"Error Groq: {j}"})
    except Exception as e: return jsonify({"reply":f"Error: {e}"})

if __name__=='__main__': app.run(host='0.0.0.0',port=10000)
