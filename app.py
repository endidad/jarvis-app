from flask import Flask, request, jsonify
import requests
import os
import re
import logging

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("JARVIZ119")

# ==========================================
# CONFIGURACION DE INTELIGENCIA ARTIFICIAL
# ==========================================

MODELO_IA = "llama-3.1-8b-instant"

def obtener_clave():
    nombres = ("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", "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")

    for nombre in nombres:
        valor = os.environ.get(nombre, "").strip()

        if valor:
            return valor

    return None


def diagnosticar_clave():
    estado = {
        "GROQ_KEY": bool(os.environ.get("GROQ_KEY", "").strip()),
        "GROQ_API_KEY": bool(os.environ.get("GROQ_API_KEY", "").strip())
    }

    logger.info("DIAGNOSTICO JARVIZ: %s", estado)
    return estado


diagnosticar_clave()

# ==========================================
# INTERFAZ WEB
# ==========================================

HTML = r'''
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIZ119</title>

<style>
*{box-sizing:border-box}

body{
background:#f6f0f0;
font-family:Arial,sans-serif;
margin:0;
display:flex;
justify-content:center;
}

.phone{
background:#fff;
width:100%;
max-width:420px;
min-height:100vh;
padding:18px 16px 10px;
display:flex;
flex-direction:column;
border-radius:28px;
}

.top{
display:flex;
justify-content:space-between;
align-items:center;
font-size:12px;
color:#888;
}

.top button{
border:1px solid #ddd;
background:white;
border-radius:15px;
padding:5px 9px;
cursor:pointer;
}

.avatar{
width:80px;
height:80px;
border-radius:50%;
object-fit:cover;
margin:30px auto 12px;
display:block;
border:2px solid #000;
}

h1{
text-align:center;
font-size:28px;
margin:0;
color:#111;
}

.sub{
text-align:center;
color:#777;
font-size:14px;
line-height:1.5;
padding:0 18px;
}

.pills{
display:flex;
flex-wrap:wrap;
justify-content:center;
gap:8px;
margin-top:16px;
}

.pill{
border:1px solid #ddd;
background:#fff;
padding:8px 12px;
border-radius:20px;
font-size:12px;
cursor:pointer;
}

#chat{
flex:1;
overflow-y:auto;
margin:14px 0;
text-align:left;
font-size:14px;
line-height:1.6;
white-space:pre-wrap;
overflow-wrap:break-word;
color:#222;
min-height:160px;
max-height:340px;
padding:10px;
background:#fafafa;
border-radius:15px;
}

.bar{
display:flex;
align-items:center;
background:#f1f1f1;
border-radius:25px;
padding:6px 6px 6px 12px;
gap:6px;
}

.bar input{
flex:1;
min-width:0;
border:none;
background:transparent;
outline:none;
font-size:14px;
padding:10px 0;
}

.bar button{
border:none;
background:#fff;
padding:10px;
border-radius:20px;
font-size:13px;
cursor:pointer;
}

.btnEnviar{
background:#111!important;
color:#fff;
}

button:disabled{
opacity:.5;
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

<img class="avatar" src="/static/jarviz.png" alt="JARVIZ">

<h1 id="titulo">I am JARVIZ! How can I help you?</h1>

<p class="sub">
Hola, soy JARVIZ119, tu asistente personal.
¿Cómo te llamas? Estoy listo para ayudarte.
</p>

<div class="pills">

<button class="pill" onclick="clima()">
Clima de mi ubicación >
</button>

<button class="pill" onclick="abrir('https://www.youtube.com')">
YouTube >
</button>

<button class="pill" onclick="abrir('https://mail.google.com')">
Gmail >
</button>

<button class="pill" onclick="abrir('https://open.spotify.com')">
Spotify >
</button>

<button class="pill" onclick="abrir('https://web.whatsapp.com')">
WhatsApp >
</button>

<button class="pill" onclick="recomendar()">
Recomendaciones >
</button>

<button class="pill" onclick="mostrarHora()">
Mi hora >
</button>

</div>

<div id="chat">JARVIZ: Hola, bienvenido. Estoy listo para ayudarte.</div>

<div class="bar">

<span style="font-size:20px">+</span>

<input id="txt" placeholder="Pregúntame algo...">

<button onclick="escuchar()">🎤</button>

<button class="btnEnviar" id="btnEnviar" onclick="enviar()">
Enviar
</button>

</div>
</div>

<script>

let vozActiva = false;
let enviando = false;
let miUbicacion = null;

let nombre = localStorage.getItem('jarviz_nombre') || '';
let genero = localStorage.getItem('jarviz_genero') || '';
let edad = localStorage.getItem('jarviz_edad') || '';

const chat = document.getElementById('chat');
const txt = document.getElementById('txt');
const btnEnviar = document.getElementById('btnEnviar');

function agregarMensaje(autor, mensaje){
    chat.innerText += '\n\n' + autor + ': ' + mensaje;
    chat.scrollTop = chat.scrollHeight;
}

function saludoHora(){
    const hora = new Date().getHours();

    if(hora >= 6 && hora < 12) return 'Buenos días';
    if(hora >= 12 && hora < 19) return 'Buenas tardes';

    return 'Buenas noches';
}

function actualizarHora(){
    document.getElementById('horaTop').innerText =
        saludoHora() + ' - ' +
        new Date().toLocaleTimeString('es-MX', {
            hour:'2-digit',
            minute:'2-digit'
        });
}

actualizarHora();
setInterval(actualizarHora, 60000);

function actualizarTitulo(){
    if(nombre){
        document.getElementById('titulo').innerText =
            saludoHora() + ', ' + nombre + '. Soy JARVIZ.';
    }
}

actualizarTitulo();

function obtenerUbicacion(){
    if(!navigator.geolocation) return;

    navigator.geolocation.getCurrentPosition(
        posicion => {
            miUbicacion = {
                lat: posicion.coords.latitude,
                lon: posicion.coords.longitude
            };
        },
        error => {
            console.log('Ubicación no disponible:', error.code);
        },
        {
            enableHighAccuracy:true,
            timeout:10000
        }
    );
}

obtenerUbicacion();

function abrir(url){
    window.open(url, '_blank', 'noopener,noreferrer');
}

function toggleVoz(){
    vozActiva = !vozActiva;

    document.getElementById('estadoVoz').innerText =
        vozActiva ? 'Voz ON' : 'Voz OFF';

    if(!vozActiva && 'speechSynthesis' in window){
        speechSynthesis.cancel();
    }
}

function hablar(texto){
    if(!vozActiva) return;
    if(!('speechSynthesis' in window)) return;

    speechSynthesis.cancel();

    const voz = new SpeechSynthesisUtterance(texto);
    voz.lang = 'es-MX';
    voz.rate = 1;

    speechSynthesis.speak(voz);
}

function escuchar(){
    const Reconocimiento =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if(!Reconocimiento){
        alert('Este navegador no permite reconocimiento de voz.');
        return;
    }

    try{
        const rec = new Reconocimiento();
        rec.lang = 'es-MX';

        rec.onresult = evento => {
            txt.value = evento.results[0][0].transcript;
            enviar();
        };

        rec.onerror = () => {
            alert('No pude escucharte. Revisa el permiso del micrófono.');
        };

        rec.start();

    }catch(error){
        console.error(error);
    }
}

function recomendar(){
    const mensaje =
        'Puedes preguntarme sobre tecnología, Python, SQL, redes, clima y música. También puedes utilizar los botones para abrir aplicaciones.';

    agregarMensaje('JARVIZ', mensaje);
    hablar(mensaje);
}

function mostrarHora(){
    const mensaje = 'Son las ' +
        new Date().toLocaleTimeString('es-MX');

    agregarMensaje('JARVIZ', mensaje);
    hablar(mensaje);
}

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

async function enviar(){
    const mensaje = txt.value.trim();

    if(!mensaje) return;

    await enviarTexto(mensaje);
}

async function enviarTexto(mensaje){
    if(enviando) return;

    enviando = true;
    btnEnviar.disabled = true;

    agregarMensaje('Tú', mensaje);
    txt.value = '';

    let respuesta = '';

    const controlador = new AbortController();

    const temporizador = setTimeout(
        () => controlador.abort(),
        35000
    );

    try{
        const solicitud = await fetch('/chat', {
            method:'POST',

            headers:{
                'Content-Type':'application/json'
            },

            body:JSON.stringify({
                msg:mensaje,
                nombre:nombre,
                genero:genero,
                edad:edad,
                lat:miUbicacion ? miUbicacion.lat : null,
                lon:miUbicacion ? miUbicacion.lon : null
            }),

            signal:controlador.signal
        });

        if(!solicitud.ok){
            throw new Error('HTTP ' + solicitud.status);
        }

        const datos = await solicitud.json();

        respuesta = datos.resp || 'No recibí una respuesta válida.';

        if(datos.nombre){
            nombre = datos.nombre;
            localStorage.setItem('jarviz_nombre', nombre);
            actualizarTitulo();
        }

        if(datos.genero){
            genero = datos.genero;
            localStorage.setItem('jarviz_genero', genero);
        }

        if(datos.edad){
            edad = datos.edad;
            localStorage.setItem('jarviz_edad', edad);
        }

    }catch(error){
        console.error('ERROR JARVIZ:', error);

        respuesta = error.name === 'AbortError'
            ? 'La conexión tardó demasiado.'
            : 'No pude comunicarme con el servidor de JARVIZ.';

    }finally{
        clearTimeout(temporizador);
        enviando = false;
        btnEnviar.disabled = false;
    }

    agregarMensaje('JARVIZ', respuesta);
    hablar(respuesta);
}

txt.addEventListener('keydown', evento => {
    if(evento.key === 'Enter'){
        enviar();
    }
});

</script>
</body>
</html>
'''

