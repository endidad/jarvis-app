import os, requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# PEGA TU LLAVE NUEVA AQUI ABAJO
GROQ_KEY = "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"

HTML = """
<!DOCTYPE html>
<html>
<head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIS</title>
<style>
body{background:#000;color:#00ffcc;font-family:Arial;text-align:center;padding:20px}
input,button{padding:12px;border-radius:10px;border:none;margin:5px;width:90%;max-width:400px}
button{background:#00ffcc;font-weight:bold}
#chat{text-align:left;max-width:500px;margin:auto;background:#111;padding:15px;border-radius:15px;min-height:200px}
</style>
</head>
<body>
<h1>🤖 JARVIS</h1>
<input id="email" placeholder="Tu correo">
<br>
<div id="chat">Hola, soy JARVIS. Pregúntame algo...</div>
<br>
<input id="msg" placeholder="Pregúntale algo...">
<br>
<button onclick="send()">Enviar</button>
<script>
async function send(){
  let m=document.getElementById('msg').value;
  let e=document.getElementById('email').value;
  if(!m) return;
  document.getElementById('chat').innerHTML += '<p><b>Tú:</b> '+m+'</p>';
  document.getElementById('msg').value='';
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m,email:e})});
  let d=await r.json();
  document.getElementById('chat').innerHTML += '<p><b>JARVIS:</b> '+d.reply+'</p>';
}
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
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [{"role":"user","content":msg}]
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
