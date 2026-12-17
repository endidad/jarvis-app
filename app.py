from flask import Flask, request, jsonify
import requests
import os
import re

# ==========================================
# INICIO DE JARVIZ119
# ==========================================

app = Flask(__name__)

GROQ_KEY = (
    os.environ.get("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")
    or os.environ.get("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")
    or ""
).strip()
print("DIAGNOSTICO GROQ:", {
    "GROQ_KEY": bool(os.environ.get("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")),
    "GROQ_API_KEY": bool(os.environ.get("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"))
}, flush=True)
MODELO_IA = "llama-3.1-8b-instant"

# ==========================================
# INTERFAZ DE JARVIZ
# ==========================================

HTML = '''
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JARVIZ</title>

<style>
*{box-sizing:border-box}

body{
background:#f6f0f0;
font-family:Arial;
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
font-size:12px;
color:#888;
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

p.sub{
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
max-height:340px;
min-height:150px;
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
min-width:38px;
height:38px;
border-radius:50%;
font-size:12px;
cursor:pointer;
}

.btnVoz{
background:#111!important;
color:#fff;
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
Hola, soy JARVIZ. ¿Cómo te llamas?
Estoy aquí para ayudarte.
</p>

<div class="pills">

<button class="pill" onclick="clima()">Clima de mi ubicacion ></button>

<button class="pill" onclick="abrir('https://www.youtube.com')">YouTube ></button>

<button class="pill" onclick="abrir('https://mail.google.com')">Gmail ></button>

<button class="pill" onclick="abrir('https://open.spotify.com')">Spotify ></button>

<button class="pill" onclick="abrir('https://web.whatsapp.com')">WhatsApp ></button>

<button class="pill" onclick="recomendar()">Recomendaciones ></button>

<button class="pill" onclick="mostrarHora()">Mi hora ></button>

</div>

<div id="chat">JARVIZ: Hola, bienvenido. ¿En qué puedo ayudarte hoy?</div>

<div class="bar">

<span style="font-size:20px">+</span>

<input id="txt" placeholder="Preguntame algo...">

<button onclick="escuchar()">Micro</button>

<button class="btnVoz" onclick="enviar()">Enviar</button>

</div>
</div>

<script>

let vozActiva = false;

let nombre = localStorage.getItem('jarviz_nombre') || '';
let genero = localStorage.getItem('jarviz_genero') || '';
let edad = localStorage.getItem('jarviz_edad') || '';

let miUbicacion = null;
let enviando = false;

const chat = document.getElementById('chat');
const entrada = document.getElementById('txt');

function agregarMensaje(autor, texto){

chat.innerText += '\\n\\n' + autor + ': ' + texto;

chat.scrollTop = chat.scrollHeight;

}

function saludoHora(){

let h = new Date().getHours();

if(h >= 6 && h < 12) return 'Buenos dias';

if(h >= 12 && h < 19) return 'Buenas tardes';

return 'Buenas noches';

}

function actualizarHora(){

document.getElementById('horaTop').innerText =
saludoHora() + ' - ' +
new Date().toLocaleTimeString([],{
hour:'2-digit',
minute:'2-digit'
});

}

actualizarHora();

setInterval(actualizarHora,60000);

function actualizarTitulo(){

if(nombre){

document.getElementById('titulo').innerText =
saludoHora()+', '+nombre+'. Soy JARVIZ.';

}

}

actualizarTitulo();

function obtenerUbicacion(){

if(!navigator.geolocation){
return;
}

navigator.geolocation.getCurrentPosition(

p => {

miUbicacion = {
lat:p.coords.latitude,
lon:p.coords.longitude
};

},

() => {},

{enableHighAccuracy:true,timeout:10000}

);

}

obtenerUbicacion();

function abrir(url){

window.open(url,'_blank','noopener,noreferrer');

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

let voz = new SpeechSynthesisUtterance(texto);

voz.lang = 'es-MX';
voz.rate = 1;

speechSynthesis.speak(voz);

}

function escuchar(){

const Reconocimiento =
window.SpeechRecognition ||
window.webkitSpeechRecognition;

if(!Reconocimiento){

alert('Tu navegador no soporta reconocimiento de voz.');

return;

}

try{

let rec = new Reconocimiento();

rec.lang = 'es-MX';

rec.onresult = e => {

entrada.value = e.results[0][0].transcript;

enviar();

};

rec.onerror = () => {

alert('No pude escucharte. Revisa los permisos del microfono.');

};

rec.start();

}catch(error){

alert('No pude activar el microfono.');

}

}

function recomendar(){

let texto =
'Te recomiendo consultar el clima, escuchar musica, abrir YouTube, revisar Gmail o preguntarme sobre tecnologia.';

agregarMensaje('JARVIZ',texto);

hablar(texto);

}

function mostrarHora(){

let texto =
'Son las '+new Date().toLocaleTimeString('es-MX');

agregarMensaje('JARVIZ',texto);

hablar(texto);

}

function clima(){

if(!miUbicacion){

agregarMensaje(
'JARVIZ',
'Necesito permiso para conocer tu ubicacion. Activa la ubicacion y vuelve a intentarlo.'
);

obtenerUbicacion();

return;

}

enviarTexto('Dame el clima de mi ubicacion');

}

async function enviar(){

let mensaje = entrada.value.trim();

if(!mensaje) return;

await enviarTexto(mensaje);

}

async function enviarTexto(mensaje){

if(enviando) return;

enviando = true;

agregarMensaje('Tu',mensaje);

entrada.value = '';

let respuesta = '';

const controlador = new AbortController();

const temporizador = setTimeout(
()=>controlador.abort(),
35000
);

try{

const r = await fetch('/chat',{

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

if(!r.ok){

throw new Error('HTTP '+r.status);

}

const datos = await r.json();

respuesta = datos.resp || 'No recibi una respuesta valida.';

if(datos.nombre){

nombre = datos.nombre;

localStorage.setItem('jarviz_nombre',nombre);

actualizarTitulo();

}

if(datos.genero){

genero = datos.genero;

localStorage.setItem('jarviz_genero',genero);

}

if(datos.edad){

edad = datos.edad;

localStorage.setItem('jarviz_edad',edad);

}

}catch(error){

console.error('ERROR JARVIZ:',error);

if(error.name === 'AbortError'){

respuesta = 'La conexion tardo demasiado. Intenta nuevamente.';

}else{

respuesta = 'No pude comunicarme con el servidor de JARVIZ.';

}

}finally{

clearTimeout(temporizador);

enviando = false;

}

agregarMensaje('JARVIZ',respuesta);

hablar(respuesta);

}

entrada.addEventListener('keydown',e=>{

if(e.key === 'Enter') enviar();

});

</script>

</body>
</html>
'''

