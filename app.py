from flask import Flask, request, jsonify
import requests, os, re, datetime, urllib.parse
app = Flask(__name__)
GROQ_KEY = os.environ.get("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", "").strip()

@app.route("/")
def inicio():
    html = "<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><title>JARVIZ</title>"
    html += "<style>body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}.phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px;border-radius:28px}h1{text-align:center}#chat{background:#fafafa;border-radius:15px;padding:10px;min-height:280px;white-space:pre-wrap;overflow-y:auto}.bar{display:flex;background:#f1f1f1;border-radius:25px;padding:6px}.bar input{flex:1;border:none;background:transparent;outline:none;padding:10px}.bar button{border:none;background:#111;color:#fff;border-radius:50%;width:40px;height:40px}.pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;margin:3px}#ctx{font-size:12px;background:#eef4ff;padding:8px;border-radius:12px}</style></head><body>"
    html += "<div class='phone'><h1>I am JARVIZ!</h1><p style='text-align:center;color:#777'>Hola, soy JARVIZ - Conectado a Internet</p>"
    html += "<div id='ctx'>Contexto: <span id='ctxText'>Sin contexto</span> <button onclick='editarCtx()'>Editar</button></div>"
    html += "<button class='pill' onclick=\"document.getElementById('txt').value='Dame el clima';enviar()\">Clima</button>"
    html += "<button class='pill' onclick=\"window.open('https://www.youtube.com','_blank')\">YouTube</button>"
    html += "<button class='pill' onclick=\"window.open('https://open.spotify.com','_blank')\">Spotify</button>"
    html += "<button class='pill' onclick=\"window.open('https://mail.google.com','_blank')\">Gmail</button>"
    html += "<div id='chat'>Hola, soy JARVIZ. Bienvenido. Ya estoy conectado a Internet.</div>"
    html += "<div class='bar'><input id='txt' placeholder='Preguntame cualquier duda...'><button onclick='enviar()'>></button></div>"
    html += "<script>let contexto=localStorage.getItem('jarviz_ctx')||'';document.getElementById('ctxText').innerText=contexto||'Sin contexto';"
    html += "function editarCtx(){let n=prompt('Tu contexto:',contexto);if(n!==null){contexto=n;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto||'Sin contexto';}}"
    html += "async function enviar(){let v=document.getElementById('txt').value;if(!v)return;let c=document.getElementById('chat');c.innerText=c.innerText+'\\n\\nTu: '+v;document.getElementById('txt').value='';c.innerText=c.innerText+'\\n\\nJARVIZ: Buscando en Internet...';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v,contexto:contexto})});let d=await r.json();c.innerText=c.innerText.replace('Buscando en Internet...',d.resp);c.scrollTop=c.scrollHeight;if(d.nuevo_ctx){contexto=d.nuevo_ctx;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto;}}"
    html += "document.getElementById('txt').addEventListener('keydown',function(e){if(e.key==='Enter')enviar();});</script>"
    html += "</div></body></html>"
    return html

def buscar_internet(pregunta):
    # Limpia la pregunta para buscar en Wikipedia
    q = pregunta.lower()
    q = q.replace("quien", "").replace("quién", "").replace("que es", "").replace("qué es", "").replace("dime", "").replace("me puedes decir", "").replace("explicame", "").replace("?", "").strip()
    if len(q) < 2:
        q = pregunta
    try:
        # 1. Busca en Wikipedia en español
        url_buscar = "https://es.wikipedia.org/w/api.php?action=query&list=search&srsearch=" + urllib.parse.quote(q) + "&format=json&utf8=1"
        r = requests.get(url_buscar, headers={"User-Agent": "JARVIZ/1.0"}, timeout=8)
        datos = r.json()
        if datos.get("query", {}).get("search"):
            titulo = datos["query"]["search"][0]["title"]
            # 2. Saca el resumen del articulo
            url_resumen = "https://es.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(titulo)
            r2 = requests.get(url_resumen, headers={"User-Agent": "JARVIZ/1.0"}, timeout=8)
            d2 = r2.json()
            resumen = d2.get("extract", "")
            if resumen:
                return "Segun Internet (Wikipedia - " + titulo + "): " + resumen + " Fuente: https://es.wikipedia.org/wiki/" + urllib.parse.quote(titulo)
    except:
        pass
    # 3. Si Wikipedia falla, usa DuckDuckGo
    try:
        url_ddg = "https://api.duckduckgo.com/?q=" + urllib.parse.quote(pregunta) + "&format=json&no_html=1&skip_disambig=1"
        r = requests.get(url_ddg, timeout=8)
        d = r.json()
        texto = d.get("AbstractText", "")
        if texto:
            return "Segun Internet (DuckDuckGo): " + texto + " Fuente: " + d.get("AbstractURL", "")
    except:
        pass
    return None

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    msg_original = data.get("msg", "")
    msg = msg_original.lower()
    contexto = data.get("contexto", "")

    if msg.strip() == "hola":
        return jsonify({"resp": "Hola Elviz! Ya estoy conectado a Internet. Soy JARVIZ, estudiante de ingenieria como tu, te hablo formal pero sin exagerar. Dime tu duda y la busco en Internet."})
    if "hora" in msg:
        hora = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"resp": "Son las " + hora})
    if "que puedes hacer" in msg or "qué puedes hacer" in msg:
        return jsonify({"resp": "Elviz, puedo: 1) Buscar en Internet cualquier duda en Wikipedia y explicartela. 2) Darte clima. 3) Abrir YouTube, Spotify, Gmail. 4) Guardar tu contexto. Preguntame lo que quieras, por ejemplo: Quien descubrio America o Que es la fotosintesis."})
    if "me llamo" in msg:
        try:
            nom = msg.split("me llamo")[1].strip().split()[0].capitalize()
        except:
            nom = ""
        nuevo = contexto + " | Me llamo " + nom if contexto else "Me llamo " + nom
        return jsonify({"resp": "Mucho gusto " + nom + ", ya te guarde.", "nuevo_ctx": nuevo})

    # 1. Primero intenta con Groq (IA)
    if GROQ_KEY and len(GROQ_KEY) > 20:
        try:
            sistema = "Eres JARVIZ, habla formal pero sin exagerar, como le gusta a Elviz. Responde COMPLETO, paso a paso. Contexto: " + contexto
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": "Bearer " + GROQ_KEY, "Content-Type": "application/json"},
                json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": msg_original}], "max_tokens": 2000, "temperature": 0.7},
                timeout=15
            )
            if r.status_code == 200:
                texto = r.json()["choices"][0]["message"]["content"]
                return jsonify({"resp": texto})
        except:
            pass

    # 2. Si Groq falla, busca en INTERNET en vivo
    resultado = buscar_internet(msg_original)
    if resultado:
        return jsonify({"resp": "Elviz, lo busque en Internet para ti: " + resultado + " ¿Quieres que te lo explique mas
