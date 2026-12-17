from flask import Flask, request, jsonify
import requests, os, re, datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get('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','').strip()
HTML = '''
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><title>JARVIZ</title>
<style>
*{box-sizing:border-box}
body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}
.phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px 16px 10px;display:flex;flex-direction:column;border-radius:28px}
.top{display:flex;justify-content:space-between;font-size:12px;color:#888}
.avatar{width:80px;height:80px;border-radius:50%;object-fit:cover;margin:20px auto 10px;display:block;border:2px solid #000}
h1{text-align:center;font-size:26px;margin:0}
p.sub{text-align:center;color:#777;font-size:14px}
.pills{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:12px}
.pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;font-size:12px;cursor:pointer}
#chat{flex:1;overflow-y:auto;margin:12px 0;font-size:14px;line-height:1.6;white-space:pre-wrap;word-wrap:break-word;color:#222;max-height:320px;padding:10px;background:#fafafa;border-radius:15px}
#ctx{font-size:12px;background:#eef4ff;padding:8px;border-radius:12px}
.bar{display:flex;align-items:center;background:#f1f1f1;border-radius:25px;padding:6px 6px 6px 12px;gap:6px}
.bar input{flex:1;border:none;background:transparent;outline:none;font-size:14px;padding:10px 0}
.bar button{border:none;background:#fff;width:38px;height:38px;border-radius:50%;font-size:18px;cursor:pointer}
.btnVoz{background:#111!important;color:#fff}
</style></head>
<body><div class="phone">
<div class="top"><span id="horaTop"></span><span><span id="estadoVoz">Voz OFF</span> <button onclick="toggleVoz()" style="border:1px solid #ddd;border-radius:15px;padding:4px 8px">Hablar</button></span></div>
<img class="avatar" src="https://i.imgur.com/8Qm8X7a.png">
<h1>I am JARVIZ! How can I help you?</h1>
<p class="sub">Hola, soy JARVIZ. Dime tu nombre y en que te ayudo.</p>
<div class="pills">
<button class="pill" onclick="clima()">Clima ></button>
<button class="pill" onclick="abrir('https://www.youtube.com')">YouTube ></button>
<button class="pill" onclick="abrir('https://mail.google.com')">Gmail ></button>
<button class="pill" onclick="abrir('https://open.spotify.com')">Spotify ></button>
<button class="pill" onclick="abrir('https://wa.me/')">WhatsApp ></button>
<button class="pill" onclick="enviarTexto('URGENTE')" style="background:#ff2222;color:#fff">🚨 URGENTE ></button>
</div>
<div id="ctx">🧠 Contexto: <span id="ctxText">Sin contexto</span> <button onclick="editarCtx()">✏️</button></div>
<div id="chat">Hola, soy JARVIZ. Bienvenido.</div>
<div class="bar"><span>+</span><input id="txt" placeholder="Ask me something..."><button onclick="escuchar()">Micro</button><button class="btnVoz" onclick="enviar()">Enviar</button></div>
</div>
<script>
let vozActiva=false, miUbicacion=null, contexto=localStorage.getItem('jarviz_ctx')||'';
document.getElementById('horaTop').innerText=new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'});
document.getElementById('ctxText').innerText=contexto||'Sin contexto';
if(navigator.geolocation){ navigator.geolocation.getCurrentPosition(p=>{ miUbicacion={lat:p.coords.latitude,lon:p.coords.longitude}; },()=>{}); }
function abrir(u){ window.open(u,'_blank'); }
function toggleVoz(){ vozActiva=!vozActiva; document.getElementById('estadoVoz').innerText=vozActiva?'Voz ON':'Voz OFF'; if(!vozActiva) speechSynthesis.cancel(); }
function hablar(t,f=false){ if(!vozActiva&&!f) return; speechSynthesis.cancel(); let u=new SpeechSynthesisUtterance(t); u.lang='es-MX'; speechSynthesis.speak(u); }
function escuchar(){ try{ let r=new (window.SpeechRecognition||window.webkitSpeechRecognition)(); r.lang='es-MX'; r.onresult=e=>{ document.getElementById('txt').value=e.results[0][0].transcript; enviar(); }; r.start(); }catch(e){ alert('Usa Chrome y permite el micro'); } }
function editarCtx(){ let n=prompt('Tu contexto:',contexto); if(n!==null){ contexto=n; localStorage.setItem('jarviz_ctx',contexto); document.getElementById('ctxText').innerText=contexto||'Sin contexto'; } }
function clima(){ if(!miUbicacion){ alert('Permite ubicacion'); return; } enviarTexto('Dame el clima de mi ubicacion lat '+miUbicacion.lat+' lon '+miUbicacion.lon); }
function pedirMusica(c){ if(!confirm('¿Permiso para abrir Spotify?')) return; window.open(c?`https://open.spotify.com/search/${encodeURIComponent(c)}`:'https://open.spotify.com/','_blank'); }
async function enviar(){ let v=document.getElementById('txt').value; if(!v) return; enviarTexto(v); }
async function enviarTexto(v){
 let chat=document.getElementById('chat'); chat.innerText+='\\n\\nTu: '+v; document.getElementById('txt').value='';
 let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:v, contexto:contexto, lat:miUbicacion?miUbicacion.lat:null, lon:miUbicacion?miUbicacion.lon:null})});
 let d=await r.json(); chat.innerText+='\\n\\nJARVIZ: '+d.resp; chat.scrollTop=chat.scrollHeight; hablar(d.resp, d.urgente);
 if(d.accion=='musica') pedirMusica(d.cancion);
 if(d.accion=='llamar') window.location.href='tel:'+d.numero;
 if(d.nuevo_ctx){ contexto=d.nuevo_ctx; localStorage.setItem('jarviz_ctx',contexto); document.getElementById('ctxText').innerText=contexto; }
}
document.getElementById('txt').addEventListener('keydown',e=>{ if(e.key==='Enter') enviar(); });
</script></body></html>
'''