# ==========================================
# PAGINA PRINCIPAL
# ==========================================

@app.route('/')
def inicio():

    return HTML


# ==========================================
# COMUNICACION CON JARVIZ
# ==========================================

@app.route('/chat',methods=['POST'])
def chat():

    data = request.get_json(silent=True) or {}

    msg_original = str(data.get('msg') or '').strip()

    msg = msg_original.lower()

    nombre = str(data.get('nombre') or '')
    genero = str(data.get('genero') or '')
    edad = str(data.get('edad') or '')

    lat = data.get('lat')
    lon = data.get('lon')

    def responder(texto):

        return jsonify({
            'resp':texto,
            'nombre':nombre,
            'genero':genero,
            'edad':edad
        })

    if not msg_original:

        return responder('Escriba un mensaje para continuar.')

    # ======================================
    # MEMORIA DEL USUARIO
    # ======================================

    coincidencia = re.search(
        r'me llamo\\s+([\\wÁÉÍÓÚáéíóúñÑ]+)',
        msg_original,
        re.IGNORECASE
    )

    if coincidencia:

        nombre = coincidencia.group(1).capitalize()

    if 'soy hombre' in msg or 'soy masculino' in msg:

        genero = 'hombre'

    if 'soy mujer' in msg or 'soy femenina' in msg:

        genero = 'mujer'

    coincidencia_edad = re.search(
        r'tengo\\s+(\\d{1,3})\\s+años?',
        msg,
        re.IGNORECASE
    )

    if coincidencia_edad:

        edad = coincidencia_edad.group(1)

    # ======================================
    # CLIMA
    # ======================================

    if 'clima' in msg:

        if lat is None or lon is None:

            return responder(
                'Necesito permiso para utilizar su ubicacion.'
            )

        try:

            lat = float(lat)
            lon = float(lon)

            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError('Coordenadas invalidas')

            r = requests.get(

                'https://api.open-meteo.com/v1/forecast',

                params={

                    'latitude':lat,
                    'longitude':lon,

                    'current':'temperature_2m,precipitation,weather_code',

                    'timezone':'auto'

                },

                timeout=10

            )

            r.raise_for_status()

            datos = r.json()['current']

            temperatura = datos['temperature_2m']

            lluvia = datos['precipitation']

            if lluvia > 0:

                aviso = 'Actualmente se registran precipitaciones. Lleve paraguas.'

            elif temperatura >= 28:

                aviso = 'Hace calor. Recuerde hidratarse.'

            else:

                aviso = 'La temperatura es moderada.'

            return responder(
                f'La temperatura actual es de {temperatura} grados. {aviso}'
            )

        except Exception as e:

            print('ERROR CLIMA:',type(e).__name__,str(e),flush=True)

            return responder(
                'No pude consultar el clima en este momento.'
            )

    # ======================================
    # SISTEMA DE INTELIGENCIA ARTIFICIAL
    # ======================================

    sistema = f"""
Eres JARVIZ119, un asistente personal inteligente.

Tu usuario se llama: {nombre or 'usuario'}.

Genero registrado: {genero or 'no especificado'}.
Edad registrada: {edad or 'no especificada'}.

Habla con respeto.

Responde de manera clara, breve y organizada.

Ayuda con:
- Tecnologia
- Programacion
- Python
- SQL
- Redes
- Preguntas generales
- Recomendaciones

Si el usuario pregunta por aplicaciones como
YouTube, Gmail, WhatsApp o Spotify,
explica que puede abrirlas utilizando los botones.

No afirmes haber realizado acciones que no has realizado.

Si desconoces una respuesta, dilo con honestidad.

No inventes datos.

No repitas saludos innecesariamente.
"""

    # ======================================
    # CONEXION CON GROQ
    # ======================================

    if not GROQ_KEY:

        print(
            'ERROR JARVIZ: GROQ_KEY no configurada',
            flush=True
        )

        return responder(
            'Mi conexion con la inteligencia artificial no esta configurada.'
        )

    try:

        r = requests.post(

            'https://api.groq.com/openai/v1/chat/completions',

            headers={

                'Authorization':'Bearer '+GROQ_KEY,

                'Content-Type':'application/json'

            },

            json={

                'model':MODELO_IA,

                'messages':[

                    {
                        'role':'system',
                        'content':sistema
                    },

                    {
                        'role':'user',
                        'content':msg_original
                    }

                ],

                'temperature':0.7,

                'max_tokens':500

            },

            timeout=30

        )

        # RESPUESTA CORRECTA

        if r.status_code == 200:

            resultado = r.json()

            respuesta = resultado['choices'][0]['message']['content']

            return responder(respuesta)

        # ERROR DE AUTENTICACION

        elif r.status_code == 401:

            print('ERROR GROQ: 401',flush=True)

            return responder(
                'Mi clave de inteligencia artificial no es valida.'
            )

        # LIMITE DE SOLICITUDES

        elif r.status_code == 429:

            print('ERROR GROQ: 429',flush=True)

            return responder(
                'He alcanzado temporalmente mi limite de solicitudes.'
            )

        # OTROS ERRORES

        else:

            print(
                'ERROR GROQ:',
                r.status_code,
                flush=True
            )

            return responder(
                'No he podido comunicarme con mi inteligencia artificial.'
            )

    except requests.exceptions.Timeout:

        print(
            'ERROR GROQ: Tiempo de espera agotado',
            flush=True
        )

        return responder(
            'La inteligencia artificial esta tardando demasiado en responder.'
        )

    except requests.exceptions.ConnectionError:

        print(
            'ERROR GROQ: Conexion fallida',
            flush=True
        )

        return responder(
            'No he podido establecer conexion con el servidor de inteligencia artificial.'
        )

    except Exception as e:

        print(
            'ERROR INTERNO JARVIZ:',
            type(e).__name__,
            str(e),
            flush=True
        )

        return responder(
            'He tenido un problema interno al procesar su solicitud.'
        )


# ==========================================
# INICIO DEL SERVIDOR
# ==========================================

if __name__ == '__main__':

    puerto = int(os.environ.get('PORT',10000))

    app.run(
        host='0.0.0.0',
        port=puerto
    )
