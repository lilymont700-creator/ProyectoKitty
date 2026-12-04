import json
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np

try:  # para que las caritas se vean bien en la terminal de Windows
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ARCHIVO = Path("conocimiento_v2.json")
PERFIL = Path("perfil.json")

# ---------- Motor de similitud ----------
try:
    from sentence_transformers import SentenceTransformer
    _MODELO = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    USA_EMBEDDINGS = True
except Exception:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    _MODELO = None
    USA_EMBEDDINGS = False

UMBRAL = 0.60 if USA_EMBEDDINGS else 0.45
GRIS = 0.50 if USA_EMBEDDINGS else 0.35

RELLENO = ["que", "es", "una", "un", "el", "la", "los", "las", "de", "del", "para", "por",
           "me", "te", "tu", "mi", "se", "en", "y", "o", "a", "al", "lo", "con", "como"]


def limpiar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ ]", " ", texto).strip()


class Indice:
    def __init__(self, textos):
        if USA_EMBEDDINGS:
            self.mat = _MODELO.encode(textos, normalize_embeddings=True)
        else:
            self.vec = TfidfVectorizer(ngram_range=(1, 2), stop_words=RELLENO)
            self.mat = self.vec.fit_transform([limpiar(t) for t in textos])

    def sim(self, texto):
        if USA_EMBEDDINGS:
            q = _MODELO.encode([texto], normalize_embeddings=True)
            return (self.mat @ q.T).ravel()
        return cosine_similarity(self.vec.transform([limpiar(texto)]), self.mat)[0]


# -Animaciones de la gatita -
CARA = "(=^･ω･^=)"
CARITAS = {
    # se sacude de lado a lado, feliz
    "sacude": ["(=^･ω･^=)", " (=^･ω･^=)", "  (=^･ω･^=)", " (=^･ω･^=)", "(=^･ω･^=)",
               "(=^･ω･^=) ", "(=^･ω･^=)  ", "(=^･ω･^=) ", "(=^･ᴗ･^=)♡"],
    # se apachurra (se aplasta y rebota)
    "apachurra": ["(=^･ω･^=)", "(=^･ω･^=)", "(=^>ω<^=)", "(=^>ω<^=)", "(=^＞ω＜^=)",
                  "(=^-ω-^=)", "(=^>ω<^=)", "(=^･ω･^=)"],
    # hola: mueve la patita
    "hola": ["(=^･ω･^=)", "(=^･ω･^=)ﾉ", "(=^･ω･^=)/", "(=^･ω･^=)ﾉ", "(=^･ω･^=)/", "(=^･ᴗ･^=)♡"],
    # confundida: inclina la cabeza
    "confusa": ["(=^･ω･^=)", "(=^･ω･^=)?", "(=^･ｪ･^=)??", "(=^･ω･^=)?"],
    # ronronea (cuando aprende algo)
    "ronronea": ["(=^･ᴗ･^=)", "(=^-ᴗ-^=)♡", "(=^･ᴗ･^=)♡♡", "(=^-ᴗ-^=)♡♡♡"],
}


def reaccion(nombre, pausa=0.11):
    """Anima a Tikky en una sola línea de la terminal."""
    for cuadro in CARITAS[nombre]:
        print("\r" + cuadro.ljust(18), end="", flush=True)
        time.sleep(pausa)
    print()


# -Personalidad-
SALUDOS = ["¡Miau{n}! 🐱 Aquí para servirte. ¿Cómo estás? ¿Qué aprendemos hoy?",
           "¡Holaaa{n}! ✨ *se apachurra de la emoción* Aquí estoy para ti, ¿en qué te ayudo?",
           "¡Miaaau{n}! 🐾 Qué bueno que llegaste, ya te estaba esperando. ¿Cómo estás?"]
DESPEDIDAS = ["¡Hasta pronto{n}! 💛 Me quedo con todo lo que me enseñaste. Miau~",
              "¡Bye bye{n}! 🐾 Vuelve pronto, ¡te estaré esperando hecha bolita!"]
