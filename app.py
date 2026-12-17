from flask import Flask, request, jsonify
import requests, os, urllib.parse
app = Flask(__name__)
GROQ_KEY = os.environ.get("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", "").strip()

@app.route("/")
def inicio():
    h = ""
    h += "<html><head>"
    h += "<meta name='viewport'"
    h += " content='width=device-width, initial-scale=1'>"
    h += "<title>JARVIZ</title>"
    h += "<style>"
    h += "body{background:#f6f0f0;font-family:Arial;"
    h += "margin:0;display:flex;justify-content:center}"
    h += ".phone{background:#fff;width:100%;"
    h += "max-width:420px;min-height:100vh;"
    h += "padding:18px 16px 10px;display:flex;"
    h += "flex-direction:column;border-radius:28px}"
    h += "h1{text-align:center;font-size:26px;margin:0}"
    h += "p.sub{text-align:center;color:#777;font-size:14px}"
    h += "#chat{flex:1;background:#fafafa;"
    h += "border-radius:15px;padding:12px;"
    h += "margin:12px 0;white-space:pre-wrap;"
    h += "line-height:1.6;font-size:15px;"
    h += "overflow-y:auto;max-height:380px}"
    h += ".bar{display:flex;background:#f1f1f1;"
    h += "border-radius:25px;padding:6px;gap:6px}"
    h += ".bar input{flex:1;border:none;"
    h += "background:transparent;outline:none;"
    h += "font-size:15px;padding:10px 0}"
    h += ".bar button{border:none;background:#111;"
    h += "color:#fff;width:40px;height:40px;"
    h += "border-radius:50%;font-size:16px}"
    h += "</style></head><body>"
    h += "<div class='phone'>"
    h += "<h1>I am JARVIZ!</h1>"
    h += "<p class='sub'>Conectado a Internet</p>"
    h += "<div id='chat'>Hola Elviz, preguntame algo.</div>"
    h += "<div class='bar'>"
    h += "<input id='txt' placeholder='Preguntame algo...'>"
    h += "<button onclick='enviar()'>></button>"
    h += "</div></div>"
    h += "<script>"
    h += "async function enviar(){"
    h += "let v=document.getElementById('txt').value;"
    h += "if(!v) return;"
    h += "let c=document.getElementById('chat');"
    h += "c.innerText=c.innerText+'\\n\\nTu: '+v;"
    h += "document.getElementById('txt').value='';"
    h += "let r=await fetch('/chat',"
    h += "{method:'POST',"
    h += "headers:{'Content-Type':'application/json'},"
    h += "body:JSON.stringify({msg:v})});"
    h += "let d=await r.json();"
    h += "c.innerText=c.innerText+'\\n\\nJARVIZ: '+d.resp;"
    h += "c.scrollTop=c.scrollHeight;"
    h += "}"
    h += "</script></body></html>"
    return h

def buscar_wiki(termino):
    try:
        u1 = "https://es.wikipedia.org/w/api.php"
        u1 += "?action=query&list=search&srsearch="
        u1 += urllib.parse.quote(termino)
        u1 += "&format=json"
        head = {"User-Agent": "JARVIZ/1.0"}
        r = requests.get(u1, headers=head, timeout=8)
        datos = r.json()
        lista = datos.get("query", {}).get("search", [])
        if not lista:
            return None
        titulo = lista[0]["title"]
        u2 = "https://es.wikipedia.org/api/rest_v1/"
        u2 += "page/summary/" + urllib.parse.quote(titulo)
        r2 = requests.get(u2, headers=head, timeout=8)
        d2 = r2.json()
        resumen = d2.get("extract", "")
        if resumen:
            res = "Segun Wikipedia - "
            res += titulo + ": " + resumen
            return res
    except:
        pass
    return None

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    msg_original = data.get("msg", "")
    msg = msg_original.lower()
    msg = msg.replace("jarvis", "").replace("jarviz", "")
    msg = msg.replace("pue", "").strip()
    # 1. PRIMERO lo local, NUNCA buscar esto en Wikipedia
    if msg in ["hola", "holaa", "hi", "que onda"]:
        return jsonify({"resp": "Hola Elviz! Soy JARVIZ, ya estoy aqui. Dime tu duda y la busco en Internet."})
    if "puedes hacer" in msg or "que haces" in msg or "que sabes" in msg:
        resp = "Elviz, puedo hacer esto: "
        resp += "1) Buscar en Internet cualquier duda "
        resp += "y explicartela. "
        resp += "2) Darte clima. "
        resp += "3) Abrir YouTube, Spotify, Gmail. "
        resp += "4) Guardar tu contexto. "
        resp += "Prueba con: Quien descubrio America, "
        resp += "Que es Python, Que es la fotosintesis."
        return jsonify({"resp": resp})
    if "hora" in msg:
        import datetime
        hora = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"resp": "Son las " + hora})
    if "america" in msg:
        return jsonify({"resp": "Elviz, America la descubrio Cristobal Colon el 12 de octubre de 1492. Buscaba Asia pero llego a las Bahamas. Americo Vespucio despues se dio cuenta que era un continente nuevo, por eso se llama America."})
    # 2. Solo si es duda real, busca en Internet
    if "que es" in msg or "quien" in msg or "quienes" in msg or "como funciona" in msg or "por que" in msg or "cuando" in msg:
        # Limpia para Wikipedia
        q = msg.replace("que es", "")
        q = q.replace("quien", "")
        q = q.replace("quienes", "")
        q = q.replace("como funciona", "")
        q = q.replace("por que", "")
        q = q.replace("?", "")
        q = q.strip()
        wiki = buscar_wiki(q)
        if wiki:
            return jsonify({"resp": wiki})
        return jsonify({"resp": "Busque en Internet " + q + " y no encontre nada claro. Intenta con otra palabra."})
    # 3. Groq si hay llave
    if GROQ_KEY and len(GROQ_KEY) > 20:
        try:
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": "Bearer " + GROQ_KEY},
                json={"model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": msg_original}]},
                timeout=15
            )
            if r.status_code == 200:
                texto = r.json()["choices"][0]["message"]["content"]
                return jsonify({"resp": texto})
        except:
            pass
    return jsonify({"resp": "Te escuche Elviz: " + msg_original + ". Dime una duda concreta, ej: Que es Python, Quien fue Einstein."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
