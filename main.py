"""
MEMENTO SOMNIUM
Prototipo tipo Clue psicológico hecho con Python + Tkinter.

Descripción:
    El jugador es un paciente internado en un psiquiátrico. Dentro de su mente,
    debe identificar el origen de su trauma antes de quedarse sin lucidez.

Regla principal:
    - El juego elige aleatoriamente 1 de 5 casos.
    - Cada caso tiene culpable, lugar mental y objeto simbólico.
    - El jugador tiene 7 acciones de lucidez antes del colapso.
    - Cada investigación consume 1 acción.
    - Después de gastar 5 acciones, se desbloquea la opción de pistas.
    - Al llegar a 0%, entra al Punto de Ruptura y debe acusar.

Carpetas de imágenes:
    assets/lugares_mentales/
    assets/personajes/
    assets/objetos/
    assets/musica/

Nota:
    Si no agregas imágenes, el juego funciona con recuadros de marcador.
    Para usar PNG simples no necesitas instalar librerías extra.
    Para JPG, redimensionado avanzado o quitar fondo blanco de personajes/objetos, instala Pillow:
        pip install pillow

    Para reproducir música opcional, instala pygame:
        pip install pygame
"""

import os
import random
import tkinter as tk
from tkinter import ttk, messagebox

# Pillow es opcional. El programa funciona sin Pillow usando PNG con Tkinter.
try:
    from PIL import Image, ImageTk, ImageOps
    PIL_DISPONIBLE = True
except Exception:
    PIL_DISPONIBLE = False

# pygame es opcional. Si no está instalado o no hay audios, el juego funciona igual.
try:
    import pygame
    PYGAME_DISPONIBLE = True
except Exception:
    pygame = None
    PYGAME_DISPONIBLE = False

MAX_ACCIONES = 7
ACCIONES_PARA_DESBLOQUEAR_PISTAS = 5


# ============================================================
# DATOS DEL JUEGO
# ============================================================

PERSONAJES = {
    "arturo_valdes": {
        "nombre": "Arturo Valdés",
        "profesion": "Padre / exmilitar retirado",
        "descripcion": (
            "Una figura rígida y autoritaria. Su voz parece seguir dando órdenes "
            "incluso dentro de tus recuerdos. Representa miedo, exigencia y violencia emocional."
        ),
    },
    "mateo_rios": {
        "nombre": "Mateo Ríos",
        "profesion": "Mejor amigo / estudiante de ingeniería",
        "descripcion": (
            "Tu amigo de la infancia. Su presencia aparece partida entre risas antiguas "
            "y el ruido metálico de un accidente que no logras recordar por completo."
        ),
    },
    "clara_veyra": {
        "nombre": "Dra. Clara Veyra",
        "profesion": "Psiquiatra del pabellón 3",
        "descripcion": (
            "La doctora que conoce tu expediente. Sus palabras suenan tranquilas, "
            "pero detrás de cada pregunta parece esconderse una verdad que no quiere entregarte."
        ),
    },
    "lucia_valdes": {
        "nombre": "Lucía Valdés",
        "profesion": "Hermana menor / artista",
        "descripcion": (
            "Tu hermana menor. En tus recuerdos aparece rodeada de dibujos, ceniza "
            "y una inocencia que parece haber sido arrancada de golpe."
        ),
    },
    "elisa_moreno": {
        "nombre": "Elisa Moreno",
        "profesion": "Novia / violinista",
        "descripcion": (
            "Tu antigua pareja. Su recuerdo es cálido y doloroso al mismo tiempo. "
            "Cada vez que escuchas su nombre, algo en tu pecho se rompe otra vez."
        ),
    },
}

LUGARES = {
    "casa_infancia": {
        "nombre": "La Casa de la Infancia",
        "descripcion": (
            "Una casa que debería sentirse familiar, pero sus pasillos son demasiado largos. "
            "Las paredes tienen grietas con forma de nombres que ya no puedes pronunciar."
        ),
    },
    "cuarto_blanco": {
        "nombre": "El Cuarto Blanco",
        "descripcion": (
            "La versión mental del hospital psiquiátrico. Todo es blanco, demasiado limpio, "
            "demasiado silencioso. La cama del paciente aparece al centro, como un altar clínico."
        ),
    },
    "carretera_mojada": {
        "nombre": "La Carretera Mojada",
        "descripcion": (
            "Un camino oscuro bajo una lluvia que no cae del cielo, sino de tus propios recuerdos. "
            "A lo lejos, unas luces se deforman como ojos abiertos."
        ),
    },
    "comedor_familiar": {
        "nombre": "El Comedor Familiar",
        "descripcion": (
            "Una mesa servida para cinco personas. Nadie come. Nadie respira. "
            "El sonido de los cubiertos parece más fuerte que cualquier grito."
        ),
    },
    "jardin_quemado": {
        "nombre": "El Jardín Quemado",
        "descripcion": (
            "Lo que alguna vez fue un jardín ahora está cubierto por ceniza. "
            "Entre las flores negras hay juguetes, dibujos y fotografías irreconocibles."
        ),
    },
}

OBJETOS = {
    "reloj_detenido": {
        "nombre": "Reloj detenido",
        "descripcion": (
            "Un reloj que marca siempre la misma hora. No avanza, no retrocede. "
            "Solo insiste en recordarte el instante exacto en que algo terminó."
        ),
    },
    "carta_rota": {
        "nombre": "Carta rota",
        "descripcion": (
            "Una carta partida en varios fragmentos. Algunas palabras siguen legibles: "
            "'perdón', 'no pude', 'recuerda'."
        ),
    },
    "frasco_pastillas": {
        "nombre": "Frasco de pastillas",
        "descripcion": (
            "Un frasco sin etiqueta. Al agitarlo, las pastillas no suenan como medicina, "
            "sino como dientes golpeando vidrio."
        ),
    },
    "cuchillo_cocina": {
        "nombre": "Cuchillo de cocina",
        "descripcion": (
            "No parece afilado, pero cada reflejo en su hoja muestra una discusión distinta. "
            "Es menos arma que amenaza."
        ),
    },
    "fotografia_quemada": {
        "nombre": "Fotografía quemada",
        "descripcion": (
            "Una fotografía familiar quemada por los bordes. El fuego consumió justo los rostros "
            "que tu mente se niega a reconocer."
        ),
    },
}