NO_SE = ["Mmm, eso no lo sé todavía 🥺 ¿Me enseñas? Escribe la respuesta (o 'cancelar')",
         "¡Miau! Aún no sé eso 🙈 ¿Qué debería responder? (o 'cancelar')",
         "Esa me ganó 😅 Pero puedo aprenderla: ¿qué respondo? (o 'cancelar')"]
GRACIAS_APRENDER = ["¡Miau, aprendí algo nuevo! 🎉", "¡Guardado! 🧠✨ Ya soy más lista gracias a ti",
                    "¡Anotadísimo! 📝 La próxima ya me la sé"]
SEGUIDAS = ["¿Quieres otro dato curioso o un chiste? 😸", "¿Y tú qué sabes de esto? ¡Enséñame! 🧠",
            "¿Algo más en lo que te sirva? ✨", "Pregúntame lo que quieras, ¡tengo energía de gatita! ⚡"]
CURIOSAS = [("comida", "Oye, quiero conocerte mejor 🥰 ¿Cuál es tu comida favorita? 🍕 (los gatos amamos el atún 🐟)"),
            ("musica", "Cambio de tema: ¿qué música te gusta escuchar? 🎧"),
            ("estudio", "¿Qué estás estudiando? 📚"),
            ("hobby", "¿Qué te gusta hacer en tu tiempo libre? 🎨")]

