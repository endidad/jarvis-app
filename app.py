from flask import Flask, request, jsonify
import requests, os, urllib.parse, datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get("GROQ_KEY", "").strip()
@app.route("/")
def inicio():
    h = ""
    h += "<html><head>"
    h += "<meta name='viewport' content='width=device-width, initial-scale=1'>"
    h += "<title>JARVIZ</title>"
    h += "<style>"
    h += "body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}"
    h += ".phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px;display:flex;flex-direction:column;border-radius:28px}"
    h += "h1{text-align:center;margin:0}"
    h += ".pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;margin:3px}"
    h += "#chat{flex:1;background:#fafafa;border-radius:15px;padding:12px;margin:12px 0;white-space:pre-wrap;overflow-y:auto;max-height:320px}"
    h += "#ctx{font-size:12px;background:#eef4ff;padding:8px;border-radius:12px}"
    h += ".bar{display:flex;background:#f1f1f1;border-radius:25px;padding:6px;gap:6px}"
    h += ".bar input{flex:1;border:none;background:transparent;outline:none;padding:10px}"
    h += ".bar button{border:none;background:#fff;width:38px;height:38px;border-radius:50%}"
    h += "</style></head><body>"
    h += "<div class='phone'>"
    h += "<div><span id='horaTop'></span> <span id='estadoVoz'>Voz OFF</span> <button onclick=toggleVoz()>Hablar</button></div>"
    h += "<h1>I am JARVIZ!</h1>"
    h += "<p style='text-align:center'>Hola, soy JARVIZ con Internet</p>"
    h += "<div>"
    h += "<button class='pill' onclick=clima()>Clima</button>"
    h += "<button class='pill' onclick=abrir('https://www.youtube.com')>YouTube</button>"
    h += "<button class='pill' onclick=abrir('https://mail.google.com')>Gmail</button>"
    h += "<button class='pill' onclick=abrir('https://open.spotify.com')>Spotify</button>"
    h += "<button class='pill' onclick=abrir('https://wa.me/')>WhatsApp</button>"
    h += "<button class='pill' onclick=enviarTexto('Que hora es?')>Mi hora</button>"
    h += "<button class='pill' onclick=recomendar()>Recomendaciones</button>"
    h += "</div>"
    h += "<div id='ctx'>Contexto: <span id='ctxText'>Sin contexto</span> <button onclick=editarCtx()>Editar</button></div>"
    h += "<div id='chat'>Hola Elviz, preguntame algo.</div>"
    h += "<div class='bar'><span>+</span><input id='txt' placeholder='Preguntame algo...'><button onclick=escuchar()>Micro</button><button onclick=enviar() style='background:#111;color:#fff'>></button></div>"
    h += "</div>"
    h += "<script>"
    h += "let vozActiva=false,miUbicacion=null;"
    h += "let contexto=localStorage.getItem('jarviz_ctx')||'';"
    h += "document.getElementById('ctxText').innerText=contexto||'Sin contexto';"
    h += "document.getElementById('horaTop').innerText=new Date().toLocaleTimeString();"
    h += "if(navigator.geolocation){navigator.geolocation.getCurrentPosition(function(p){miUbicacion={lat:p.coords.latitude,lon:p.coords.longitude};});}"
    h += "function abrir(u){window.open(u,'_blank');}"
    h += "function toggleVoz(){vozActiva=!vozActiva;document.getElementById('estadoVoz').innerText=vozActiva?'Voz ON':'Voz OFF';if(!vozActiva)speechSynthesis.cancel();}"
    h += "function hablar(t){if(!vozActiva)return;speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(t);u.lang='es-MX';speechSynthesis.speak(u);}"
    h += "function escuchar(){try{let r=new (window.SpeechRecognition||window.webkitSpeechRecognition)();r.lang='es-MX';r.onresult=function(e){document.getElementById('txt').value=e.results[0][0].transcript;enviar();};r.start();}catch(e){alert('Usa Chrome y permite micro');}}"
    h += "function editarCtx(){let n=prompt('Tu contexto:',contexto);if(n!==null){contexto=n;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto||'Sin contexto';}}"
    h += "function clima(){if(!miUbicacion){alert('Permite ubicacion');return;}enviarTexto('Dame el clima lat '+miUbicacion.lat+' lon '+miUbicacion.lon);}"
    h += "function recomendar(){let t='Te recomiendo: 1) Preguntame el clima 2) Pideme musica 3) Abre Gmail 4) Preguntame la hora 5) Activa Hablar';let c=document.getElementById('chat');c.innerText+='\\n\\nJARVIZ: '+t;hablar(t);}"
    h += "function pedirMusica(c){if(!confirm('Permiso para abrir Spotify?'))return;window.open(c?'https://open.spotify.com/search/'+encodeURIComponent(c):'https://open.spotify.com/','_blank');}"
    h += "async function enviar(){let v=document.getElementById('txt').value;if(!v)return;enviarTexto(v);}"
    h += "async function enviarTexto(v){let c=document.getElementById('chat');c.innerText+='\\n\\nTu: '+v;document.getElementById('txt').value='';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v,contexto:contexto,lat:miUbicacion?miUbicacion.lat:null,lon:miUbicacion?miUbicacion.lon:null})});let d=await r.json();c.innerText+='\\n\\nJARVIZ: '+d.resp;c.scrollTop=c.scrollHeight;hablar(d.resp);if(d.accion=='musica')pedirMusica(d.cancion);if(d.nuevo_ctx){contexto=d.nuevo_ctx;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto;}}"
    h += "</script></body></html>"
    return h
