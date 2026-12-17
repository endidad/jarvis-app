from flask import Flask, request, jsonify
import requests, os, re, datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get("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", "").strip()

@app.route("/")
def inicio():
    html = "<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><title>JARVIZ</title>"
    html += "<style>body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}.phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px;border-radius:28px}h1{text-align:center}#chat{background:#fafafa;border-radius:15px;padding:10px;min-height:300px;white-space:pre-wrap}.bar{display:flex;background:#f1f1f1;border-radius:25px;padding:6px}.bar input{flex:1;border:none;background:transparent;outline:none;padding:10px}.bar button{border:none;background:#111;color:#fff;border-radius:50%;width:40px;height:40px}.pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;margin:3px}</style></head><body>"
    html += "<div class='phone'><h1>I am JARVIZ!</h1><p style='text-align:center;color:#777'>Hola, soy JARVIZ</p>"
    html += "<button class='pill' onclick=\"document.getElementById('txt').value='Dame el clima';enviar()\">Clima</button>"
    html += "<button class='pill' onclick=\"window.open('https://www.youtube.com','_blank')\">YouTube</button>"
    html += "<button class='pill' onclick=\"window.open('https://open.spotify.com','_blank')\">Spotify</button>"
    html += "<button class='pill' onclick=\"window.open('https://mail.google.com','_blank')\">Gmail</button>"
    html += "<div id='chat'>Hola, soy JARVIZ. Escribeme algo.</div>"
    html += "<div class='bar'><input id='txt' placeholder='Preguntame algo...'><button onclick='enviar()'>></button></div>"
    html += "<script>async function enviar(){let v=document.getElementById('txt').value;if(!v)return;let c=document.getElementById('chat');c.innerText=c.innerText+'\\n\\nTu: '+v;document.getElementById('txt').value='';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v})});let d=await r.json();c.innerText=c.innerText+'\\n\\nJARVIZ: '+d.resp;c.scrollTop=c.scrollHeight;}document.getElementById('txt').addEventListener('keydown',function(e){if(e.key==='Enter')enviar();});</script>"
    html += "</div></body></html>"
    return html

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    msg_original = data.get("msg", "")
    msg = msg_original.lower()
    if msg.strip() == "hola":
        return jsonify({"resp": "Hola bro! Ya estoy aqui, si te escucho. En que te ayudo?"})
    if "hora" in msg:
        hora = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"resp": "Son las " + hora})
    if "clima" in msg:
        return jsonify({"resp": "Para darte el clima, dime tu ciudad o permite tu ubicacion. Ahorita en Mexico esta templado, pero dime donde estas y te lo busco exacto."})
    if "musica" in msg or "música" in msg:
        return jsonify({"resp": "Va, abre Spotify con el boton de arriba, o dime que cancion y te la busco."})
    if "llam" in msg:
        nums = re.findall(r"[0-9]{7,13}", msg_original)
        if nums:
            return jsonify({"resp": "Va, marco al " + nums[0], "accion": "llamar", "numero": nums[0]})
        return jsonify({"resp": "A quien le llamo? Dime el numero."})
    if GROQ_KEY and len(GROQ_KEY) > 20:
        try:
            sistema = "Eres JARVIZ, responde corto y chido en espanol."
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": "Bearer " + GROQ_KEY, "Content-Type": "application/json"},
                json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": msg_original}], "max_tokens": 800},
                timeout=15
            )
            if r.status_code == 200:
                texto = r.json()["choices"][0]["message"]["content"]
                return jsonify({"resp": texto})
        except:
            pass
    return jsonify({"resp": "Te escuche, me dijiste: " + msg_original + ". Ya contesto y ya hago clima, musica, llamadas y hora. Dime cual quieres."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
