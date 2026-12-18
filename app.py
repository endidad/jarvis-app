# ==========================================
# JARVIZ119 - APP V3
# CHAT + VOZ + REPRODUCTOR MUSICAL
# ==========================================

import tkinter as tk
import threading
import queue
import os

from tkinter import filedialog
from tkinter.scrolledtext import ScrolledText

from jarvis_core import preguntar_jarvis

import pygame


# ==========================================
# CONFIGURACION
# ==========================================

FONDO = "#0D1726"
PANEL = "#17263B"
VERDE = "#00E6A0"
BLANCO = "#FFFFFF"

cola = queue.Queue()

voz_activa = False
ocupado = False
microfono_ocupado = False
musica_cargada = False

pygame.mixer.init()


# ==========================================
# VENTANA
# ==========================================

ventana = tk.Tk()

ventana.title("JARVIZ119")
ventana.geometry("900x750")
ventana.minsize(520, 550)
ventana.configure(bg=FONDO)


# ==========================================
# TITULO
# ==========================================

titulo = tk.Label(
    ventana,
    text="JARVIZ119",
    font=("Arial", 25, "bold"),
    bg=FONDO,
    fg=VERDE
)

titulo.pack(pady=10)


estado = tk.Label(
    ventana,
    text="Sistema preparado",
    bg=FONDO,
    fg=VERDE
)

estado.pack()


# ==========================================
# USUARIO
# ==========================================

usuario_frame = tk.Frame(
    ventana,
    bg=FONDO
)

usuario_frame.pack(pady=8)


tk.Label(
    usuario_frame,
    text="Nombre:",
    bg=FONDO,
    fg=BLANCO
).pack(side=tk.LEFT)


nombre_usuario = tk.Entry(
    usuario_frame,
    width=25
)

nombre_usuario.insert(0, "Usuario")

nombre_usuario.pack(side=tk.LEFT, padx=8)


# ==========================================
# CHAT
# ==========================================

chat = ScrolledText(
    ventana,
    bg=PANEL,
    fg=BLANCO,
    font=("Consolas", 11),
    wrap=tk.WORD
)

chat.pack(
    fill=tk.BOTH,
    expand=True,
    padx=15,
    pady=10
)


def escribir(texto):

    chat.insert(
        tk.END,
        texto + "\n\n"
    )

    chat.see(tk.END)


# ==========================================
# RESPUESTAS POR VOZ
# ==========================================

def hablar(texto):

    try:

        import pyttsx3

        motor = pyttsx3.init()

        motor.setProperty("rate", 165)

        motor.say(texto)

        motor.runAndWait()
        motor.stop()

    except Exception as error:

        cola.put(("error_voz", str(error)))


# ==========================================
# RECONOCIMIENTO DE VOZ
# ==========================================

def escuchar():

    import speech_recognition as sr

    reconocedor = sr.Recognizer()

    with sr.Microphone() as fuente:

        audio = reconocedor.listen(
            fuente,
            timeout=5,
            phrase_time_limit=10
        )

    return reconocedor.recognize_google(
        audio,
        language="es-MX"
    )


# ==========================================
# CONSULTAR IA
# ==========================================

def procesar(mensaje):

    try:

        respuesta = preguntar_jarvis(mensaje)

        cola.put(("respuesta", str(respuesta)))

    except Exception as error:

        cola.put(("error", str(error)))


def enviar(mensaje=None):

    global ocupado

    if ocupado:
        return

    if mensaje is None:
        mensaje = entrada.get().strip()

    if not mensaje:
        return

    nombre = nombre_usuario.get().strip()

    if not nombre:
        nombre = "Usuario"

    entrada.delete(0, tk.END)

    escribir(nombre + ": " + mensaje)

    ocupado = True

    estado.config(
        text="Jarviz está procesando..."
    )

    threading.Thread(
        target=procesar,
        args=(mensaje,),
        daemon=True
    ).start()


# ==========================================
# MICROFONO
# ==========================================

def activar_microfono():

    global microfono_ocupado

    if microfono_ocupado or ocupado:
        return

    microfono_ocupado = True

    estado.config(text="Escuchando...")

    def tarea():

        try:

            mensaje = escuchar()

            cola.put(("escuchado", mensaje))

        except Exception as error:

            cola.put(("error_microfono", str(error)))

    threading.Thread(
        target=tarea,
        daemon=True
    ).start()


def cambiar_voz():

    global voz_activa

    voz_activa = not voz_activa

    if voz_activa:
        boton_voz.config(text="Voz activada")
    else:
        boton_voz.config(text="Voz desactivada")


# ==========================================
# PROCESAR RESULTADOS
# ==========================================

