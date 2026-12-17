from flask import Flask, request, jsonify
import requests
import os
import re

# ==========================================
# JARVIZ119 - ASISTENTE PERSONAL
# ==========================================

app = Flask(__name__)

# CONFIGURACION GROQ

def obtener_clave():
    return (
        os.environ.get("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", "").strip()
        or os.environ.get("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", "").strip()
    )

MODELO_IA = "llama-3.1-8b-instant"

print(
    "JARVIZ119 - CLAVE DETECTADA:",
    bool(obtener_clave()),
    flush=True
)

# ==========================================
# INTERFAZ WEB
# ==========================================

HTML = r'''
<!DOCTYPE html>
<html lang="es">

<head>

<meta charset="UTF-8">
<meta name="viewport"
content="width=device-width, initial-scale=1">

<title>JARVIZ119</title>

<style>

*{
box-sizing:border-box;
}

body{
background:#f6f0f0;
font-family:Arial,sans-serif;
margin:0;
display:flex;
justify-content:center;
}

.phone{
background:white;
width:100%;
max-width:420px;
min-height:100vh;
padding:18px 16px;
display:flex;
flex-direction:column;
border-radius:25px;
}

.top{
display:flex;
justify-content:space-between;
align-items:center;
font-size:12px;
color:#777;
}

.top button{
background:white;
border:1px solid #ddd;
padding:6px 10px;
border-radius:20px;
cursor:pointer;
}

.avatar{
width:80px;
height:80px;
border-radius:50%;
object-fit:cover;
display:block;
margin:30px auto 12px;
border:2px solid black;
}

h1{
text-align:center;
font-size:27px;
margin:0;
color:#111;
}

.sub{
text-align:center;
font-size:14px;
color:#777;
line-height:1.5;
}

.pills{
display:flex;
flex-wrap:wrap;
justify-content:center;
gap:8px;
margin-top:15px;
}

.pill{
border:1px solid #ddd;
background:white;
padding:8px 12px;
border-radius:20px;
font-size:12px;
cursor:pointer;
}

.pill:hover{
background:#eee;
}

#chat{
flex:1;
overflow-y:auto;
margin:14px 0;
padding:12px;
background:#fafafa;
border-radius:15px;
font-size:14px;
line-height:1.6;
white-space:pre-wrap;
overflow-wrap:break-word;
min-height:160px;
max-height:360px;
}

.bar{
display:flex;
align-items:center;
gap:6px;
background:#f1f1f1;
border-radius:25px;
padding:7px;
}

.bar input{
flex:1;
min-width:0;
border:none;
background:transparent;
outline:none;
font-size:14px;
padding:10px;
}

.bar button{
border:none;
background:white;
padding:10px;
border-radius:20px;
cursor:pointer;
}

.btnEnviar{
background:#111!important;
color:white;
}

button:disabled{
opacity:.5;
cursor:not-allowed;
}

</style>

</head>

<body>

<div class="phone">

<div class="top">

<span id="horaTop"></span>

<span>
<span id="estadoVoz">Voz OFF</span>
<button onclick="toggleVoz()">Hablar</button>
</span>

</div>

<img
class="avatar"
src="/static/jarviz.png"
alt="JARVIZ">

<h1 id="titulo">
I am JARVIZ! How can I help you?
</h1>

<p class="sub">
Hola, soy JARVIZ119.
Tu asistente personal inteligente.
¿En qué puedo ayudarte?
</p>

<div class="pills">

<button class="pill" onclick="clima()">
Clima de mi ubicación >
</button>

<button class="pill"
onclick="abrir('https://www.youtube.com')">
YouTube >
</button>

<button class="pill"
onclick="abrir('https://mail.google.com')">
Gmail >
</button>

<button class="pill"
onclick="abrir('https://open.spotify.com')">
Spotify >
</button>

<button class="pill"
onclick="abrir('https://web.whatsapp.com')">
WhatsApp >
</button>

<button class="pill"
onclick="recomendar()">
Recomendaciones >
</button>

<button class="pill"
onclick="mostrarHora()">
Mi hora >
</button>

</div>

<div id="chat">JARVIZ: Hola, bienvenido. Estoy listo para ayudarte.</div>

<div class="bar">

<span>+</span>

<input
id="txt"
placeholder="Pregúntame algo..."
autocomplete="off">

<button onclick="escuchar()">
🎤
</button>

<button class="btnEnviar"
id="btnEnviar"
onclick="enviar()">
Enviar
</button>

</div>

</div>

<script>

// ==========================================
// MEMORIA LOCAL
// ==========================================

let vozActiva = false;

let nombre = localStorage.getItem(
'jarviz_nombre'
) || '';

let genero = localStorage.getItem(
'jarviz_genero'
) || '';

let edad = localStorage.getItem(
'jarviz_edad'
) || '';

let miUbicacion = null;

let enviando = false;

const chat = document.getElementById('chat');

const txt = document.getElementById('txt');

const btnEnviar = document.getElementById('btnEnviar');

// ==========================================
// CHAT
// ==========================================

function agregarMensaje(autor,mensaje){

chat.innerText +=
'\n\n'+autor+': '+mensaje;

chat.scrollTop = chat.scrollHeight;

}

// ==========================================
// HORA DEL USUARIO
// ==========================================

function saludoHora(){

let h = new Date().getHours();

if(h>=6 && h<12){
return 'Buenos días';
}

if(h>=12 && h<19){
return 'Buenas tardes';
}

return 'Buenas noches';

}

function actualizarHora(){

document.getElementById('horaTop').innerText =
saludoHora()+' - '+
new Date().toLocaleTimeString(
'es-MX',
{
hour:'2-digit',
minute:'2-digit'
}
);

}

actualizarHora();

setInterval(actualizarHora,60000);

// ==========================================
// SALUDO PERSONALIZADO
// ==========================================

function actualizarTitulo(){

if(nombre){

document.getElementById('titulo').innerText =
saludoHora()+', '+nombre+
'. Soy JARVIZ.';

}

}

actualizarTitulo();

// ==========================================
// UBICACION
// ==========================================

function obtenerUbicacion(){

if(!navigator.geolocation){
return;
}

navigator.geolocation.getCurrentPosition(

posicion=>{

miUbicacion={

lat:posicion.coords.latitude,
lon:posicion.coords.longitude

};

},

error=>{
console.log('Ubicacion no disponible:',error.code);
},

{
enableHighAccuracy:true,
timeout:10000
}

);

}

obtenerUbicacion();

// ==========================================
// ABRIR APLICACIONES
// ==========================================

function abrir(url){

window.open(
url,
'_blank',
'noopener,noreferrer'
);

}

// ==========================================
// RESPUESTAS POR VOZ
// ==========================================

function toggleVoz(){

vozActiva = !vozActiva;

document.getElementById('estadoVoz').innerText =
vozActiva ? 'Voz ON' : 'Voz OFF';

if(!vozActiva &&
'speechSynthesis' in window){

speechSynthesis.cancel();

}

}

function hablar(texto){

if(!vozActiva){
return;
}

if(!('speechSynthesis' in window)){
return;
}

speechSynthesis.cancel();

let voz =
new SpeechSynthesisUtterance(texto);

voz.lang='es-MX';

voz.rate=1;

speechSynthesis.speak(voz);

}

// ==========================================
// RECONOCIMIENTO DE VOZ
// ==========================================

function escuchar(){

const Reconocimiento =
window.SpeechRecognition ||
window.webkitSpeechRecognition;

if(!Reconocimiento){

alert(
'Tu navegador no permite reconocimiento de voz.'
);

return;

}

try{

let rec = new Reconocimiento();

rec.lang='es-MX';

rec.onresult = evento=>{

txt.value =
evento.results[0][0].transcript;

enviar();

};

rec.onerror = error=>{

console.error(
'Error de microfono:',
error.error
);

alert(
'No pude escucharte. Comprueba los permisos del micrófono.'
);

};

rec.start();

}catch(error){

console.error(error);

}

}

// ==========================================
// RECOMENDACIONES
// ==========================================

function recomendar(){

let mensaje =
'Puedes preguntarme sobre tecnología, programación, clima, música y muchas otras cosas. También puedo ayudarte a abrir tus aplicaciones.';

agregarMensaje('JARVIZ',mensaje);

hablar(mensaje);

}

// ==========================================
// HORA
// ==========================================

function mostrarHora(){

let mensaje =
'Son las '+
new Date().toLocaleTimeString('es-MX');

agregarMensaje('JARVIZ',mensaje);

hablar(mensaje);

}

// ==========================================
// CLIMA
// ==========================================

function clima(){

if(!miUbicacion){

agregarMensaje(
'JARVIZ',
'Necesito permiso para conocer tu ubicación.'
);

obtenerUbicacion();

return;

}

enviarTexto('Dame el clima de mi ubicación');

}

// ==========================================
// ENVIAR MENSAJE
// ==========================================

async function enviar(){

let mensaje = txt.value.trim();

if(!mensaje){
return;
}

await enviarTexto(mensaje);

}

async function enviarTexto(mensaje){

if(enviando){
return;
}

enviando=true;

btnEnviar.disabled=true;

agregarMensaje('Tú',mensaje);

txt.value='';

let respuesta='';

const controlador =
new AbortController();

const temporizador=setTimeout(
()=>controlador.abort(),
35000
);

try{

const solicitud=await fetch('/chat',{

method:'POST',

headers:{
'Content-Type':'application/json'
},

body:JSON.stringify({

msg:mensaje,

nombre:nombre,

genero:genero,

edad:edad,

lat:miUbicacion?
miUbicacion.lat:null,

lon:miUbicacion?
miUbicacion.lon:null

}),

signal:controlador.signal

});

if(!solicitud.ok){

throw new Error(
'Error HTTP '+solicitud.status
);

}

const datos=await solicitud.json();

respuesta=datos.resp ||
'No recibí una respuesta válida.';

if(datos.nombre){

nombre=datos.nombre;

localStorage.setItem(
'jarviz_nombre',
nombre
);

actualizarTitulo();

}

if(datos.genero){

genero=datos.genero;

localStorage.setItem(
'jarviz_genero',
genero
);

}

if(datos.edad){

edad=datos.edad;

localStorage.setItem(
'jarviz_edad',
edad
);

}

}catch(error){

console.error(
'ERROR JARVIZ:',
error
);

if(error.name==='AbortError'){

respuesta=
'La conexión tardó demasiado. Intenta nuevamente.';

}else{

respuesta=
'No pude comunicarme con el servidor de JARVIZ.';

}

}finally{

clearTimeout(temporizador);

enviando=false;

btnEnviar.disabled=false;

}

agregarMensaje(
'JARVIZ',
respuesta
);

hablar(respuesta);

}

txt.addEventListener(
'keydown',
evento=>{

if(evento.key==='Enter'){

enviar();

}

}
);

</script>

</body>
</html>
'''