# ==========================================
# PAGINA PRINCIPAL
# ==========================================

@app.route("/")
def inicio():
    return HTML


# ==========================================
# VERIFICACION DEL SERVIDOR
# ==========================================

@app.route("/health")
def health():
    return jsonify({
        "estado": "online",
        "asistente": "JARVIZ119"
    })


# ==========================================
# CHAT PRINCIPAL
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    mensaje_original = str(data.get("msg") or "").strip()
    mensaje = mensaje_original.lower()

    nombre = str(data.get("nombre") or "")
    genero = str(data.get("genero") or "")
    edad = str(data.get("edad") or "")

    lat = data.get("lat")
    lon = data.get("lon")

    def responder(texto):
        return jsonify({
            "resp": texto,
            "nombre": nombre,
            "genero": genero,
            "edad": edad
        })

    if not mensaje_original:
        return responder("Escriba un mensaje para continuar.")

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

            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError("Coordenadas inválidas")

            respuesta_clima = requests.get(
                "https://api.open-meteo.com/v1/forecast",

                params={
                    "latitude":lat,
                    "longitude":lon,
                    "current":"temperature_2m,precipitation,weather_code",
                    "timezone":"auto"
                },

                timeout=10
            )

            respuesta_clima.raise_for_status()

            datos = respuesta_clima.json()["current"]

            temperatura = datos["temperature_2m"]
            precipitacion = datos["precipitation"]

            if precipitacion > 0:
                aviso = "Se están registrando precipitaciones."

            elif temperatura >= 28:
                aviso = "Hace calor. Recuerde hidratarse."

            else:
                aviso = "La temperatura es moderada."

            return responder(
                f"En su ubicación hay {temperatura} grados. {aviso}"
            )

        except Exception as error:
            logger.error(
                "ERROR CLIMA: %s: %s",
                type(error).__name__,
                str(error)
            )

            return responder(
                "No pude consultar el clima en este momento."
            )

    # ======================================
    # CONTEXTO DE PERSONALIDAD
    # ======================================

    sistema = f"""
Eres JARVIZ119, un asistente personal inteligente.

Hablas español.

Trata al usuario con respeto y amabilidad.

Responde de manera breve, clara y organizada.

Nombre del usuario: {nombre or 'No registrado'}
Género: {genero or 'No registrado'}
Edad: {edad or 'No registrada'}

Ayudas con:
- Python
- SQL
- Redes
- Programación
- Tecnología
- Preguntas generales
- Recomendaciones

Si el usuario solicita pasos, explica paso a paso.

No inventes información.

No afirmes haber abierto aplicaciones.

Puedes indicar al usuario que utilice los botones
de YouTube, Gmail, Spotify y WhatsApp.
"""

    # ======================================
    # CONEXION CON GROQ
    # ======================================

    clave = obtener_clave()

    if not clave:

        diagnosticar_clave()

        logger.error(
            "JARVIZ119: No se encontró ninguna clave API."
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
                        "role":"system",
                        "content":sistema
                    },
                    {
                        "role":"user",
                        "content":mensaje_original
                    }
                ],

                "temperature":0.7,
                "max_tokens":500
            },

            timeout=30
        )

        if respuesta_api.status_code == 200:

            resultado = respuesta_api.json()

            texto = resultado["choices"][0]["message"]["content"]

            return responder(
                texto or "No recibí contenido de la IA."
            )

        elif respuesta_api.status_code == 401:

            logger.error("ERROR GROQ: 401")

            return responder(
                "Mi clave API fue rechazada por Groq."
            )

        elif respuesta_api.status_code == 403:

            logger.error("ERROR GROQ: 403")

            return responder(
                "Groq ha rechazado el acceso."
            )

        elif respuesta_api.status_code == 429:

            logger.error("ERROR GROQ: 429")

            return responder(
                "He alcanzado temporalmente mi límite de solicitudes."
            )

        else:

            logger.error(
                "ERROR GROQ: HTTP %s",
                respuesta_api.status_code
            )

            return responder(
                "La inteligencia artificial no pudo procesar la solicitud."
            )

    except requests.exceptions.Timeout:

        logger.error("ERROR GROQ: TIMEOUT")

        return responder(
            "La inteligencia artificial está tardando demasiado."
        )

    except requests.exceptions.ConnectionError:

        logger.error("ERROR GROQ: CONNECTION ERROR")

        return responder(
            "No pude establecer conexión con el servidor de IA."
        )

    except Exception as error:

        logger.error(
            "ERROR INTERNO JARVIZ: %s: %s",
            type(error).__name__,
            str(error)
        )

        return responder(
            "He encontrado un problema interno al procesar su mensaje."
        )


# ==========================================
# ARRANQUE DEL SERVIDOR
# ==========================================

if __name__ == "__main__":

    puerto = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=puerto
    )