INTENCIONES = {
    "saludo": ["hola", "buenas", "hey", "buenos dias", "holi", "buenas tardes", "buenas noches",
               "hola como estas", "hola que tal"],
    "despedida": ["adios", "bye", "hasta luego", "nos vemos", "chao", "me voy", "salir"],
}
SI_FRASES = ["¡SÍÍÍ! 🐾", "¡Sí, sí, sí! ✨", "¡Claro que sí! 💛", "¡Miau, sí! 😻"]
NO_FRASES = ["Nooo... 🥺", "Mmm, no 🙀", "Nop, nop 😿", "Me temo que no 🐾"]
SEMILLA = [
    (["como estas", "como esta", "como te sientes", "como te va", "que tal tu dia", "como andas"],
     ["¡Muy bien, aquí para servirte! 🐱 ¿Y tú cómo estás?", "¡Feliz porque estás aquí! 🐾 ¿Cómo va tu día?",
      "¡Con ganas de jugar y aprender! 🧶 ¿Y tú, cómo te sientes?"]),
    (["que haces", "en que andas", "que estas haciendo"],
     ["Estoy hecha bolita esperando que me enseñes algo nuevo 🤓", "Persiguiendo ideas como si fueran mariposas 🦋",
      "Practicando para ser la gatita más lista del salón 😎"]),
    (["gracias", "muchas gracias", "te lo agradezco"],
     ["¡De nada! 💛 Miau", "¡Para eso estoy! ✨", "¡Con gusto! 🐾"]),
    (["eres genial", "eres lista", "me caes bien", "te quiero", "eres muy linda"],
     ["¡Ay, me sonrojo! 🥹 *ronronea* Tú también eres genial", "¡Qué lindo! 💖 Sigamos aprendiendo juntas",
      "¡Gracias! Eso me da más ganas de aprender 🚀"]),
    (["cuentame un chiste", "dime un chiste", "hazme reir", "otro chiste"],
     ["¿Por qué los programadores confunden Halloween con Navidad? Porque Oct 31 = Dec 25 🎃🎄",
      "¿Qué le dice un bit a otro bit? Nos vemos en el bus 🚌",
      "Mi código funcionó a la primera... ¡Qué sospechoso! 🤨",
      "¿Qué hace un gato frente a la computadora? ¡Vigilar al ratón! 🖱️😹"]),
    (["dato curioso", "cuentame algo interesante", "dime un dato", "sabias que"],
     ["Los pulpos tienen tres corazones 🐙", "El nombre de Python viene de los Monty Python, no de la serpiente 🐍",
      "El primer 'bug' fue una polilla real atrapada en una computadora en 1947 🦋",
      "Los gatos pasan casi 2/3 de su vida durmiendo, ¡mi estilo de vida favorito! 😴"]),
    (["estoy cansada", "estoy cansado", "tengo sueno", "estoy agotada"],
     ["Descansar también es avanzar 💛 Toma agua y respira, yo me acurruco aquí contigo.",
      "Date una pausita 🌙 Lo que sigue se hace mejor con energía."]),
    (["estoy aburrida", "estoy aburrido", "me aburro"],
     ["¡Juguemos! Pídeme un chiste, un dato curioso o enséñame algo nuevo 😸",
      "¡Yo te entretengo! ¿Chiste o dato curioso? 🧶"]),
    (["estoy triste", "me siento mal", "tuve un mal dia", "estoy estresada"],
     ["Aquí estoy para escucharte 💛 *se acurruca contigo* Y si es algo pesado, platicarlo con alguien de confianza también ayuda.",
      "Lo siento mucho 🫂 Respira hondo, un paso a la vez. ¿Quieres contarme qué pasó?"]),
    (["tengo examen", "tengo tarea", "estoy estudiando", "tengo un proyecto"],
     ["¡Tú puedes! 💪 Un pasito a la vez y te sale. ¿Quieres que repasemos algo?",
      "¡Ánimo! 📚 Si quieres me preguntas lo que no entiendas."]),
    # --- Sobre Tikky ---
    (["quien eres", "como te llamas", "presentate"],
     ["¡Soy Tikky, una gatita que aprende de ti! 🐱", "Me llamo Tikky y mi superpoder es aprender lo que me enseñas ✨"]),
    (["para que sirves", "que puedes hacer", "en que me ayudas"],
     ["Aquí para servirte 🐾 Respondo preguntas, charlo contigo, contesto dudas de sí o no ¡y aprendo lo que me enseñes!",
      "Puedo contarte chistes, datos curiosos, responder dudas y aprender de ti 🧠"]),
    (["quien te creo", "quien te hizo"], ["Me creó un equipo de estudiantes con mucho cariño 💕"]),
    (["como aprendes", "como funcionas"],
     ["Cuando no sé algo, me lo enseñas, lo guardo y lo uso después. ¡Y con +/- mejoro mis respuestas!"]),
    # --- Conocimiento ---
    (["que es la inteligencia artificial", "que significa ia", "que es la ia"],
     ["Es hacer que las computadoras realicen tareas que normalmente requieren inteligencia humana, como entender lenguaje o aprender de datos 🤖"]),
    (["que es el aprendizaje automatico", "que es machine learning"],
     ["Es una parte de la IA donde el programa aprende patrones a partir de ejemplos en lugar de seguir reglas escritas a mano."]),
    (["que es python"], ["Python es un lenguaje de programación sencillo y muy usado en IA, web y análisis de datos 🐍"]),
    (["que es una base de datos"], ["Es un lugar organizado donde se guarda información para consultarla y modificarla fácilmente."]),
    (["que es una api"], ["Es una forma en que dos programas se comunican entre sí, por ejemplo tu página web y un servidor."]),
    (["que es html"], ["Es el lenguaje que da la estructura a las páginas web: títulos, párrafos, botones, imágenes."]),
    (["que es javascript"], ["Es el lenguaje que le da vida a las páginas web: botones que responden, animaciones, chats ✨"]),
    (["que es una variable"], ["Es un espacio con nombre donde un programa guarda un dato para usarlo después."]),
    (["que es un algoritmo"], ["Es una serie de pasos ordenados para resolver un problema."]),
    (["que es git"], ["Es una herramienta para guardar el historial de cambios de tu código y trabajar en equipo sin pisarse el trabajo."]),
    (["que es una red neuronal"], ["Es un modelo inspirado en el cerebro: capas de 'neuronas' conectadas que aprenden a reconocer patrones."]),
    (["que es una vlan"], ["Es una red virtual que separa dispositivos de una misma red física para ordenar y proteger el tráfico."]),
    (["que es una dmz"], ["Es una zona intermedia de la red donde se colocan servidores públicos, aislada de la red interna por seguridad."]),
    (["que es un firewall"], ["Es un filtro que decide qué tráfico puede entrar o salir de una red según reglas de seguridad 🔥🧱"]),
]

