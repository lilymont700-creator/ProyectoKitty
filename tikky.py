import json
import random
import re
import unicodedata
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity

ARCHIVO = Path("conocimiento.json")
UMBRAL = 0.45  

SALUDOS = ["¡Holaaa! Soy Tikky, ¿qué aprendemos hoy?", "¡Hola, hola!  Qué gusto verte"]
DESPEDIDAS = ["¡Hasta pronto! Me quedo con todo lo que me enseñaste", "¡Bye bye! Vuelve pronto"]
NO_SE = ["Mmm, eso no lo sé todavía ¿Me enseñas? Escribe la respuesta (o 'cancelar')",
         "¡Ups! Aún no sé eso ¿Qué debería responder? (o 'cancelar')"]
GRACIAS = ["¡Yupi, aprendí algo nuevo!", "¡Guardado! Ya soy más lista gracias a ti"]

EJEMPLOS_INTENCION = {
    "saludo": ["hola", "buenas", "hey", "buenos dias", "que tal", "holi"],
    "despedida": ["adios", "bye", "hasta luego", "nos vemos", "chao", "me voy"],
    "pregunta": ["que es python", "como funciona esto", "quien eres", "cuando es el examen",
                 "donde esta la biblioteca", "por que el cielo es azul", "para que sirves"],
}

def limpiar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ ]", " ", texto).strip()


def cargar():
    if ARCHIVO.exists():
        return json.loads(ARCHIVO.read_text(encoding="utf-8"))
    return [{"pregunta": "quien eres", "respuesta": "¡Soy Tikky! Una IA que aprende de ti", "puntos": 0},
            {"pregunta": "para que sirves", "respuesta": "Respondo preguntas y aprendo lo que me enseñes ✨", "puntos": 0}]


def guardar(conocimiento):
    ARCHIVO.write_text(json.dumps(conocimiento, ensure_ascii=False, indent=2), encoding="utf-8")


class Tikky:
    def __init__(self):
        self.conocimiento = cargar()
        self._entrenar_intencion()
        self._indexar()
        self.ultimo = None 

    def _entrenar_intencion(self):
        textos, etiquetas = [], []
        for intencion, frases in EJEMPLOS_INTENCION.items():
            textos += [limpiar(f) for f in frases]
            etiquetas += [intencion] * len(frases)
        self.vec_int = TfidfVectorizer(ngram_range=(1, 2))
        self.clf = LogisticRegression(max_iter=500).fit(self.vec_int.fit_transform(textos), etiquetas)

    def _indexar(self):
        self.vec = TfidfVectorizer(ngram_range=(1, 2))
        self.matriz = self.vec.fit_transform([limpiar(c["pregunta"]) for c in self.conocimiento])

    def intencion(self, texto):
        return self.clf.predict(self.vec_int.transform([limpiar(texto)]))[0]

    def buscar(self, texto):
        sims = cosine_similarity(self.vec.transform([limpiar(texto)]), self.matriz)[0]
        # los 👍/👎 acumulados pesan un poquito en la decisión
        puntajes = [s + 0.03 * c["puntos"] for s, c in zip(sims, self.conocimiento)]
        i = max(range(len(puntajes)), key=puntajes.__getitem__)
        return i, sims[i]

    def aprender(self, pregunta, respuesta):
        self.conocimiento.append({"pregunta": pregunta, "respuesta": respuesta, "puntos": 0})
        guardar(self.conocimiento)
        self._indexar()

    def calificar(self, delta):
        if self.ultimo is not None:
            self.conocimiento[self.ultimo]["puntos"] += delta
            guardar(self.conocimiento)


def main():
    tikky = Tikky()
    print("Tikky  (escribe 'salir' para terminar; '+' o '-' para calificar mi última respuesta)\n")
    while True:
        texto = input("Tú: ").strip()
        if not texto:
            continue
        if texto in ("+", "-"):
            tikky.calificar(1 if texto == "+" else -1)
            print("Tikky: " + ("¡Gracias!" if texto == "+" else "Uy, tomo nota la próxima lo hago mejor"))
            continue

        intencion = tikky.intencion(texto)
        if intencion == "saludo":
            print("Tikky:", random.choice(SALUDOS))
        elif intencion == "despedida" or texto.lower() == "salir":
            print("Tikky:", random.choice(DESPEDIDAS))
            break
        else:
            i, sim = tikky.buscar(texto)
            if sim >= UMBRAL:
                tikky.ultimo = i
                print(f"Tikky: {tikky.conocimiento[i]['respuesta']}  (confianza {sim:.2f})")
            else:
                tikky.ultimo = None
                print("Tikky:", random.choice(NO_SE))
                respuesta = input("Tú (enseñanza): ").strip()
                if respuesta and respuesta.lower() != "cancelar":
                    tikky.aprender(texto, respuesta)
                    print("Tikky:", random.choice(GRACIAS))


if __name__ == "__main__":
    main()