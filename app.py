from flask import Flask, request, jsonify
import requests, os, urllib.parse
app = Flask(__name__)
GROQ_KEY = os.environ.get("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", "").strip()

@app.route("/")
def inicio():
    h = ""
    h += "<html><head><title>JARVIZ</title></head><body>"
    h += "<h1>I am JARVIZ!</h1>"
    h += "<p>Hola, soy JARVIZ con Internet</p>"
    h += "<div id='chat'>Hola, bienvenido.</div>"
    h += "<input id='txt' placeholder='Preguntame algo'>"
    h += "<button onclick='enviar()'>Enviar</button>"
    h += "<script>"
    h += "async function enviar(){"
    h += "let v=document.getElementById('txt').value;"
    h += "if(!v) return;"
    h += "let c=document.getElementById('chat');"
    h += "c.innerText=c.innerText+' Tu: '+v;"
    h += "document.getElementById('txt').value='';"
    h += "let r=await fetch('/chat',"
    h += "{method:'POST',"
    h += "headers:{'Content-Type':'application/json'},"
    h += "body:JSON.stringify({msg:v})});"
    h += "let d=await r.json();"
    h += "c.innerText=c.innerText+' JARVIZ: '+d.resp;"
    h += "}"
    h += "</script></body></html>"
    return h

def buscar_wiki(pregunta):
    try:
        q = urllib.parse.quote(pregunta)
        u1 = "https://es.wikipedia.org/w/api.php"
        u1 += "?action=query&list=search&srsearch="
        u1 += q + "&format=json"
        r = requests.get(u1, timeout=8)
        datos = r.json()
        lista = datos.get("query", {}).get("search", [])
        if not lista:
            return None
        titulo = lista[0]["title"]
        u2 = "https://es.wikipedia.org/api/rest_v1/"
        u2 += "page/summary/" + urllib.parse.quote(titulo)
        r2 = requests.get(u2, timeout=8)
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
    if msg.strip() == "hola":
        return jsonify({"resp": "Hola Elviz, ya estoy con Internet"})
    if "hora" in msg:
        import datetime
        hora = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"resp": "Son las " + hora})
    # Intenta Groq
    if GROQ_KEY and len(GROQ_KEY) > 20:
        try:
            sistema = "Eres JARVIZ, responde completo."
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
    # Si Groq falla, busca en Internet
    wiki = buscar_wiki(msg_original)
    if wiki:
        return jsonify({"resp": wiki})
    return jsonify({"resp": "Busque en Internet y no encontre: " + msg_original})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