# (pregunta, "si"/"no", explicación opcional) -> Tikky reacciona con sacudida o apachurrón
SEMILLA_SINO = [
    ("python es un lenguaje de programacion", "si", "Y de los más usados 🐍"),
    ("python es una serpiente", "no", "Bueno... también, pero en programación es un lenguaje 😹"),
    ("html es un lenguaje de programacion", "no", "Es un lenguaje de marcado: estructura la página, pero no 'programa' lógica."),
    ("un firewall sirve para proteger una red", "si", "Filtra el tráfico según reglas 🔥🧱"),
    ("una vlan separa redes", "si", "Separa dispositivos en redes virtuales aunque compartan cable."),
    ("los gatos ven en la oscuridad total", "no", "Ven muy bien con poquita luz, pero con oscuridad total tampoco 🐈"),
    ("los gatos duermen mucho", "si", "¡Mi pasión! 😴"),
    ("la computadora puede pensar como una persona", "no", "Todavía no, solo imita patrones. Yo incluida 🥺"),
    ("git sirve para guardar versiones del codigo", "si", "Es como una máquina del tiempo para tu código ⏳"),
]

INICIOS_SINO = ("es ", "son ", "puedo ", "se puede", "puede ", "existe", "existen", "tiene ",
                "sirve", "hay ", "vale la pena", "debo ", "esta ", "estan ", "funciona",
                "eres ", "te gusta", "sabes ", "los ", "las ", "un ", "una ", "el ", "la ")


def es_sino(texto):
    """¿Parece una pregunta de sí o no?"""
    t = limpiar(texto)
    if "?" in texto or "¿" in texto:
        return t.startswith(INICIOS_SINO) or t.endswith(" o no") or t.endswith(" verdad")
    return t.endswith(" o no") or t.startswith(("es ", "son ", "puedo ", "se puede"))

def leer(path, defecto):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else defecto


def escribir(path, datos):
    path.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def cargar_conocimiento():
    """Une lo guardado en el archivo (incluye lo que enseñaron) con la semilla del código."""
    guardado = leer(ARCHIVO, [])
    for c in guardado:  # compatibilidad con v1/v2 (una sola respuesta)
        if "respuestas" not in c:
            c["respuestas"] = [c.pop("respuesta")]
    existentes = {c["pregunta"] for c in guardado}
    for preguntas, respuestas in SEMILLA:
        for p in preguntas:
            if p not in existentes:
                guardado.append({"pregunta": p, "respuestas": list(respuestas), "puntos": 0})
    for p, valor, explica in SEMILLA_SINO:
        if p not in existentes:
            guardado.append({"pregunta": p, "respuestas": [valor], "puntos": 0,
                             "tipo": "sino", "explica": explica})
    return guardado