def sin_acento(t):
    t = t.replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u").replace("ñ","n")
    return t
def buscar_wiki(termino):
    try:
        u1 = "https://es.wikipedia.org/w/api.php?action=query&list=search&srsearch=" + urllib.parse.quote(termino) + "&format=json"
        r = requests.get(u1, headers={"User-Agent": "JARVIZ/1.0"}, timeout=8)
        lista = r.json().get("query", {}).get("search", [])
        if not lista:
            return None
        titulo = lista[0]["title"]
        u2 = "https://es.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(titulo)
        r2 = requests.get(u2, headers={"User-Agent": "JARVIZ/1.0"}, timeout=8)
        resumen = r2.json().get("extract", "")
        if resumen:
            return "Segun Wikipedia - " + titulo + ": " + resumen
    except:
        pass
    return None
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    msg_original = data.get("msg", "")
    msg = sin_acento(msg_original.lower().replace("jarvis","").replace("jarviz","").replace("pue",""))
    contexto = data.get("contexto", "")
    lat = data.get("lat")
    lon = data.get("lon")
    if msg.strip() in ["hola", "holaa", "hi", "que onda"]:
        return jsonify({"resp": "Hola Elviz! Soy JARVIZ, ya estoy aqui. Dime tu duda y la busco en Internet."})
    if "puedes hacer" in msg or "que haces" in msg:
        return jsonify({"resp": "Elviz, puedo: 1) Buscar en Internet 2) Clima con tu ubicacion 3) Musica con permiso 4) Hablarte con voz y escucharte 5) Guardar tu contexto"})
    if "hora" in msg:
        hora = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"resp": "Son las " + hora})
    if "america" in msg:
        return jsonify({"resp": "Elviz, America la descubrio Cristobal Colon el 12 de octubre de 1492. Buscaba Asia pero llego a las Bahamas."})
    if "clima" in msg:
        if lat and lon:
            try:
                u = "https://api.open-meteo.com/v1/forecast?latitude=" + str(lat) + "&longitude=" + str(lon) + "&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto"
                c = requests.get(u, timeout=6).json()
                temp = str(c["current"]["temperature_2m"])
                mx = str(c["daily"]["temperature_2m_max"][0])
                mn = str(c["daily"]["temperature_2m_min"][0])
                ll = str(c["daily"]["precipitation_probability_max"][0])
                return jsonify({"resp": "En tu ubicacion hay " + temp + " grados. Max " + mx + " Min " + mn + " Lluvia " + ll + "%."})
            except:
                pass
        return jsonify({"resp": "Para tu clima exacto, permite ubicacion y pica Clima."})
    if "pon musica" in msg or "reproduce" in msg:
        cancion = sin_acento(msg_original.lower()).replace("pon musica","").replace("reproduce","").replace("de","").strip()
        return jsonify({"resp": "Va, te abro Spotify con " + cancion + ". Te va a pedir permiso.", "accion": "musica", "cancion": cancion})
    if "me llamo" in msg:
        try:
            nom = msg.split("me llamo")[1].strip().split()[0].capitalize()
        except:
            nom = ""
        nuevo = contexto + " | Me llamo " + nom if contexto else "Me llamo " + nom
        return jsonify({"resp": "Mucho gusto " + nom + ", ya te guarde.", "nuevo_ctx": nuevo})
    if "que es" in msg or "quien" in msg or "como funciona" in msg or "por que" in msg:
        q = msg.replace("que es","").replace("quien","").replace("como funciona","").replace("por que","").replace("?","").strip()
        wiki = buscar_wiki(q)
        if wiki:
            return jsonify({"resp": wiki})
    if GROQ_KEY and len(GROQ_KEY) > 20:
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": "Bearer " + GROQ_KEY}, json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": msg_original}]}, timeout=15)
            if r.status_code == 200:
                texto = r.json()["choices"][0]["message"]["content"]
                return jsonify({"resp": texto})
        except:
            pass
    return jsonify({"resp": "Te escuche Elviz: " + msg_original + ". Dime una duda concreta, ej: Que es Python, Quien fue Einstein."})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