# Cada caso es una historia/final diferente. El random elige uno al iniciar.
CASOS = [
    {
        "id": "caso_arturo",
        "titulo": "El mandato del padre",
        "culpable": "arturo_valdes",
        "lugar": "comedor_familiar",
        "objeto": "cuchillo_cocina",
        "introduccion": (
            "La memoria central se oculta detrás de una mesa familiar. "
            "Hay una silla vacía, un plato intacto y una voz masculina que exige silencio."
        ),
        "pistas": {
            "culpable": (
                "Arturo no te mira como un padre. Te mira como un juez. "
                "Cada palabra suya cae como una orden antigua: 'No llores. No falles. No hables'. "
                "Tu pulso se acelera. Este recuerdo lo reconoce."
            ),
            "lugar": (
                "En el comedor, todos los platos están servidos, pero nadie se atreve a tocar la comida. "
                "El lugar conserva la presión de una cena que terminó antes de empezar. "
                "Aquí el trauma tiene raíces."
            ),
            "objeto": (
                "El cuchillo no está manchado, pero la mesa tiembla cuando lo observas. "
                "No recuerdas una herida; recuerdas la amenaza de que pudiera ocurrir."
            ),
        },
        "final_correcto": (
            "Acusas a Arturo Valdés, en el Comedor Familiar, usando el Cuchillo de cocina como símbolo del trauma.\n\n"
            "La mesa se parte en dos. Por primera vez, la voz de tu padre deja de sonar como una orden "
            "y se convierte en un eco lejano. Comprendes que aquella noche no te mató el metal, sino el miedo: "
            "la certeza de que tu propia casa podía convertirse en una prisión.\n\n"
            "Despiertas en el hospital con lágrimas secas en el rostro. Sigues roto, pero ahora sabes de dónde viene la grieta."
        ),
        "final_incorrecto": (
            "Elegiste mal. El comedor se llena de sillas vacías y una voz repite que siempre fallas.\n\n"
            "El verdadero origen era Arturo Valdés, en el Comedor Familiar, con el Cuchillo de cocina como símbolo. "
            "Al no reconocerlo, el recuerdo toma el control. Tu cuerpo convulsiona en la cama del hospital mientras tu mente "
            "permanece sentada para siempre en aquella cena interminable."
        ),
    },
    {
        "id": "caso_elisa",
        "titulo": "La promesa rota",
        "culpable": "elisa_moreno",
        "lugar": "casa_infancia",
        "objeto": "carta_rota",
        "introduccion": (
            "La casa de tu infancia respira como si estuviera viva. En una habitación cerrada, "
            "una melodía de violín se mezcla con una carta que nunca terminaste de leer."
        ),
        "pistas": {
            "culpable": (
                "Elisa pronuncia tu nombre con ternura, pero su voz tiene grietas. "
                "Dice que intentó salvarte, aunque cada recuerdo cerca de ella termina en abandono. "
                "Tu mente no la odia; le teme a lo que significó perderla."
            ),
            "lugar": (
                "La Casa de la Infancia abre una puerta que antes no existía. Dentro, hay una melodía suave "
                "y una sensación de despedida. Este lugar no guarda infancia: guarda una promesa enterrada."
            ),
            "objeto": (
                "La carta rota vibra entre tus dedos. Logras leer una frase: 'No puedo seguir dentro de tu dolor'. "
                "La tinta se corre como si alguien hubiera llorado sobre ella."
            ),
        },
        "final_correcto": (
            "Acusas a Elisa Moreno, en la Casa de la Infancia, usando la Carta rota como símbolo del trauma.\n\n"
            "La casa deja de deformarse. Recuerdas la carta completa: Elisa no te destruyó por crueldad, "
            "pero su partida fue el último hilo que sostenía tu identidad. Al irse, no te quitó la vida; "
            "te dejó solo frente a todos los recuerdos que habías evitado.\n\n"
            "Despiertas temblando. Aún duele, pero el dolor ya tiene nombre. Y lo que tiene nombre puede enfrentarse."
        ),
        "final_incorrecto": (
            "Elegiste mal. La casa cierra todas sus puertas al mismo tiempo y la música se convierte en un chillido.\n\n"
            "El verdadero origen era Elisa Moreno, en la Casa de la Infancia, con la Carta rota como símbolo. "
            "Al negar esa despedida, tu mente se queda atrapada repitiendo la misma frase incompleta. "
            "Tu cuerpo sobrevive, pero tú ya no vuelves del recuerdo."
        ),
    },
    {
        "id": "caso_mateo",
        "titulo": "La hora del accidente",
        "culpable": "mateo_rios",
        "lugar": "carretera_mojada",
        "objeto": "reloj_detenido",
        "introduccion": (
            "Escuchas lluvia, frenos y una risa que se corta demasiado rápido. "
            "La carretera aparece cada vez que cierras los ojos. Algo quedó detenido ahí."
        ),
        "pistas": {
            "culpable": (
                "Mateo sonríe como antes, pero su silueta aparece rodeada de cristales rotos. "
                "Te pregunta si recuerdas quién iba al volante. No responde cuando le preguntas por qué no volvió."
            ),
            "lugar": (
                "La Carretera Mojada huele a gasolina y lluvia fría. Las líneas del pavimento se retuercen "
                "hasta formar una hora: 3:17. Este sitio no es un recuerdo cualquiera. Es el impacto."
            ),
            "objeto": (
                "El reloj detenido marca las 3:17. Al tocarlo, escuchas un golpe seco y una respiración que se apaga. "
                "Tu mente ha congelado este minuto para no mirar lo que ocurrió después."
            ),
        },
        "final_correcto": (
            "Acusas a Mateo Ríos, en la Carretera Mojada, usando el Reloj detenido como símbolo del trauma.\n\n"
            "La lluvia se detiene en el aire. Recuerdas el accidente: Mateo fue el centro de la culpa que tu mente no soportó. "
            "Tal vez no fue un asesino en el sentido literal; fue la pérdida que partió tu historia en dos. "
            "El reloj avanza por primera vez.\n\n"
            "Despiertas con el sonido de un monitor cardíaco. Cada pitido confirma que sigues aquí. Y esta vez, también está tu memoria."
        ),
        "final_incorrecto": (
            "Elegiste mal. La carretera se alarga hasta no tener final y los faros se acercan una y otra vez.\n\n"
            "El verdadero origen era Mateo Ríos, en la Carretera Mojada, con el Reloj detenido como símbolo. "
            "Al fallar, quedas atrapado en el segundo antes del impacto. Tu cuerpo convulsiona; tu mente nunca deja de chocar."
        ),
    },
    {
        "id": "caso_clara",
        "titulo": "El tratamiento del olvido",
        "culpable": "clara_veyra",
        "lugar": "cuarto_blanco",
        "objeto": "frasco_pastillas",
        "introduccion": (
            "Alguien llamó descanso al vacío y tratamiento al silencio. Te enseñaron que olvidar era respirar, "
            "pero cada recuerdo borrado dejó una marca que no supiste nombrar. "
            "Cuando tu mente dejó de pertenecerte, incluso la calma empezó a tener barrotes.\n\n"
            "“Oblivio non semper sanat”\n"
            "(El olvido no siempre sana)"

        ),
        "pistas": {
            "culpable": (
                "La Dra. Veyra habla con calma quirúrgica. Dice que olvidar también puede ser una forma de salvarse. "
                "Pero cuando sonríe, las paredes del cuarto se cierran un poco más."
            ),
            "lugar": (
                "El Cuarto Blanco no tiene ventanas, pero detrás de las paredes se escuchan expedientes abriéndose. "
                "Tu nombre aparece escrito una y otra vez. Aquí alguien decidió qué partes de ti debían sobrevivir."
            ),
            "objeto": (
                "El frasco de pastillas está vacío y aun así pesa demasiado. En la etiqueta aparece una palabra tachada: 'memoria'. "
                "No sabes si te medicaron para curarte o para mantenerte dormido."
            ),
        },
        "final_correcto": (
            "Acusas a la Dra. Clara Veyra, en el Cuarto Blanco, usando el Frasco de pastillas como símbolo del trauma.\n\n"
            "El vidrio entre tú y la doctora se rompe. Comprendes que ella no creó todos tus dolores, "
            "pero sí manipuló el modo en que los recordabas. Bajo la promesa de tratamiento, convirtió tu mente en una habitación cerrada.\n\n"
            "Despiertas y por primera vez dudas de la versión oficial. La verdad duele, pero el silencio dolía más."
        ),
        "final_incorrecto": (
            "Elegiste mal. El Cuarto Blanco se expande hasta borrar todos los colores.\n\n"
            "El verdadero origen era la Dra. Clara Veyra, en el Cuarto Blanco, con el Frasco de pastillas como símbolo. "
            "Al no identificarla, aceptas otra dosis dentro del recuerdo. Tu cuerpo respira; tu mente queda sedada para siempre."
        ),
    },
    {
        "id": "caso_lucia",
        "titulo": "La niña entre cenizas",
        "culpable": "lucia_valdes",
        "lugar": "jardin_quemado",
        "objeto": "fotografia_quemada",
        "introduccion": (
            "Hay ceniza donde antes hubo color. Algo pequeño te llama sin boca, sin rostro, sin rencor. "
            "Solo espera que recuerdes.\n\n"
            "“Adhuc fletus eius audis”\n"
            "(Aún escuchas sus llantos)"
        ),
        "pistas": {
            "culpable": (
                "Lucía sostiene un dibujo donde apareces tú, pero tu rostro está borrado. "
                "No parece acusarte; parece pedirte que recuerdes lo que pasó cuando dejaste de mirar."
            ),
            "lugar": (
                "El Jardín Quemado conserva juguetes cubiertos de ceniza. En el centro hay una marca circular, "
                "como si el fuego hubiera empezado desde un recuerdo que nadie quiso tocar."
            ),
            "objeto": (
                "La fotografía quemada muestra a tu familia, pero el fuego devoró el espacio junto a Lucía. "
                "Al sostenerla, escuchas una voz infantil decir: 'Tú prometiste volver'."
            ),
        },
        "final_correcto": (
            "Acusas a Lucía Valdés, en el Jardín Quemado, usando la Fotografía quemada como símbolo del trauma.\n\n"
            "La ceniza cae hacia arriba. Recuerdas a Lucía no como culpable malvada, sino como el centro de una pérdida "
            "que tu mente convirtió en acusación. Su recuerdo te destruyó porque la amabas y porque no pudiste salvarla.\n\n"
            "Despiertas susurrando su nombre. El jardín desaparece, pero una pequeña parte de ti deja de arder."
        ),
        "final_incorrecto": (
            "Elegiste mal. El jardín vuelve a incendiarse y las cenizas forman tu nombre en el suelo.\n\n"
            "El verdadero origen era Lucía Valdés, en el Jardín Quemado, con la Fotografía quemada como símbolo. "
            "Al fallar, la culpa encuentra espacio para crecer. Tu cuerpo convulsiona en la camilla y tu mente queda ardiendo con ella."
        ),
    },
]