def revisar_cola():

    global ocupado
    global microfono_ocupado

    try:

        while True:

            tipo, contenido = cola.get_nowait()

            if tipo == "respuesta":

                escribir("JARVIZ:\n" + contenido)

                ocupado = False

                estado.config(text="Sistema preparado")

                if voz_activa:

                    threading.Thread(
                        target=hablar,
                        args=(contenido,),
                        daemon=True
                    ).start()

            elif tipo == "escuchado":

                microfono_ocupado = False

                estado.config(text="Voz reconocida")

                enviar(contenido)

            elif tipo == "error":

                ocupado = False

                escribir("ERROR:\n" + contenido)

                estado.config(text="Error detectado")

            elif tipo == "error_microfono":

                microfono_ocupado = False

                escribir("MICROFONO:\n" + contenido)

                estado.config(text="Sistema preparado")

            elif tipo == "error_voz":

                escribir("VOZ:\n" + contenido)

    except queue.Empty:
        pass

    ventana.after(100, revisar_cola)


# ==========================================
# ENTRADA DE TEXTO
# ==========================================

entrada = tk.Entry(
    ventana,
    font=("Arial", 12)
)

entrada.pack(
    fill=tk.X,
    padx=15,
    pady=8
)

entrada.bind(
    "<Return>",
    lambda evento: enviar()
)


# ==========================================
# BOTONES DEL CHAT
# ==========================================

botones = tk.Frame(
    ventana,
    bg=FONDO
)

botones.pack(pady=8)


tk.Button(
    botones,
    text="Enviar",
    command=enviar,
    width=14,
    bg=VERDE
).pack(side=tk.LEFT, padx=4)


tk.Button(
    botones,
    text="Escuchar",
    command=activar_microfono,
    width=14
).pack(side=tk.LEFT, padx=4)


boton_voz = tk.Button(
    botones,
    text="Voz desactivada",
    command=cambiar_voz,
    width=17
)

boton_voz.pack(side=tk.LEFT, padx=4)


# ==========================================
# REPRODUCTOR DE MUSICA
# ==========================================

def seleccionar_musica():

    global musica_cargada

    archivo = filedialog.askopenfilename(

        title="Seleccionar música",

        filetypes=[
            ("Archivos musicales", "*.mp3 *.wav *.ogg"),
            ("Todos los archivos", "*.*")
        ]
    )

    if not archivo:
        return

    try:

        pygame.mixer.music.load(archivo)

        musica_cargada = True

        nombre = os.path.basename(archivo)

        etiqueta_musica.config(
            text="Canción: " + nombre
        )

        estado.config(text="Música cargada")

    except Exception as error:

        musica_cargada = False

        escribir("Error de música: " + str(error))


def reproducir_musica():

    if not musica_cargada:

        escribir("Jarviz: Seleccione primero una canción.")
        return

    try:

        pygame.mixer.music.play()

        estado.config(text="Reproduciendo música")

    except Exception as error:

        escribir("Error de música: " + str(error))


def pausar_musica():

    if musica_cargada:

        pygame.mixer.music.pause()

        estado.config(text="Música pausada")


def continuar_musica():

    if musica_cargada:

        pygame.mixer.music.unpause()

        estado.config(text="Reproduciendo música")


def detener_musica():

    pygame.mixer.music.stop()

    estado.config(text="Música detenida")


# ==========================================
# PANEL MUSICAL
# ==========================================

panel_musica = tk.LabelFrame(
    ventana,
    text="REPRODUCTOR DE MUSICA",
    bg=FONDO,
    fg=VERDE,
    font=("Arial", 11, "bold")
)

panel_musica.pack(
    fill=tk.X,
    padx=15,
    pady=10
)


etiqueta_musica = tk.Label(
    panel_musica,
    text="Ninguna canción seleccionada",
    bg=FONDO,
    fg=BLANCO
)

etiqueta_musica.pack(pady=6)


controles = tk.Frame(
    panel_musica,
    bg=FONDO
)

controles.pack(pady=8)


controles_musica = [
    ("Elegir", seleccionar_musica),
    ("Play", reproducir_musica),
    ("Pausa", pausar_musica),
    ("Continuar", continuar_musica),
    ("Stop", detener_musica)
]

for texto, funcion in controles_musica:

    tk.Button(
        controles,
        text=texto,
        command=funcion,
        width=10
    ).pack(side=tk.LEFT, padx=3)


# ==========================================
# PLATAFORMAS
# ==========================================

panel_apps = tk.Frame(
    ventana,
    bg=FONDO
)

panel_apps.pack(pady=10)


plataformas = [
    ("YouTube", "abrir youtube"),
    ("Gmail", "abrir gmail"),
    ("WhatsApp", "abrir whatsapp")
]


for nombre, comando in plataformas:

    tk.Button(
        panel_apps,
        text=nombre,
        width=15,
        command=lambda c=comando: enviar(c)
    ).pack(side=tk.LEFT, padx=5)


# ==========================================
# CERRAR APLICACION
# ==========================================

def cerrar():

    pygame.mixer.music.stop()

    pygame.mixer.quit()

    ventana.destroy()


ventana.protocol("WM_DELETE_WINDOW", cerrar)


# ==========================================
# INICIAR
# ==========================================

escribir(
    "JARVIZ119:\n"
    "Bienvenido.\n"
    "Estoy preparado para ayudarle."
)

revisar_cola()

ventana.mainloop()
