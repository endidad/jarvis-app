from flask import Flask, request, jsonify
import requests, os, re, datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get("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", "").strip()

@app.route("/")
def inicio():
    html = "<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><title>JARVIZ</title>"
    html += "<style>body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}.phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px;border-radius:28px}h1{text-align:center}#chat{background:#fafafa;border-radius:15px;padding:10px;min-height:280px;white-space:pre-wrap;overflow-y:auto}.bar{display:flex;background:#f1f1f1;border-radius:25px;padding:6px}.bar input{flex:1;border:none;background:transparent;outline:none;padding:10px}.bar button{border:none;background:#111;color:#fff;border-radius:50%;width:40px;height:40px}.pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;margin:3px}#ctx{font-size:12px;background:#eef4ff;padding:8px;border-radius:12px}</style></head><body>"
    html += "<div class='phone'><h1>I am JARVIZ!</h1><p style='text-align:center;color:#777'>Hola, soy JARVIZ</p>"
    html += "<div id='ctx'>Contexto: <span id='ctxText'>Sin contexto</span> <button onclick='editarCtx()'>Editar</button></div>"
    html += "<button class='pill' onclick=\"document.getElementById('txt').value='Dame el clima';enviar()\">Clima</button>"
    html += "<button class='pill' onclick=\"window.open('https://www.youtube.com','_blank')\">YouTube</button>"
    html += "<button class='pill' onclick=\"window.open('https://open.spotify.com','_blank')\">Spotify</button>"
    html += "<button class='pill' onclick=\"window.open('https://mail.google.com','_blank')\">Gmail</button>"
    html += "<div id='chat'>Hola, soy JARVIZ. Bienvenido.</div>"
    html += "<div class='bar'><input id='txt' placeholder='Preguntame cualquier duda...'><button onclick='enviar()'>></button></div>"
    html += "<script>let contexto=localStorage.getItem('jarviz_ctx')||'';document.getElementById('ctxText').innerText=contexto||'Sin contexto';"
    html += "function editarCtx(){let n=prompt('Tu contexto: Como te llamas? Que estas haciendo? Para que me vas a usar?',contexto);if(n!==null){contexto=n;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto||'Sin contexto';}}"
    html += "if(!contexto){setTimeout(function(){let c=prompt('Hola soy JARVIZ, antes de empezar dime tu contexto: Como te llamas? Eres hombre o mujer? Cuantos anos tienes? Que estas haciendo?');if(c){contexto=c;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto;}},600);}"
    html += "async function enviar(){let v=document.getElementById('txt').value;if(!v)return;let c=document.getElementById('chat');c.innerText=c.innerText+'\\n\\nTu: '+v;document.getElementById('txt').value='';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v,contexto:contexto})});let d=await r.json();c.innerText=c.innerText+'\\n\\nJARVIZ: '+d.resp;c.scrollTop=c.scrollHeight;if(d.nuevo_ctx){contexto=d.nuevo_ctx;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto;}}"
    html += "document.getElementById('txt').addEventListener('keydown',function(e){if(e.key==='Enter')enviar();});</script>"
    html += "</div></body></html>"
    return html

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    msg_original = data.get("msg", "")
    msg = msg_original.lower()
    contexto = data.get("contexto", "")

    if msg.strip() == "hola":
        if contexto:
            return jsonify({"resp": "Hola bro! Ya te conozco, tu contexto es: " + contexto + ". Dime tu duda y te la resuelvo."})
        return jsonify({"resp": "Hola bro! Ya estoy aqui. Antes de seguir, dime tu contexto: como te llamas, cuantos anos tienes y que estas haciendo, asi te ayudo mejor."})
    if "hora" in msg:
        hora = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"resp": "Son las " + hora})
    if "me llamo" in msg:
        try:
            nom = msg.split("me llamo")[1].strip().split()[0].capitalize()
        except:
            nom = ""
        nuevo = contexto + " | Me llamo " + nom if contexto else "Me llamo " + nom
        return jsonify({"resp": "Mucho gusto " + nom + ", ya te guarde en mi contexto. Ahora dime tu duda.", "nuevo_ctx": nuevo})
    if msg.strip() in ["hazlo", "ponla", "ponlo", "eso", "esto"]:
        return jsonify({"resp": "De que bro? No me dijiste contexto. Dime de que estabamos hablando y que quieres que resuelva."})
    if "llam" in msg:
        nums = re.findall(r"[0-9]{7,13}", msg_original)
        if nums:
            return jsonify({"resp": "Va, marco al " + nums[0], "accion": "llamar", "numero": nums[0]})
        return jsonify({"resp": "A quien le llamo? Dime el numero."})

    # Resolver CUALQUIER duda con Groq
    if GROQ_KEY and len(GROQ_KEY) > 20:
        try:
            sistema = "Eres JARVIZ, asistente que resuelve CUALQUIER duda. Explica completo, paso a paso, con ejemplos, en espanol chido y claro. No cortes el mensaje. Contexto del usuario: " + contexto + ". Si el usuario no dio contexto y lo necesitas, pidele su nombre y que esta haciendo. Si es un nino explica mas sencillo."
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": "Bearer " + GROQ_KEY, "Content-Type": "application/json"},
                json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": msg_original}], "max_tokens": 2000, "temperature": 0.7},
                timeout=20
            )
            if r.status_code == 200:
                texto = r.json()["choices"][0]["message"]["content"]
                return jsonify({"resp": texto})
        except:
            pass
    # Si Groq falla, igual contesta y pide contexto
    if not contexto:
        return jsonify({"resp": "Te escuche: " + msg_original + ". Para resolverte bien tu duda necesito tu contexto. Dime como te llamas y que estas haciendo. Ejemplo: Me llamo Elviz, estoy en la escuela y no entiendo matematicas."})
    return jsonify({"resp": "Te escuche: " + msg_original + ". Mi IA de Groq no esta conectada ahorita, pero con tu contexto (" + contexto + ") te ayudo en modo simple. Dime mas detalle de tu duda y te la explico paso a paso."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