PISTAS_FALSAS = {
    "personaje": (
        "Este recuerdo reacciona, pero no se rompe. La presencia de {nombre} duele, "
        "aunque no parece ser el origen exacto del colapso."
    ),
    "lugar": (
        "{nombre} contiene fragmentos importantes, pero el eco principal no nace aquí. "
        "La memoria vibra apenas, como una puerta que no es la correcta."
    ),
    "objeto": (
        "El objeto tiene peso simbólico, pero no abre la herida central. "
        "{nombre} parece una pista secundaria, no el arma del recuerdo principal."
    ),
}


# ============================================================
# APLICACIÓN TKINTER
# ============================================================

class MementoSomniumApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Memento Somnium")
        self.root.geometry("1200x820")
        self.root.minsize(1050, 720)
        self.root.configure(bg="#111111")

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.assets_dir = os.path.join(self.base_dir, "assets")
        self.refs_imagenes = []  # evita que Tkinter borre imágenes de memoria

        self.caso = None
        self.lucidez = 100
        self.acciones_restantes = MAX_ACCIONES
        self.acciones_usadas = 0
        self.pistas_desbloqueadas = False
        self.historial = []
        self.ultima_categoria = None
        self.ultimo_id = None
        self.musica_actual = None
        self.mixer_iniciado = False

        self.frame_actual = None
        self.mostrar_inicio()

    # --------------------------------------------------------
    # Utilidades visuales
    # --------------------------------------------------------

    def limpiar_pantalla(self):
        if self.frame_actual is not None:
            self.frame_actual.destroy()
        self.refs_imagenes.clear()
        self.frame_actual = tk.Frame(self.root, bg="#111111")
        self.frame_actual.pack(fill="both", expand=True)

    def crear_titulo(self, padre, titulo, subtitulo=None):
        tk.Label(
            padre,
            text=titulo,
            font=("Georgia", 30, "bold"),
            fg="#f2f2f2",
            bg="#111111",
        ).pack(pady=(22, 4))

        if subtitulo:
            tk.Label(
                padre,
                text=subtitulo,
                font=("Georgia", 13, "italic"),
                fg="#b0b0b0",
                bg="#111111",
            ).pack(pady=(0, 16))

    def crear_boton(self, padre, texto, comando, ancho=24):
        boton = tk.Button(
            padre,
            text=texto,
            command=comando,
            width=ancho,
            font=("Arial", 11, "bold"),
            bg="#2b2b2b",
            fg="#f0f0f0",
            activebackground="#444444",
            activeforeground="#ffffff",
            relief="raised",
            bd=2,
            cursor="hand2",
        )
        return boton

    def crear_caja_texto(self, padre, texto="", alto=8):
        caja = tk.Text(
            padre,
            height=alto,
            wrap="word",
            font=("Arial", 11),
            bg="#1b1b1b",
            fg="#eeeeee",
            insertbackground="#eeeeee",
            relief="solid",
            bd=1,
            padx=12,
            pady=10,
        )
        caja.insert("1.0", texto)
        caja.config(state="disabled")
        return caja

    def escribir_caja(self, caja, texto):
        caja.config(state="normal")
        caja.delete("1.0", "end")
        caja.insert("1.0", texto)
        caja.config(state="disabled")

    # --------------------------------------------------------
    # Carga de imágenes
    # --------------------------------------------------------

    def ruta_imagen(self, categoria, identificador):
        """Busca imágenes por nombre. Prioriza PNG, pero con Pillow puede aceptar JPG/JPEG."""
        carpetas = {
            "lugar": "lugares_mentales",
            "personaje": "personajes",
            "objeto": "objetos",
        }
        carpeta = carpetas[categoria]
        extensiones = [".png", ".gif"]

        if PIL_DISPONIBLE:
            extensiones = [".png", ".jpg", ".jpeg", ".gif"]

        for ext in extensiones:
            ruta = os.path.join(self.assets_dir, carpeta, identificador + ext)
            if os.path.exists(ruta):
                return ruta
        return os.path.join(self.assets_dir, carpeta, identificador + ".png")

    def quitar_fondo_blanco_bordes(self, imagen, tolerancia=240):
        """
        Convierte en transparente el fondo blanco que toca los bordes de la imagen.
        Esto ayuda cuando un personaje/objeto fue generado como PNG, pero trae
        un rectángulo blanco opaco. No elimina blancos internos del personaje.
        Requiere Pillow.
        """
        imagen = imagen.convert("RGBA")
        ancho, alto = imagen.size
        pix = imagen.load()

        def es_blanco(x, y):
            r, g, b, a = pix[x, y]
            return a > 0 and r >= tolerancia and g >= tolerancia and b >= tolerancia

        visitados = set()
        pila = []

        # Tomamos como fondo solo el blanco conectado a los bordes.
        for x in range(ancho):
            pila.append((x, 0))
            pila.append((x, alto - 1))
        for y in range(alto):
            pila.append((0, y))
            pila.append((ancho - 1, y))

        while pila:
            x, y = pila.pop()
            if (x, y) in visitados or not (0 <= x < ancho and 0 <= y < alto):
                continue
            visitados.add((x, y))
            if not es_blanco(x, y):
                continue

            r, g, b, a = pix[x, y]
            pix[x, y] = (r, g, b, 0)
            pila.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))

        return imagen

    def cargar_imagen(self, ruta, tamano=None, modo="contain", quitar_fondo_blanco=False):
        if not os.path.exists(ruta):
            return None

        try:
            if PIL_DISPONIBLE:
                imagen = Image.open(ruta)

                if tamano:
                    if modo == "cover":
                        # Ideal para fondos: llena todo el canvas aunque recorte un poco.
                        imagen = ImageOps.fit(imagen, tamano, method=Image.Resampling.LANCZOS)
                    else:
                        # Ideal para personajes/objetos: no recorta, solo ajusta tamaño.
                        imagen.thumbnail(tamano, Image.Resampling.LANCZOS)

                if quitar_fondo_blanco:
                    imagen = self.quitar_fondo_blanco_bordes(imagen)
                else:
                    imagen = imagen.convert("RGBA")

                return ImageTk.PhotoImage(imagen)
            else:
                # Sin Pillow: funciona con PNG/GIF, pero no redimensiona ni quita fondos blancos.
                return tk.PhotoImage(file=ruta)
        except Exception:
            return None

    def dibujar_escena(self, canvas, lugar_id=None, frente_categoria=None, frente_id=None):
        canvas.delete("all")
        canvas.config(bg="#0b0b0b")
        ancho = int(canvas.winfo_width() or 900)
        alto = int(canvas.winfo_height() or 330)

        # Fondo
        if lugar_id:
            ruta_fondo = self.ruta_imagen("lugar", lugar_id)
            img_fondo = self.cargar_imagen(ruta_fondo, (ancho, alto), modo="cover")
            if img_fondo:
                self.refs_imagenes.append(img_fondo)
                canvas.create_image(ancho // 2, alto // 2, image=img_fondo, anchor="center")
            else:
                nombre_lugar = LUGARES.get(lugar_id, {}).get("nombre", lugar_id)
                canvas.create_rectangle(0, 0, ancho, alto, fill="#151515", outline="#333333")
                canvas.create_text(
                    ancho // 2,
                    alto // 2 - 10,
                    text=nombre_lugar,
                    fill="#dddddd",
                    font=("Georgia", 24, "bold"),
                )
                canvas.create_text(
                    ancho // 2,
                    alto // 2 + 28,
                    text=f"Imagen esperada: assets/lugares_mentales/{lugar_id}.png",
                    fill="#888888",
                    font=("Arial", 10),
                )
        else:
            canvas.create_rectangle(0, 0, ancho, alto, fill="#151515", outline="#333333")
            canvas.create_text(
                ancho // 2,
                alto // 2,
                text="MEMENTO SOMNIUM",
                fill="#dddddd",
                font=("Georgia", 26, "bold"),
            )

        # Imagen frontal: personaje u objeto
        if frente_categoria and frente_id:
            ruta_frente = self.ruta_imagen(frente_categoria, frente_id)
            if frente_categoria == "objeto":
                tamano_frente = (390, 390)
            else:
                tamano_frente = (430, 430)
            img_frente = self.cargar_imagen(
                ruta_frente,
                tamano_frente,
                modo="contain",
                quitar_fondo_blanco=True,
            )

            if img_frente:
                self.refs_imagenes.append(img_frente)
                canvas.create_image(ancho // 2, alto - 15, image=img_frente, anchor="s")
            else:
                if frente_categoria == "personaje":
                    nombre = PERSONAJES[frente_id]["nombre"]
                    carpeta = "personajes"
                else:
                    nombre = OBJETOS[frente_id]["nombre"]
                    carpeta = "objetos"

                x1, y1 = ancho // 2 - 135, alto - 270
                x2, y2 = ancho // 2 + 135, alto - 25
                canvas.create_rectangle(x1, y1, x2, y2, fill="#202020", outline="#777777", width=2)
                canvas.create_text(
                    ancho // 2,
                    y1 + 80,
                    text=nombre,
                    fill="#eeeeee",
                    font=("Georgia", 18, "bold"),
                    width=240,
                )
                canvas.create_text(
                    ancho // 2,
                    y1 + 145,
                    text=f"Imagen esperada:\nassets/{carpeta}/{frente_id}.png",
                    fill="#aaaaaa",
                    font=("Arial", 10),
                    width=230,
                )

    # --------------------------------------------------------
    # Música opcional
    # --------------------------------------------------------

    def ruta_musica(self, nombre):
        """Busca audios en assets/musica con extensiones comunes."""
        carpeta = os.path.join(self.assets_dir, "musica")
        for ext in (".ogg", ".mp3", ".wav"):
            ruta = os.path.join(carpeta, nombre + ext)
            if os.path.exists(ruta):
                return ruta
        return None

    def iniciar_mixer(self):
        if not PYGAME_DISPONIBLE:
            return False
        if self.mixer_iniciado:
            return True
        try:
            pygame.mixer.init()
            self.mixer_iniciado = True
            return True
        except Exception:
            return False

    def reproducir_musica(self, nombre, volumen=0.5, repetir=True):
        """
        Reproduce música si existe el archivo y pygame está instalado.
        Si no hay audio, no muestra error para que el prototipo siga funcionando.
        Archivos esperados:
            assets/musica/menu.ogg
            assets/musica/juego.ogg
            assets/musica/victoria.ogg
            assets/musica/derrota.ogg
        También acepta .mp3 y .wav.

        volumen:
            0.0 = silencio
            0.5 = volumen medio
            1.0 = volumen máximo
        """
        if self.musica_actual == nombre:
            return

        ruta = self.ruta_musica(nombre)
        if not ruta:
            if PYGAME_DISPONIBLE and self.mixer_iniciado:
                try:
                    pygame.mixer.music.stop()
                except Exception:
                    pass
            self.musica_actual = None
            return

        if not self.iniciar_mixer():
            return

        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(ruta)
            pygame.mixer.music.set_volume(volumen)
            pygame.mixer.music.play(-1 if repetir else 0)
            self.musica_actual = nombre
        except Exception:
            self.musica_actual = None

    # --------------------------------------------------------
    # Pantallas principales
    # --------------------------------------------------------

    def mostrar_inicio(self):
        self.reproducir_musica("menu", 0.4)
        self.limpiar_pantalla()
        self.crear_titulo(
            self.frame_actual,
            "MEMENTO SOMNIUM",
            "Recuerda antes de colapsar"
        )

        texto = (
            "Eres un paciente internado en un hospital psiquiátrico.\n\n"
            "Cada noche, tu mente abre cinco recuerdos deformados. En ellos viven personas, lugares y objetos "
            "que parecen conocerte mejor que tú mismo.\n\n"
            "Tu objetivo es descubrir el origen de tu trauma antes de perder toda tu lucidez. "
            "Si fallas, no morirás de forma común: quedarás atrapado, vivo por fuera y destruido por dentro."
        )
        caja = self.crear_caja_texto(self.frame_actual, texto, alto=9)
        caja.pack(fill="x", padx=80, pady=20)

        self.crear_boton(self.frame_actual, "Nueva partida", self.nueva_partida, 26).pack(pady=8)
        self.crear_boton(self.frame_actual, "Cómo jugar", self.mostrar_como_jugar, 26).pack(pady=8)
        self.crear_boton(self.frame_actual, "Salir", self.root.destroy, 26).pack(pady=8)

    def mostrar_como_jugar(self):
        self.reproducir_musica("menu", 0.4)
        self.limpiar_pantalla()
        self.crear_titulo(self.frame_actual, "Cómo jugar", "Sistema de lucidez")

        texto = (
            "1. Al iniciar, el juego elige aleatoriamente uno de cinco casos.\n\n"
            "2. Cada caso tiene una combinación secreta:\n"
            "   - Culpable\n"
            "   - Lugar mental\n"
            "   - Objeto simbólico\n\n"
            "3. Comienzas con 7 acciones de lucidez.\n\n"
            "4. Cada investigación consume 1 acción. Tienes máximo 7 acciones antes del colapso.\n\n"
            "5. Puedes investigar lugares, interrogar personajes o examinar objetos.\n\n"
            "6. Después de gastar 5 acciones, se desbloquea la opción de consultar pistas.\n\n"
            "7. Puedes acusar antes de quedarte sin lucidez, pero si llegas a 0%, entrarás al Punto de Ruptura "
            "y tendrás que acusar obligatoriamente.\n\n"
            "8. Para ganar debes elegir correctamente culpable + lugar + objeto."
        )
        caja = self.crear_caja_texto(self.frame_actual, texto, alto=15)
        caja.pack(fill="both", expand=True, padx=80, pady=20)
        self.crear_boton(self.frame_actual, "Volver", self.mostrar_inicio, 22).pack(pady=16)

    def nueva_partida(self):
        self.reproducir_musica("juego", 0.3)
        self.caso = random.choice(CASOS)
        self.lucidez = 100
        self.acciones_restantes = MAX_ACCIONES
        self.acciones_usadas = 0
        self.pistas_desbloqueadas = False
        self.historial = []
        self.ultima_categoria = None
        self.ultimo_id = None
        self.mostrar_intro_partida()

    def mostrar_intro_partida(self):
        self.limpiar_pantalla()
        self.crear_titulo(self.frame_actual, "Pabellón 3", "La puerta de la memoria se abre")

        texto = (
            "Despiertas en una habitación blanca. No sabes si estás en una cama o dentro de una idea.\n\n"
            "Una voz desde el altavoz pronuncia tu nombre, pero suena como si lo dijera desde el fondo del agua.\n\n"
            "Tu mente está al borde del colapso. Solo tienes siete oportunidades para buscar la verdad. "
            "Cada recuerdo que toques te acercará al origen del trauma... o terminará de romperte.\n\n"
            f"{self.caso['introduccion']}"
        )
        caja = self.crear_caja_texto(self.frame_actual, texto, alto=15)
        caja.pack(fill="both", expand=True, padx=80, pady=20)
        self.crear_boton(self.frame_actual, "Entrar al recuerdo", self.mostrar_juego, 24).pack(pady=16)

    def mostrar_juego(self):
        self.reproducir_musica("juego", 0.3)
        self.limpiar_pantalla()

        # Barra superior
        barra = tk.Frame(self.frame_actual, bg="#111111")
        barra.pack(fill="x", padx=20, pady=(10, 4))

        self.lbl_lucidez = tk.Label(
            barra,
            text=self.texto_lucidez(),
            font=("Arial", 13, "bold"),
            fg="#f2f2f2",
            bg="#111111",
        )
        self.lbl_lucidez.pack(side="left")

        self.lbl_caso = tk.Label(
            barra,
            text="Objetivo: descubre culpable + lugar + objeto",
            font=("Arial", 11),
            fg="#aaaaaa",
            bg="#111111",
        )
        self.lbl_caso.pack(side="right")

        # Canvas de escena
        self.canvas = tk.Canvas(self.frame_actual, height=470, bg="#0b0b0b", highlightthickness=1, highlightbackground="#333333")
        self.canvas.pack(fill="x", padx=24, pady=8)
        self.canvas.bind("<Configure>", lambda e: self.redibujar_ultima_escena())

        # Caja de narrativa
        texto_inicial = (
            "La memoria te observa. Elige qué investigar.\n\n"
            "Puedes revisar un lugar mental, interrogar a una persona o examinar un objeto simbólico. "
            "Cada elección consume 1 acción de lucidez. Las pistas se desbloquean hasta gastar 5 acciones."
        )
        self.caja_narrativa = self.crear_caja_texto(self.frame_actual, texto_inicial, alto=5)
        self.caja_narrativa.pack(fill="both", expand=True, padx=24, pady=8)

        # Botones principales
        self.frame_botones = tk.Frame(self.frame_actual, bg="#111111")
        self.frame_botones.pack(fill="x", padx=24, pady=(4, 12))

        self.crear_menu_principal()
        self.ultimo_id = "cuarto_blanco"
        self.ultima_categoria = "lugar"
        self.redibujar_ultima_escena()

    def calcular_lucidez(self):
        return int(round((self.acciones_restantes / MAX_ACCIONES) * 100))

    def texto_lucidez(self):
        return (
            f"Lucidez: {self.lucidez}%   |   "
            f"Acciones restantes: {self.acciones_restantes}/{MAX_ACCIONES}"
        )

    def redibujar_ultima_escena(self):
        if not hasattr(self, "canvas"):
            return

        if self.ultima_categoria == "lugar":
            self.dibujar_escena(self.canvas, lugar_id=self.ultimo_id)
        elif self.ultima_categoria == "personaje":
            self.dibujar_escena(self.canvas, lugar_id="cuarto_blanco", frente_categoria="personaje", frente_id=self.ultimo_id)
        elif self.ultima_categoria == "objeto":
            self.dibujar_escena(self.canvas, lugar_id="cuarto_blanco", frente_categoria="objeto", frente_id=self.ultimo_id)
        else:
            self.dibujar_escena(self.canvas)

    def actualizar_lucidez(self):
        if hasattr(self, "lbl_lucidez"):
            self.lbl_lucidez.config(text=self.texto_lucidez())

    # --------------------------------------------------------
    # Botones y acciones de investigación
    # --------------------------------------------------------

    def limpiar_botones(self):
        for widget in self.frame_botones.winfo_children():
            widget.destroy()

    def crear_menu_principal(self):
        self.limpiar_botones()

        botones = [
            ("Investigar lugar  (-1 acción)", lambda: self.mostrar_opciones("lugar")),
            ("Interrogar personaje  (-1 acción)", lambda: self.mostrar_opciones("personaje")),
            ("Examinar objeto  (-1 acción)", lambda: self.mostrar_opciones("objeto")),
            ("Acusar", self.mostrar_acusacion),
        ]

        for texto, comando in botones:
            self.crear_boton(self.frame_botones, texto, comando, 25).pack(side="left", padx=6, pady=5)

        if self.pistas_desbloqueadas:
            self.crear_boton(
                self.frame_botones,
                "Pistas desbloqueadas",
                self.mostrar_pistas_desbloqueadas,
                25,
            ).pack(side="left", padx=6, pady=5)

    def mostrar_opciones(self, categoria):
        if self.acciones_restantes <= 0:
            self.mostrar_punto_ruptura()
            return

        self.limpiar_botones()

        if categoria == "lugar":
            datos = LUGARES
            titulo = "Elige un lugar mental"
        elif categoria == "personaje":
            datos = PERSONAJES
            titulo = "Elige a quién interrogar"
        else:
            datos = OBJETOS
            titulo = "Elige qué objeto examinar"

        self.escribir_caja(
            self.caja_narrativa,
            f"{titulo}.\n\nRecuerda: esta acción consumirá 1 acción de lucidez."
        )

        for identificador, info in datos.items():
            self.crear_boton(
                self.frame_botones,
                info["nombre"],
                lambda i=identificador, c=categoria: self.realizar_accion(c, i),
                21,
            ).pack(side="left", padx=4, pady=5)

        self.crear_boton(self.frame_botones, "Volver", self.crear_menu_principal, 12).pack(side="right", padx=5)

    def realizar_accion(self, categoria, identificador):
        if self.acciones_restantes <= 0:
            self.mostrar_punto_ruptura()
            return

        self.acciones_restantes -= 1
        self.acciones_usadas += 1
        if self.acciones_restantes < 0:
            self.acciones_restantes = 0
        self.lucidez = self.calcular_lucidez()

        if self.acciones_usadas >= ACCIONES_PARA_DESBLOQUEAR_PISTAS:
            self.pistas_desbloqueadas = True

        self.ultima_categoria = categoria
        self.ultimo_id = identificador
        self.redibujar_ultima_escena()

        pista = self.obtener_pista(categoria, identificador)
        self.historial.append(pista)

        texto = (
            f"{pista}\n\n"
            f"Lucidez restante: {self.lucidez}%\n"
            f"Acciones restantes: {self.acciones_restantes}"
        )

        if self.acciones_usadas == ACCIONES_PARA_DESBLOQUEAR_PISTAS:
            texto += (
                "\n\nHas gastado 5 acciones. La mente empieza a filtrar patrones: "
                "se desbloqueó la opción de consultar pistas."
            )

        if self.lucidez == 0:
            texto += (
                "\n\nLa memoria se cierra sobre ti. Ya no puedes investigar más. "
                "Has llegado al Punto de Ruptura."
            )

        self.escribir_caja(self.caja_narrativa, texto)
        self.actualizar_lucidez()

        if self.lucidez == 0:
            self.root.after(900, self.mostrar_punto_ruptura)
        else:
            self.crear_menu_principal()

    def mostrar_pistas_desbloqueadas(self):
        if not self.pistas_desbloqueadas:
            return

        self.limpiar_botones()
        texto = (
            "PISTAS DESBLOQUEADAS\n\n"
            "Has tocado suficientes recuerdos para que la mente empiece a ordenar los ecos. "
            "Estas pistas no consumen acciones, pero aparecen tarde: ahora debes decidir rápido.\n\n"
            "Pista sobre la persona:\n"
            f"{self.caso['pistas']['culpable']}\n\n"
            "Pista sobre el lugar mental:\n"
            f"{self.caso['pistas']['lugar']}\n\n"
            "Pista sobre el objeto simbólico:\n"
            f"{self.caso['pistas']['objeto']}"
        )
        self.escribir_caja(self.caja_narrativa, texto)
        self.crear_boton(self.frame_botones, "Volver", self.crear_menu_principal, 18).pack(pady=8)

    def obtener_pista(self, categoria, identificador):
        if categoria == "personaje":
            datos = PERSONAJES[identificador]
            descripcion = f"{datos['nombre']} — {datos['profesion']}\n{datos['descripcion']}\n\n"
            if identificador == self.caso["culpable"]:
                return descripcion + self.caso["pistas"]["culpable"]
            return descripcion + PISTAS_FALSAS["personaje"].format(nombre=datos["nombre"])

        if categoria == "lugar":
            datos = LUGARES[identificador]
            descripcion = f"{datos['nombre']}\n{datos['descripcion']}\n\n"
            if identificador == self.caso["lugar"]:
                return descripcion + self.caso["pistas"]["lugar"]
            return descripcion + PISTAS_FALSAS["lugar"].format(nombre=datos["nombre"])

        datos = OBJETOS[identificador]
        descripcion = f"{datos['nombre']}\n{datos['descripcion']}\n\n"
        if identificador == self.caso["objeto"]:
            return descripcion + self.caso["pistas"]["objeto"]
        return descripcion + PISTAS_FALSAS["objeto"].format(nombre=datos["nombre"])

    # --------------------------------------------------------
    # Punto de ruptura y acusación
    # --------------------------------------------------------

    def mostrar_punto_ruptura(self):
        self.limpiar_botones()
        texto = (
            "PUNTO DE RUPTURA\n\n"
            "Tu lucidez llegó a 0%. El cuerpo en la camilla comienza a convulsionar. "
            "La mente ya no distingue entre hospital, sueño y recuerdo.\n\n"
            "No puedes seguir investigando. Solo queda acusar.\n\n"
            "Elige culpable, lugar mental y objeto simbólico. Si aciertas, despiertas. "
            "Si fallas, el recuerdo se queda contigo para siempre."
        )
        self.escribir_caja(self.caja_narrativa, texto)
        self.crear_boton(self.frame_botones, "Hacer acusación final", self.mostrar_acusacion, 30).pack(pady=10)

    def mostrar_acusacion(self):
        self.limpiar_pantalla()
        self.crear_titulo(self.frame_actual, "Acusación final", "Elige el origen del trauma")

        tk.Label(
            self.frame_actual,
            text=f"Lucidez actual: {self.lucidez}%",
            font=("Arial", 12, "bold"),
            fg="#dddddd",
            bg="#111111",
        ).pack(pady=(0, 10))

        contenedor = tk.Frame(self.frame_actual, bg="#111111")
        contenedor.pack(pady=20)

        self.var_personaje = tk.StringVar(value=list(PERSONAJES.keys())[0])
        self.var_lugar = tk.StringVar(value=list(LUGARES.keys())[0])
        self.var_objeto = tk.StringVar(value=list(OBJETOS.keys())[0])

        self.crear_selector(contenedor, "Culpable:", self.var_personaje, PERSONAJES, 0)
        self.crear_selector(contenedor, "Lugar mental:", self.var_lugar, LUGARES, 1)
        self.crear_selector(contenedor, "Objeto simbólico:", self.var_objeto, OBJETOS, 2)

        texto = (
            "La memoria espera tu respuesta.\n\n"
            "No estás buscando solamente a una persona, sino el punto exacto donde tu mente se quebró: "
            "quién, dónde y con qué símbolo."
        )
        caja = self.crear_caja_texto(self.frame_actual, texto, alto=7)
        caja.pack(fill="x", padx=80, pady=15)

        self.crear_boton(self.frame_actual, "Confirmar acusación", self.resolver_acusacion, 28).pack(pady=8)
        if self.lucidez > 0:
            self.crear_boton(self.frame_actual, "Volver a investigar", self.mostrar_juego, 28).pack(pady=8)

    def crear_selector(self, padre, etiqueta, variable, datos, fila):
        tk.Label(
            padre,
            text=etiqueta,
            font=("Arial", 12, "bold"),
            fg="#eeeeee",
            bg="#111111",
            width=18,
            anchor="e",
        ).grid(row=fila, column=0, padx=8, pady=10)

        nombres = {info["nombre"]: clave for clave, info in datos.items()}
        nombre_inicial = datos[variable.get()]["nombre"]
        variable_nombre = tk.StringVar(value=nombre_inicial)

        combo = ttk.Combobox(
            padre,
            textvariable=variable_nombre,
            values=list(nombres.keys()),
            state="readonly",
            width=34,
            font=("Arial", 11),
        )
        combo.grid(row=fila, column=1, padx=8, pady=10)

        def actualizar_id(event=None):
            variable.set(nombres[variable_nombre.get()])

        combo.bind("<<ComboboxSelected>>", actualizar_id)

    def resolver_acusacion(self):
        personaje = self.var_personaje.get()
        lugar = self.var_lugar.get()
        objeto = self.var_objeto.get()

        acierto = (
            personaje == self.caso["culpable"]
            and lugar == self.caso["lugar"]
            and objeto == self.caso["objeto"]
        )

        if acierto:
            self.mostrar_final(True)
        else:
            self.mostrar_final(False)

    def mostrar_final(self, acierto):
        self.reproducir_musica("victoria" if acierto else "derrota", 0.6, repetir=False)
        self.limpiar_pantalla()

        if acierto:
            titulo = "Despertar"
            tipo_final = "Final obtenido: Despertar"
            texto = self.caso["final_correcto"]
        else:
            titulo = "Colapso"
            tipo_final = "Final obtenido: Colapso"
            texto = self.caso["final_incorrecto"]

        subtitulo = f"{tipo_final}  |  Nombre del recuerdo: {self.caso['titulo']}"
        self.crear_titulo(self.frame_actual, titulo, subtitulo)

        caja = self.crear_caja_texto(self.frame_actual, texto, alto=17)
        caja.pack(fill="both", expand=True, padx=80, pady=20)

        respuesta = (
            f"Respuesta real:\n"
            f"Culpable: {PERSONAJES[self.caso['culpable']]['nombre']}\n"
            f"Lugar: {LUGARES[self.caso['lugar']]['nombre']}\n"
            f"Objeto: {OBJETOS[self.caso['objeto']]['nombre']}"
        )
        tk.Label(
            self.frame_actual,
            text=respuesta,
            justify="left",
            font=("Arial", 11, "bold"),
            fg="#cccccc",
            bg="#111111",
        ).pack(pady=(0, 12))

        botones = tk.Frame(self.frame_actual, bg="#111111")
        botones.pack(pady=10)
        self.crear_boton(botones, "Jugar de nuevo", self.nueva_partida, 22).pack(side="left", padx=8)
        self.crear_boton(botones, "Volver al inicio", self.mostrar_inicio, 22).pack(side="left", padx=8)
        self.crear_boton(botones, "Salir", self.root.destroy, 14).pack(side="left", padx=8)


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = MementoSomniumApp(root)
    root.mainloop()
