from flask import Flask, request, jsonify
import requests, os, urllib.parse, datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get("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", "").strip()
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
    h += ".pill2{background:#111;color:#fff;padding:10px 14px;border-radius:20px;margin:3px;border:none}"
    h += "#chat{flex:1;background:#fafafa;border-radius:15px;padding:12px;margin:12px 0;white-space:pre-wrap;overflow-y:auto;max-height:320px}"
    h += "#ctx{font-size:12px;background:#eef4ff;padding:8px;border-radius:12px}"
    h += ".bar{display:flex;background:#f1f1f1;border-radius:25px;padding:6px;gap:6px}"
    h += ".bar input{flex:1;border:none;background:transparent;outline:none;padding:10px}"
    h += ".bar button{border:none;background:#fff;width:38px;height:38px;border-radius:50%}"
    h += "</style></head><body>"
    h += "<div class='phone'>"
    h += "<div><span id='horaTop'></span> <span id='estadoVoz'>Voz OFF</span> <button onclick=toggleVoz()>Hablar</button></div>"
    h += "<h1>I am JARVIZ!</h1>"
    h += "<p style='text-align:center'>Hola Elviz, soy mejor que Siri para ti</p>"
    h += "<div>"
    h += "<button class='pill2' onclick=modo('estudio')>Modo Estudio</button>"
    h += "<button class='pill2' onclick=modo('gym')>Modo Gym</button>"
    h += "<button class='pill2' onclick=modo('noche')>Modo Noche</button>"
    h += "</div>"
    h += "<div>"
    h += "<button class='pill' onclick=clima()>Clima</button>"
    h += "<button class='pill' onclick=abrir('https://www.youtube.com')>YouTube</button>"
    h += "<button class='pill' onclick=abrir('https://mail.google.com')>Gmail</button>"
    h += "<button class='pill' onclick=abrir('https://open.spotify.com')>Spotify</button>"
    h += "<button class='pill' onclick=abrir('https://wa.me/')>WhatsApp</button>"
    h += "<button class='pill' onclick=enviarTexto('Que hora es?')>Mi hora</button>"
    h += "<button class='pill' onclick=recomendar()>Recomendaciones</button>"
    h += "<button class='pill' onclick=verContactos()>Contactos</button>"
    h += "<button class='pill' onclick=probarVoz()>Probar Voz</button>"
    h += "</div>"
    h += "<div id='ctx'>Contexto: <span id='ctxText'>Sin contexto</span> <button onclick=editarCtx()>Editar</button></div>"
    h += "<div id='chat'>Hola Elviz, preguntame algo.</div>"
    h += "<div class='bar'><span>+</span><input id='txt' placeholder='Preguntame algo...'><button onclick=escuchar()>Micro</button><button onclick=enviar() style='background:#111;color:#fff'>></button></div>"
    h += "</div>"
    h += "<script>"
    h += "let vozActiva=false,miUbicacion=null,rec=null;"
    h += "let contexto=localStorage.getItem('jarviz_ctx')||'Elviz, 18 anos, estudia ingenieria, toca guitarra';"
    h += "document.getElementById('ctxText').innerText=contexto;"
    h += "document.getElementById('horaTop').innerText=new Date().toLocaleTimeString();"
    h += "if(navigator.geolocation){navigator.geolocation.getCurrentPosition(function(p){miUbicacion={lat:p.coords.latitude,lon:p.coords.longitude};});}"
    h += "function abrir(u){window.open(u,'_blank');}"
    h += "function toggleVoz(){vozActiva=!vozActiva;document.getElementById('estadoVoz').innerText=vozActiva?'Voz ON':'Voz OFF';if(!vozActiva)speechSynthesis.cancel();}"
    h += "function hablar(t){if(!vozActiva)return;speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(t);u.lang='es-MX';u.rate=1;let voces=speechSynthesis.getVoices();let v=voces.find(function(x){return x.lang.indexOf('es')==0;});if(v)u.voice=v;speechSynthesis.speak(u);}"
    h += "function probarVoz(){vozActiva=true;document.getElementById('estadoVoz').innerText='Voz ON';let c=document.getElementById('chat');c.innerText+='\\n\\nJARVIZ: Hola Elviz, ya me escuchas? Esta es mi voz.';hablar('Hola Elviz, ya me escuchas? Esta es mi voz.');}"
    h += "function escuchar(){let SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){alert('Abre en Chrome, no en WhatsApp');return;}if(rec){try{rec.stop();}catch(e){}rec=null;return;}rec=new SR();rec.lang='es-MX';rec.onstart=function(){document.getElementById('estadoVoz').innerText='ESCUCHANDO...';};rec.onresult=function(e){let t=e.results[0][0].transcript;document.getElementById('txt').value=t;rec=null;document.getElementById('estadoVoz').innerText='Voz OFF';enviar();};rec.onerror=function(e){alert('Error micro: '+e.error);rec=null;};rec.onend=function(){rec=null;document.getElementById('estadoVoz').innerText='Voz OFF';};try{rec.start();}catch(e){alert('No se pudo abrir micro');}}"
    h += "function editarCtx(){let n=prompt('Tu contexto:',contexto);if(n!==null){contexto=n;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto;}}"
    h += "function clima(){if(!miUbicacion){alert('Permite ubicacion');return;}enviarTexto('Dame el clima lat '+miUbicacion.lat+' lon '+miUbicacion.lon);}"
    h += "function recomendar(){let t='Elviz, para ti: 1) Sigue con ingenieria, pregunta Que es Python 2) Practica guitarra 3) Preguntame el clima antes de salir 4) Pon musica para estudiar';let c=document.getElementById('chat');c.innerText+='\\n\\nJARVIZ: '+t;hablar(t);}"
    h += "function pedirMusica(c){if(!confirm('Permiso para abrir Spotify?'))return;window.open(c?'https://open.spotify.com/search/'+encodeURIComponent(c):'https://open.spotify.com/','_blank');}"
    h += "function modo(t){if(t=='estudio'){enviarTexto('Modo estudio');}if(t=='gym'){enviarTexto('Modo gym');}if(t=='noche'){enviarTexto('Modo noche');}}"
    h += "async function verContactos(){let c=document.getElementById('chat');if(!navigator.contacts){alert('Abre en Chrome Android para contactos');return;}try{let lista=await navigator.contacts.select(['name','tel'],{multiple:false});if(!lista.length)return;let con=lista[0];let nom=con.name?con.name[0]:'Sin nombre';let tel=con.tel&&con.tel[0]?con.tel[0].tel:'';c.innerText+='\\n\\nJARVIZ: Elegiste a '+nom+' - '+tel;let a=document.createElement('a');a.href='tel:'+tel;a.innerText=' Llamar a '+nom;a.style.display='block';a.style.background='#111';a.style.color='#fff';a.style.padding='10px';a.style.borderRadius='12px';a.style.textAlign='center';c.appendChild(a);}catch(e){alert('No diste permiso a contactos');}}"
    h += "async function enviar(){let v=document.getElementById('txt').value;if(!v)return;enviarTexto(v);}"
    h += "async function enviarTexto(v){let c=document.getElementById('chat');c.innerText+='\\n\\nTu: '+v;document.getElementById('txt').value='';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v,contexto:contexto,lat:miUbicacion?miUbicacion.lat:null,lon:miUbicacion?miUbicacion.lon:null})});let d=await r.json();c.innerText+='\\n\\nJARVIZ: '+d.resp;c.scrollTop=c.scrollHeight;hablar(d.resp);if(d.accion=='musica')pedirMusica(d.cancion);if(d.nuevo_ctx){contexto=d.nuevo_ctx;localStorage.setItem('jarviz_ctx',contexto);document.getElementById('ctxText').innerText=contexto;}}"
    h += "window.onload=function(){let c=document.getElementById('chat');c.innerText='Hola Elviz, soy JARVIZ. Ya te recuerdo: '+contexto+'. ¿Seguimos con ingenieria, con guitarra o te pongo musica? Siri no te recuerda asi.';}"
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
        return jsonify({"resp": "Hola Elviz! Soy JARVIZ, ya te recuerdo: " + contexto + ". Dime tu duda y la busco en Internet."})
    if "puedes hacer" in msg or "que haces" in msg:
        return jsonify({"resp": "Elviz, supero a Siri en esto: 1) Te recuerdo siempre 2) Busco en Internet largo 3) Clima con tu ubicacion 4) Musica con permiso 5) Voz y micro 6) Modos Estudio, Gym y Noche 7) Contactos que tu eliges"})
    if "modo estudio" in msg:
        return jsonify({"resp": "MODO ESTUDIO activado Elviz. Vamos con ingenieria. Te recomiendo: 1) Preguntame Que es Python 2) Te pongo musica tranquila. ¿Que estudiamos hoy? Dime: Pon musica para estudiar", "accion": "musica", "cancion": "musica para estudiar"})
    if "modo gym" in msg:
        return jsonify({"resp": "MODO GYM activado. A darle duro Elviz. Te pongo musica con energia para entrenar.", "accion": "musica", "cancion": "musica gym energia"})
    if "modo noche" in msg:
        return jsonify({"resp": "MODO NOCHE activado Elviz. Ya es de noche, baja la luz, pon musica chill y dime que te explico para dormir tranquilo."})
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
    if "pon musica" in msg or "reproduce" in msg or "musica para" in msg:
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