# ==========================================
# RUTAS FLASK
# ==========================================

@app.route("/")
def inicio():
    return HTML


@app.route("/health")
def health():
    return jsonify({
        "status": "online",
        "service": "JARVIZ119"
    })


# ==========================================
# CHAT PRINCIPAL
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    mensaje_original = str(
        data.get("msg") or ""
    ).strip()

    mensaje = mensaje_original.lower()

    nombre = str(
        data.get("nombre") or ""
    )

    genero = str(
        data.get("genero") or ""
    )

    edad = str(
        data.get("edad") or ""
    )

    lat = data.get("lat")
    lon = data.get("lon")

    # RESPUESTA UNIFICADA

    def responder(texto):

        return jsonify({

            "resp": texto,
            "nombre": nombre,
            "genero": genero,
            "edad": edad

        })

    if not mensaje_original:

        return responder(
            "Escriba un mensaje para continuar."
        )

    # ======================================
    # MEMORIA PERSONAL
    # ======================================

    coincidencia = re.search(
        r"me llamo\s+([\wÁÉÍÓÚáéíóúñÑ]+)",
        mensaje_original,
        re.IGNORECASE
    )

    if coincidencia:

        nombre = coincidencia.group(1).capitalize()

    if "soy hombre" in mensaje:

        genero = "hombre"

    if "soy mujer" in mensaje:

        genero = "mujer"

    coincidencia_edad = re.search(
        r"tengo\s+(\d{1,3})\s+años?",
        mensaje,
        re.IGNORECASE
    )

    if coincidencia_edad:

        edad = coincidencia_edad.group(1)

    # ======================================
    # CLIMA
    # ======================================

    if "clima" in mensaje:

        if lat is None or lon is None:

            return responder(
                "Necesito su ubicación para consultar el clima."
            )

        try:

            lat = float(lat)
            lon = float(lon)

            if not (
                -90 <= lat <= 90
                and
                -180 <= lon <= 180
            ):
                raise ValueError(
                    "Coordenadas invalidas"
                )

            respuesta_clima = requests.get(

                "https://api.open-meteo.com/v1/forecast",

                params={

                    "latitude": lat,

                    "longitude": lon,

                    "current":
                    "temperature_2m,precipitation,weather_code",

                    "timezone": "auto"

                },

                timeout=10

            )

            respuesta_clima.raise_for_status()

            datos = respuesta_clima.json()

            actual = datos["current"]

            temperatura = actual["temperature_2m"]

            precipitacion = actual["precipitation"]

            if precipitacion > 0:

                aviso = (
                    "Actualmente se registran precipitaciones."
                )

            elif temperatura >= 28:

                aviso = (
                    "Hace calor. Recuerde mantenerse hidratado."
                )

            else:

                aviso = (
                    "La temperatura es moderada."
                )

            return responder(
                f"En su ubicación hay {temperatura} grados. {aviso}"
            )

        except Exception as error:

            print(
                "ERROR CLIMA:",
                type(error).__name__,
                str(error),
                flush=True
            )

            return responder(
                "No pude consultar el clima en este momento."
            )

    # ======================================
    # CONTEXTO PERSONAL
    # ======================================

    sistema = f"""
Eres JARVIZ119, un asistente personal inteligente.

Tu objetivo es ayudar al usuario de manera
clara, breve y respetuosa.

Informacion del usuario:

Nombre: {nombre or 'No registrado'}
Genero: {genero or 'No registrado'}
Edad: {edad or 'No registrada'}

Tus areas principales:

- Programacion
- Python
- SQL
- Bases de datos
- Redes
- Tecnologia
- Informacion general
- Recomendaciones

Responde en español.

Utiliza respuestas breves y organizadas.

Evita explicaciones demasiado largas
cuando no sean necesarias.

Si el usuario solicita explicaciones
paso a paso, proporcionaselas.

Si no sabes algo, dilo con honestidad.

No inventes datos.

Si el usuario pregunta por YouTube,
Gmail, Spotify o WhatsApp, puedes
indicar que utilice los botones.

No afirmes haber abierto aplicaciones
si realmente no lo has hecho.

Mantén un tono amable y natural.
"""

    # ======================================
    # CONEXION GROQ
    # ======================================

    clave = obtener_clave()

    if not clave:

        print(
            "ERROR JARVIZ: NO SE DETECTO GROQ_KEY",
            flush=True
        )

        print(
            "GROQ_KEY:",
            bool(os.environ.get("GROQ_KEY")),
            flush=True
        )

        print(
            "GROQ_API_KEY:",
            bool(os.environ.get("GROQ_API_KEY")),
            flush=True
        )

        return responder(
            "Mi conexión con la inteligencia artificial "
            "no está configurada. Revise las variables "
            "de entorno del servidor."
        )

    try:

        respuesta_api = requests.post(

            "https://api.groq.com/openai/v1/chat/completions",

            headers={

                "Authorization": "Bearer " + clave,

                "Content-Type": "application/json"

            },

            json={

                "model": MODELO_IA,

                "messages": [

                    {

                        "role": "system",

                        "content": sistema

                    },

                    {

                        "role": "user",

                        "content": mensaje_original

                    }

                ],

                "temperature": 0.7,

                "max_tokens": 500

            },

            timeout=30

        )

        # RESPUESTA CORRECTA

        if respuesta_api.status_code == 200:

            resultado = respuesta_api.json()

            respuesta = resultado[
                "choices"
            ][0]["message"]["content"]

            return responder(
                respuesta or "No recibí contenido de la IA."
            )

        # ERROR 401

        elif respuesta_api.status_code == 401:

            print(
                "ERROR GROQ: 401",
                flush=True
            )

            return responder(
                "Mi clave API fue rechazada por el servidor."
            )

        # ERROR 403

        elif respuesta_api.status_code == 403:

            print(
                "ERROR GROQ: 403",
                flush=True
            )

            return responder(
                "El servidor de inteligencia artificial "
                "ha rechazado el acceso."
            )

        # ERROR 429

        elif respuesta_api.status_code == 429:

            print(
                "ERROR GROQ: 429",
                flush=True
            )

            return responder(
                "He alcanzado temporalmente mi límite "
                "de solicitudes."
            )

        # OTROS ERRORES

        else:

            print(
                "ERROR GROQ:",
                respuesta_api.status_code,
                respuesta_api.text[:300],
                flush=True
            )

            return responder(
                "La inteligencia artificial no pudo "
                "procesar la solicitud."
            )

    # ======================================
    # ERRORES DE CONEXION
    # ======================================

    except requests.exceptions.Timeout:

        print(
            "ERROR GROQ: TIMEOUT",
            flush=True
        )

        return responder(
            "La inteligencia artificial está tardando "
            "demasiado en responder."
        )

    except requests.exceptions.ConnectionError:

        print(
            "ERROR GROQ: CONNECTION ERROR",
            flush=True
        )

        return responder(
            "No pude establecer conexión con "
            "el servidor de inteligencia artificial."
        )

    except Exception as error:

        print(
            "ERROR INTERNO JARVIZ:",
            type(error).__name__,
            str(error),
            flush=True
        )

        return responder(
            "He encontrado un problema interno "
            "al procesar su mensaje."
        )


# ==========================================
# ARRANQUE DEL SERVIDOR
# ==========================================

if __name__ == "__main__":

    puerto = int(
        os.environ.get("PORT", 10000)
    )

    app.run(
        host="0.0.0.0",
        port=puerto
    )