def ia(msg, contexto, urgente=False):
    # Intenta Groq, si falla regresa None y usamos modo local
    if not GROQ_KEY or len(GROQ_KEY)<20: return None
    try:
        r=requests.post('https://api.groq.com/openai/v1/chat/completions',
            headers={'Authorization':'Bearer '+GROQ_KEY,'Content-Type':'application/json'},
            json={'model':'llama-3.3-70b-versatile','messages':[{'role':'system','content':f'Eres JARVIZ, responde COMPLETO, español chido. Contexto: {contexto}. Si es urgente responde corto y di si llamar al 911.'},{'role':'user','content':msg}],'max_tokens':2000},
            timeout=15)
        if r.status_code==200: return r.json()['choices'][0]['message']['content']
    except: pass
    return None

@app.route('/')
def inicio(): return HTML
@app.route('/chat', methods=['POST'])
def chat():
    data=request.json or {}
    msg_original=data.get('msg',''); msg=msg_original.lower()
    contexto=data.get('contexto',''); lat=data.get('lat'); lon=data.get('lon')
    urgente='urgente' in msg or 'emergencia' in msg or 'auxilio' in msg

    # --- 1. CLIMA (siempre funciona, no necesita Groq) ---
    if 'clima' in msg or 'llover' in msg or 'lluvia' in msg:
        if lat and lon:
            try:
                c=requests.get(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto',timeout=6).json()
                return jsonify({'resp':f'En tu ubicación hay {c["current"]["temperature_2m"]} grados. Max {c["daily"]["temperature_2m_max"][0]} Min {c["daily"]["temperature_2m_min"][0]} Lluvia {c["daily"]["precipitation_probability_max"][0]}%. ' + ('Lleva paraguas, va a llover.' if c["daily"]["precipitation_probability_max"][0]>40 else 'Clima tranquilo.')})
            except: pass
        return jsonify({'resp':'Para darte tu clima exacto, permite tu ubicación y pica Clima.'})

    # --- 2. MUSICA (pide permiso y abre Spotify) ---
    if 'pon musica' in msg or 'pon música' in msg or 'reproduce' in msg:
        cancion=msg_original.lower().replace('pon música','').replace('pon musica','').replace('reproduce','').replace('de','').strip()
        return jsonify({'resp':f'Va, te abro Spotify con {cancion if cancion else "música"}. Te va a pedir permiso.','accion':'musica','cancion':cancion})

    # --- 3. LLAMADAS ---
    if 'llam' in msg or 'marca' in msg:
        for n,num in CONTACTOS.items():
            if n in msg: return jsonify({'resp':f'Va, le marco a {n}, te abrí el marcador.','accion':'llamar','numero':num})
        nums=re.findall(r'\d{7,13}', msg_original)
        if nums: return jsonify({'resp':f'Va, marco al {nums[0]}','accion':'llamar','numero':nums[0]})
        return jsonify({'resp':'¿A quién le llamo? Dime nombre o número, ej: Llámale a mamá'})

    # --- 4. URGENTE ---
    if urgente:
        return jsonify({'resp':'🚨 MODO URGENTE. Dime qué pasa. Si es grave llama YA al 911. ¿Qué pasó? ¿Estás bien?','urgente':True})

    # --- 5. HORA / SALUDOS (siempre contestan) ---
    if msg.strip() in ['hola','hi','que onda','qué onda']: return jsonify({'resp':'Hola bro! Ya estoy aquí, sí te escucho. ¿En qué te ayudo? ¿Clima, música, llamada?'})
    if 'hora' in msg: return jsonify({'resp':f'Son las {datetime.datetime.now().strftime("%I:%M %p")}.'})
    if 'me llamo' in msg:
        try: nom=msg.split('me llamo')[1].strip().split()[0].capitalize()
        except: nom=''
        nuevo=(contexto+' | Me llamo '+nom).strip(' |') if contexto else 'Me llamo '+nom
        return jsonify({'resp':f'Mucho gusto {nom}, ya te guardé en mi contexto. ¿En qué te ayudo?','nuevo_ctx':nuevo})
    if msg.strip() in ['hazlo','ponla','ponlo','eso']: return jsonify({'resp':'¿De qué bro? No me dijiste contexto. Dime qué canción, a quién llamo o qué quieres que haga.'})

    # --- 6. IA CON GROQ, SI FALLA CONTESTA EN MODO SIMPLE PERO CONTESTA ---
    resp_ia = ia(msg_original, contexto, urgente)
    if resp_ia: return jsonify({'resp':resp_ia})
    return jsonify({'resp':f'Te escuché, me dijiste: '"{msg_original}" "Mi IA de Groq no está conectada ahorita, pero sí te contesto y sí puedo hacer clima, música, llamadas y hora"