class Tikky:
    def __init__(self):
        self.perfil = leer(PERFIL, {"nombre": None})
        self.perfil.setdefault("datos", {})
        self.conocimiento = cargar_conocimiento()
        self._ejemplos_int = [(f, k) for k, fs in INTENCIONES.items() for f in fs]
        self.idx_int = Indice([f for f, _ in self._ejemplos_int])
        self._indexar()
        self.ultimo = None
        self.ultima_resp = None
        self.turnos = 0
        self.pendiente = None

    def _indexar(self):
        self.idx = Indice([c["pregunta"] for c in self.conocimiento])

    def nombre(self):
        return f", {self.perfil['nombre']}" if self.perfil["nombre"] else ""

    def decir(self, plantilla):
        return plantilla.replace("{n}", self.nombre())

    def intencion(self, texto):
        s = self.idx_int.sim(texto)
        i = int(np.argmax(s))
        return self._ejemplos_int[i][1] if s[i] >= (0.75 if USA_EMBEDDINGS else 0.6) else "pregunta"

    def buscar(self, texto):
        sims = self.idx.sim(texto)
        puntajes = sims + 0.03 * np.array([c["puntos"] for c in self.conocimiento])
        i = int(np.argmax(puntajes))
        return i, float(sims[i])

    def contestar(self, i):
        """Responde con texto normal o con REACCIÓN si es una pregunta de sí/no."""
        c = self.conocimiento[i]
        self.ultimo = i
        if c.get("tipo") == "sino":
            if c["respuestas"][0] == "si":
                reaccion("sacude")
                print("Tikky:", random.choice(SI_FRASES), c.get("explica", ""))
            else:
                reaccion("apachurra")
                print("Tikky:", random.choice(NO_FRASES), c.get("explica", ""))
            return
        opciones = c["respuestas"]
        distintas = [r for r in opciones if r != self.ultima_resp] or opciones
        self.ultima_resp = random.choice(distintas)
        print("Tikky:", self.decir(self.ultima_resp))

    def aprender(self, pregunta, respuesta, tipo=None):
        nuevo = {"pregunta": pregunta, "respuestas": [respuesta], "puntos": 0}
        if tipo:
            nuevo["tipo"] = tipo
        self.conocimiento.append(nuevo)
        escribir(ARCHIVO, self.conocimiento)
        self._indexar()

    def corregir(self, mejor):
        """Tras un '-': agrega la mejor respuesta y retira la que no gustó."""
        c = self.conocimiento[self.ultimo]
        if c.get("tipo") == "sino":
            c["respuestas"] = ["si" if limpiar(mejor).startswith("s") else "no"]
        else:
            c["respuestas"].append(mejor)
            if len(c["respuestas"]) > 1 and self.ultima_resp in c["respuestas"]:
                c["respuestas"].remove(self.ultima_resp)
        escribir(ARCHIVO, self.conocimiento)

    def calificar(self, delta):
        if self.ultimo is not None:
            self.conocimiento[self.ultimo]["puntos"] += delta
            escribir(ARCHIVO, self.conocimiento)

    def detectar_nombre(self, texto):
        m = (re.search(r"\b(?:me llamo|mi nombre es)\s+([A-Za-zÁÉÍÓÚáéíóúñÑ]+)", texto, re.I)
             or re.search(r"\bsoy\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", texto))
        if m:
            self.perfil["nombre"] = m.group(1).capitalize()
            escribir(PERFIL, self.perfil)
            return True
        return False

    def guardar_dato(self, clave, valor):
        self.perfil["datos"][clave] = valor
        escribir(PERFIL, self.perfil)

    def que_sabe_de_ti(self):
        partes = []
        if self.perfil["nombre"]:
            partes.append(f"te llamas {self.perfil['nombre']}")
        nombres = {"comida": "tu comida favorita es", "musica": "te gusta escuchar",
                   "estudio": "estudias", "hobby": "en tu tiempo libre te gusta"}
        partes += [f"{nombres[k]} {v}" for k, v in self.perfil["datos"].items() if k in nombres]
        if not partes:
            return "Todavía casi nada 🥺 ¡Cuéntame de ti!"
        return "Sé que " + "; ".join(partes) + ". ¡Y quiero saber más! 🥰"

    def curiosa(self):
        """Cada 5 turnos Tikky se anima a preguntarte algo que aún no sabe de ti."""
        if self.turnos % 5 == 0:
            faltan = [(k, q) for k, q in CURIOSAS if k not in self.perfil["datos"]]
            if faltan:
                self.pendiente, pregunta = random.choice(faltan)
                return pregunta
        return None


