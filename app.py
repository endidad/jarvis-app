from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

GROQ_KEY = os.environ.get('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', '')
HTML = '''
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIZ</title>
<style>
*{box-sizing:border-box}
body{background:#f6f0f0;font-family:Arial;margin:0;display:flex;justify-content:center}
.phone{background:#fff;width:100%;max-width:420px;min-height:100vh;padding:18px 16px 10px;display:flex;flex-direction:column;border-radius:28px}
.top{display:flex;justify-content:space-between;font-size:12px;color:#888}
.avatar{width:80px;height:80px;border-radius:50%;object-fit:cover;margin:30px auto 12px;display:block;border:2px solid #000}
h1{text-align:center;font-size:28px;margin:0;color:#111}
p.sub{text-align:center;color:#777;font-size:14px;line-height:1.5;padding:0 18px}
.pills{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:16px}
.pill{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:20px;font-size:12px;cursor:pointer}
#chat{flex:1;overflow-y:auto;margin:14px 0;text-align:left;font-size:14px;line-height:1.6;white-space:pre-wrap;word-wrap:break-word;color:#222;max-height:340px;padding:10px;background:#fafafa;border-radius:15px}
.bar{display:flex;align-items:center;background:#f1f1f1;border-radius:25px;padding:6px 6px 6px 12px;gap:6px}
.bar input{flex:1;min-width:0;border:none;background:transparent;outline:none;font-size:14px;padding:10px 0}
.bar button{border:none;background:#fff;min-width:38px;height:38px;border-radius:50%;font-size:12px;cursor:pointer}
.btnVoz{background:#111!important;color:#fff}
</style>
</head>

<body>
<div class="phone">

<div class="top">
<span id="horaTop"></span>
<span>
<span id="estadoVoz">Voz OFF</span>
<button onclick="toggleVoz()" style="border:1px solid #ddd;border-radius:15px;padding:4px 8px">Hablar</button>
</span>
</div>

<img class="avatar" src="jarviz.png" alt="JARVIZ">

<h1 id="titulo">I am JARVIZ! How can I help you?</h1>

<p class="sub">
Hola, soy JARVIZ. Como te llamas? Eres hombre o mujer y cuantos anos tienes?
Asi te atiendo mejor y te hablo con respeto.
</p>

<div class="pills">
<button class="pill" onclick="clima()">Clima de mi ubicacion ></button>
<button class="pill" onclick="abrir('https://www.youtube.com')">YouTube ></button>
<button class="pill" onclick="abrir('https://mail.google.com')">Gmail ></button>
<button class="pill" onclick="abrir('https://open.spotify.com')">Spotify ></button>
<button class="pill" onclick="abrir('https://wa.me/')">WhatsApp ></button>
<button class="pill" onclick="recomendar()">Recomendaciones ></button>
<button class="pill" onclick="enviarTexto('Que hora es en mi ubicacion?')">Mi hora ></button>
</div>

<div id="chat">
Hola, soy JARVIZ. Bienvenido. Como te llamas?
Dime tu nombre, si eres hombre o mujer y tu edad para atenderte como se debe.
En que te ayudo hoy?
</div>

<div class="bar">
<span style="font-size:20px">+</span>
<input id="txt" placeholder="Ask me something... Preguntame algo...">
<button onclick="escuchar()">Micro</button>
<button class="btnVoz" onclick="enviar()">Enviar</button>
</div>

</div>

<script>
let vozActiva=false;
let nombre=localStorage.getItem('jarviz_nombre')||'';
let genero=localStorage.getItem('jarviz_genero')||'';
let edad=localStorage.getItem('jarviz_edad')||'';
let miUbicacion=null;

function saludoHora(){
 let h=new Date().getHours();
 if(h>=6&&h<12) return 'Buenos dias';
 if(h>=12&&h<19) return 'Buenas tardes';
 return 'Buenas noches';
}

document.getElementById('horaTop').innerText =
 saludoHora()+' - '+new Date().toLocaleTimeString([],{
 hour:'2-digit',minute:'2-digit'
});

if(nombre){
 document.getElementById('titulo').innerText =
 saludoHora()+', '+nombre+'. Soy JARVIZ, en que te ayudo?';
}

if(navigator.geolocation){
 navigator.geolocation.getCurrentPosition(
 p=>{
 miUbicacion={
 lat:p.coords.latitude,
 lon:p.coords.longitude
 };
 },
 ()=>{},
 {enableHighAccuracy:true}
 );
}

function abrir(url){
 window.open(url,'_blank');
}

function toggleVoz(){
 vozActiva=!vozActiva;
 document.getElementById('estadoVoz').innerText =
 vozActiva?'Voz ON':'Voz OFF';

 if(!vozActiva && 'speechSynthesis' in window){
 speechSynthesis.cancel();
 }
}

function hablar(t){
 if(!vozActiva || !('speechSynthesis' in window)) return;

 speechSynthesis.cancel();

 let u=new SpeechSynthesisUtterance(t);
 u.lang='es-MX';
 u.rate=1;

 speechSynthesis.speak(u);
}

function escuchar(){
 try{
 let Reconocimiento=window.SpeechRecognition||window.webkitSpeechRecognition;

 if(!Reconocimiento){
 alert('Tu navegador no soporta reconocimiento de voz.');
 return;
 }

 let rec=new Reconocimiento();
 rec.lang='es-MX';

 rec.onresult=e=>{
 document.getElementById('txt').value=e.results[0][0].transcript;
 enviar();
 };

 rec.onerror=()=>{
 alert('No pude escucharte. Permite el microfono y vuelve a intentar.');
 };

 rec.start();

 }catch(e){
 alert('No pude activar el microfono.');
 }
}

function recomendar(){
 let t='Te recomiendo: 1) Preguntame el clima de tu ubicacion 2) Pideme musica en YouTube 3) Abre tu Gmail con el boton 4) Preguntame la hora de tu ciudad 5) Si quieres que te hable, activa el boton Hablar';

 let c=document.getElementById('chat');

 c.innerText+='\\n\\nJARVIZ: '+t;
 c.scrollTop=c.scrollHeight;

 hablar(t);
}

function clima(){
 if(!miUbicacion){
 alert('Permite tu ubicacion para darte tu clima exacto');
 return;
 }

 enviarTexto(
 'Dame el clima de mi ubicacion, avisame si va a llover o si hay mucho sol. Mi lat es '+
 miUbicacion.lat+' y lon es '+miUbicacion.lon
 );
}

async function enviar(){
 let v=document.getElementById('txt').value.trim();
 if(!v) return;

 await enviarTexto(v);
}

async function enviarTexto(v){

 let chat=document.getElementById('chat');
 let entrada=document.getElementById('txt');

 chat.innerText+='\\n\\nTu: '+v;
 entrada.value='';

 let resp='';

 try{

 const controlador=new AbortController();
 const temporizador=setTimeout(()=>{
 controlador.abort();
 },35000);

 let r;

 try{
 r=await fetch('/chat',{
 method:'POST',
 headers:{'Content-Type':'application/json'},
 body:JSON.stringify({
 msg:v,
 nombre:nombre,
 genero:genero,
 edad:edad,
 lat:miUbicacion?miUbicacion.lat:null,
 lon:miUbicacion?miUbicacion.lon:null
 }),
 signal:controlador.signal
 });
 }finally{
 clearTimeout(temporizador);
 }

 if(!r.ok){
 throw new Error('Servidor HTTP '+r.status);
 }

 let d=await r.json();

 resp=d.resp||'No he recibido una respuesta valida.';

 if(d.nombre){
 nombre=d.nombre;
 localStorage.setItem('jarviz_nombre',nombre);
 document.getElementById('titulo').innerText =
 saludoHora()+', '+nombre+'. Soy JARVIZ, en que te ayudo?';
 }

 if(d.genero){
 genero=d.genero;
 localStorage.setItem('jarviz_genero',genero);
 }

 if(d.edad){
 edad=d.edad;
 localStorage.setItem('jarviz_edad',edad);
 }

 }catch(error){

 console.error('ERROR JARVIZ:',error);

 if(error.name==='AbortError'){
 resp='La conexion ha tardado demasiado. Intente nuevamente.';
 }else{
 resp='No he podido comunicarme con el servidor de JARVIZ.';
 }

 }

 chat.innerText+='\\n\\nJARVIZ: '+resp;
 chat.scrollTop=chat.scrollHeight;

 hablar(resp);
}

document.getElementById('txt').addEventListener('keydown',e=>{
 if(e.key==='Enter') enviar();
});
</script>

</body>
</html>
'''

@app.route('/')
def inicio():
    return HTML


@app.route('/chat', methods=['POST'])
def chat():

    data = request.get_json(silent=True) or {}

    msg_original = str(data.get('msg') or '')
    msg = msg_original.lower()

    nombre = data.get('nombre') or ''
    genero = data.get('genero') or ''
    edad = data.get('edad') or ''

    lat = data.get('lat')
    lon = data.get('lon')

    malas = (
        'xxx',
        'porno',
        'http://',
        'https://',
        'www.',
        'free money',
        'ganar dinero facil'
    )

    if any(x in msg for x in malas) and 'youtube' not in msg and 'gmail' not in msg:
        return jsonify({
            'resp':'Lo siento, por seguridad no puedo abrir ese tipo de enlaces.',
            'nombre':nombre,
            'genero':genero,
            'edad':edad
        })

    if 'me llamo'