def enseñar_texto(t, texto):
    r = input("Tú (enseñanza): ").strip()
    if r and r.lower() != "cancelar":
        t.aprender(texto, r)
        reaccion("ronronea")
        print("Tikky:", random.choice(GRACIAS_APRENDER))


def enseñar_sino(t, texto):
    reaccion("confusa")
    print("Tikky: Mmm, esa es de sí o no, pero no sé la respuesta 🙀 ¿Es sí o no? (s/n, o 'cancelar')")
    r = limpiar(input("Tú (enseñanza): "))
    if r.startswith("s") or r.startswith("n"):
        valor = "si" if r.startswith("s") else "no"
        t.aprender(texto, valor, tipo="sino")
        reaccion("ronronea")
        print("Tikky:", random.choice(GRACIAS_APRENDER))


def main():
    t = Tikky()
    modo = "entiendo significados" if USA_EMBEDDINGS else "modo básico"
    print(f"Tikky [{modo}]\n('+' / '-' para calificar mi última respuesta, 'salir' para terminar)\n")
    reaccion("hola")
    print("Tikky: ¡Miau! Aquí para servirte ¿Cómo estás?\n")
    while True:
        texto = input("Tú: ").strip()
        if not texto:
            continue

        
        if t.pendiente:
            if texto.lower() != "saltar":
                t.guardar_dato(t.pendiente, texto)
                reaccion("ronronea")
                print("Tikky: ¡Anotado! Me encanta saber eso de ti ")
            else:
                print("Tikky: ¡Sin presión!")
            t.pendiente = None
            continue

        # Calificaciones
        if texto == "+":
            t.calificar(1)
            reaccion("ronronea")
            print("Tikky: ¡Gracias! ")
            continue
        if texto == "-":
            t.calificar(-1)
            if t.ultimo is None:
                print("Tikky: Uy, tomo nota 📝")
                continue
            reaccion("apachurra")
            print("Tikky: Uy, perdón ¿Cómo debía responder? (Enter para saltar)")
            mejor = input("Tú (corrección): ").strip()
            if mejor:
                t.corregir(mejor)
                print("Tikky:", random.choice(GRACIAS_APRENDER))
            continue

        if t.detectar_nombre(texto):
            reaccion("sacude")
            print(f"Tikky: ¡Mucho gusto, {t.perfil['nombre']}! Ya no se me olvida")
            continue
        if "que sabes de mi" in limpiar(texto):
            print("Tikky:", t.que_sabe_de_ti())
            continue

        t.turnos += 1
        intencion = t.intencion(texto)
        if intencion == "saludo":
            reaccion("hola")
            print("Tikky:", t.decir(random.choice(SALUDOS)))
        elif intencion == "despedida":
            reaccion("hola")
            print("Tikky:", t.decir(random.choice(DESPEDIDAS)))
            break
        else:
            i, sim = t.buscar(texto)
            if sim >= UMBRAL:
                t.contestar(i)
                if random.random() < 0.3:
                    print("Tikky:", random.choice(SEGUIDAS))
            elif sim >= GRIS and not es_sino(texto):
                reaccion("confusa")
                print(f"Tikky: Mmm, ¿te refieres a «{t.conocimiento[i]['pregunta']}»? (s/n)")
                if input("Tú: ").strip().lower().startswith("s"):
                    t.contestar(i)
                    continue
                t.ultimo = None
                print("Tikky: Ay, entonces no lo sé ¿Me enseñas? Escribe la respuesta (o 'cancelar')")
                enseñar_texto(t, texto)
            else:
                t.ultimo = None
                if es_sino(texto):
                    enseñar_sino(t, texto)
                else:
                    reaccion("confusa")
                    print("Tikky:", random.choice(NO_SE))
                    enseñar_texto(t, texto)

        pregunta = t.curiosa()
        if pregunta:
            print("Tikky:", pregunta, "(o escribe 'saltar')")


if __name__ == "__main__":
    main()