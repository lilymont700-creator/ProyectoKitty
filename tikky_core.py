import json
import os
import random
import re
import threading
import unicodedata
from datetime import datetime
from pathlib import Path

import numpy as np

import semilla as S

BASE = Path(__file__).parent
DATOS = BASE / "datos"
DATOS.mkdir(exist_ok=True)
ARCHIVO = DATOS / "conocimiento.json"
PERFIL = DATOS / "perfil.json"
ARCHIVO_VIEJO = BASE / "conocimiento_v2.json"
PERFIL_VIEJO = BASE / "perfil.json"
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
DUPLICADO = 0.92
OLVIDAR = -3      # con estos puntos (suma de 👍 y 👎), una respuesta ENSEÑADA se borra sola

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


def es_sino(texto):
    """¿Parece una pregunta de sí o no?"""
    t = limpiar(texto)
    if "?" in texto or "¿" in texto:
        return t.startswith(S.INICIOS_SINO) or t.endswith(" o no") or t.endswith(" verdad")
    return t.endswith(" o no") or t.startswith(("es ", "son ", "puedo ", "se puede"))


def _si_no(texto):
    n = limpiar(texto)
    if re.match(r"^(si|s|claro|yes|aja|dale|correcto|exacto)\b", n):
        return "si"
    if re.match(r"^(no|n|nop|nel|negativo)\b", n):
        return "no"
    return None


# ---------- Archivos (escritura segura) ----------
def leer(path, defecto):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return defecto
    except json.JSONDecodeError:
        # archivo dañado: lo apartamos para no perderlo y seguimos con memoria limpia
        path.replace(path.with_suffix(".dañado.json"))
        return defecto


def escribir(path, datos):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)   # nunca queda a medias


def _respuesta(msgs, emocion="neutral", opciones=None, eid=None):
    if isinstance(msgs, str):
        msgs = [msgs]
    msgs = [m if isinstance(m, dict) else {"texto": m, "sino": None} for m in msgs]
    return {"mensajes": msgs, "emocion": emocion, "opciones": opciones or [], "id": eid}


OPC_SINO = [{"texto": "Sí", "enviar": "sí"}, {"texto": "No", "enviar": "no"}]


class Tikky:
    def __init__(self):
        self.lock = threading.RLock()
        self.perfiles = self._cargar_perfiles()   # {sid: {"nombre":..., "datos":{...}}}
        self.conocimiento = self._cargar()
        self._ejemplos_int = [(f, k) for k, fs in S.INTENCIONES.items() for f in fs]
        self.idx_int = Indice([f for f, _ in self._ejemplos_int])
        self._reindexar()
        self.sesiones = {}

    # ----- Memoria -----
    def _cargar(self):
        datos = leer(ARCHIVO, None)
        if datos is None:
            datos = self._migrar_viejo()
        vistos, limpios = set(), []
        for c in datos:                      
            if "respuestas" not in c:
                c["respuestas"] = [c.pop("respuesta")] if "respuesta" in c else []
            c.setdefault("tipo", "texto")
            c.setdefault("puntos", 0)
            c.setdefault("usos", 0)
            c.setdefault("explica", "")
            c.setdefault("origen", "usuario")
            if c["pregunta"] not in vistos and c["respuestas"]:
                vistos.add(c["pregunta"])
                limpios.append(c)
        for preguntas, respuestas in S.SEMILLA:          
            for p in preguntas:
                if p not in vistos:
                    vistos.add(p)
                    limpios.append({"pregunta": p, "respuestas": list(respuestas), "tipo": "texto",
                                    "puntos": 0, "usos": 0, "explica": "", "origen": "semilla"})
        for p, valor, explica in S.SEMILLA_SINO:
            if p not in vistos:
                vistos.add(p)
                limpios.append({"pregunta": p, "respuestas": [valor], "tipo": "sino", "puntos": 0,
                                "usos": 0, "explica": explica, "origen": "semilla"})
        siguiente = max([c.get("id", 0) for c in limpios] + [0]) + 1
        for c in limpios:
            if "id" not in c:
                c["id"] = siguiente
                siguiente += 1
        self._sig_id = siguiente   # nunca se reusa un id, aunque se borre una entrada
        escribir(ARCHIVO, limpios)
        return limpios

    def _nuevo_id(self):
        self._sig_id += 1
        return self._sig_id - 1

    def _migrar_viejo(self):
        """Trae lo que ya le enseñaste en las versiones de consola."""
        viejo = leer(ARCHIVO_VIEJO, [])
        de_fabrica = {p for ps, _ in S.SEMILLA for p in ps} | {p for p, _, _ in S.SEMILLA_SINO}
        for c in viejo:
            c["origen"] = "semilla" if c.get("pregunta") in de_fabrica else "usuario"
        return viejo

    def _guardar(self):
        escribir(ARCHIVO, self.conocimiento)

    def _reindexar(self):
        self.por_id = {c["id"]: c for c in self.conocimiento}
        self.idx = Indice([c["pregunta"] for c in self.conocimiento])

    # ----- Perfiles (uno por persona) -----
    def _cargar_perfiles(self):
        datos = leer(PERFIL, {})
        viejo = not isinstance(datos, dict) or ("nombre" in datos and not isinstance(datos["nombre"], dict))
        if viejo:
            # Formato antiguo: UN perfil compartido por todos. No sabemos de quién es,
            # así que lo apartamos (sin borrarlo) y empezamos con perfiles separados.
            escribir(PERFIL.with_name("perfil.anterior.json"), datos)
            datos = {}
            escribir(PERFIL, datos)
        return datos

    def _sesion(self, sid):
        if sid not in self.sesiones:
            perfil = self.perfiles.get(sid) or {}
            perfil.setdefault("nombre", None)
            perfil.setdefault("datos", {})
            self.sesiones[sid] = {"pend": None, "turnos": 0, "ultima": None, "sid": sid, "perfil": perfil}
        return self.sesiones[sid]

    def _guardar_perfil(self, ses):
        self.perfiles[ses["sid"]] = ses["perfil"]   # solo se guarda quien ya dijo algo de sí
        escribir(PERFIL, self.perfiles)

    def contar_aprendidas(self):
        return sum(1 for c in self.conocimiento if c["origen"] == "usuario")

    def estado(self):
        return {"modo": "embeddings" if USA_EMBEDDINGS else "basico",
                "entradas": len(self.conocimiento), "aprendidas": self.contar_aprendidas()}

    # ----- Entender y buscar -----
    @staticmethod
    def nombre(ses):
        n = ses["perfil"]["nombre"]
        return f", {n}" if n else ""

    def decir(self, ses, plantilla):
        return plantilla.replace("{n}", self.nombre(ses))

    def intencion(self, texto):
        s = self.idx_int.sim(texto)
        i = int(np.argmax(s))
        return self._ejemplos_int[i][1] if s[i] >= (0.75 if USA_EMBEDDINGS else 0.6) else "pregunta"

    def buscar(self, texto):
        sims = self.idx.sim(texto)
        extra = np.array([0.03 * c["puntos"] + (0.05 if c["origen"] == "usuario" else 0)
                          for c in self.conocimiento])
        i = int(np.argmax(sims + extra))
        return self.conocimiento[i], float(sims[i])

    # ----- Aprender -----
    def aprender(self, pregunta, respuesta, tipo="texto"):
        """Guarda lo que le enseñan. Si ya existía casi igual, lo mejora en vez de duplicar."""
        e, sim = self.buscar(pregunta)
        if sim >= DUPLICADO and e["tipo"] == tipo:
            if tipo == "sino":
                e["respuestas"] = [respuesta]
            elif respuesta not in e["respuestas"]:
                e["respuestas"].append(respuesta)
        else:
            self.conocimiento.append({
                "id": self._nuevo_id(), "pregunta": pregunta.strip(), "respuestas": [respuesta],
                "tipo": tipo, "puntos": 0, "usos": 0, "explica": "", "origen": "usuario",
                "creado": datetime.now().isoformat(timespec="seconds")})
        self._guardar()
        self._reindexar()

    def _alias(self, texto, e):
        """Si confirmaste «sí, me refería a X», aprende que TU forma de preguntar significa X."""
        if any(c["pregunta"] == texto for c in self.conocimiento):
            return
        self.conocimiento.append({
            "id": self._nuevo_id(), "pregunta": texto.strip(), "respuestas": list(e["respuestas"]),
            "tipo": e["tipo"], "puntos": 0, "usos": 0, "explica": e["explica"], "origen": "usuario",
            "alias_de": e["id"], "creado": datetime.now().isoformat(timespec="seconds")})
        self._guardar()
        self._reindexar()

    def _corregir(self, ses, e, mejor, mal):
        if e["tipo"] == "sino":
            v = _si_no(mejor)
            if v:
                e["respuestas"] = [v]
        else:
            if mejor not in e["respuestas"]:
                e["respuestas"].append(mejor)
            if len(e["respuestas"]) > 1:
                e["respuestas"] = [r for r in e["respuestas"]
                                   if r == mejor or (r != mal and self.decir(ses, r) != mal)] or [mejor]
        e["puntos"] = max(e["puntos"], 0)   # ya corregida: empieza de nuevo, sin arrastrar los 👎
        self._guardar()

    def _olvidar(self, e):
        """Borra una respuesta enseñada que la gente marcó como mala varias veces
        (y los sinónimos que apuntaban a ella, que copiaban la misma respuesta)."""
        self.conocimiento = [c for c in self.conocimiento
                             if c["id"] != e["id"] and c.get("alias_de") != e["id"]]
        self._guardar()
        self._reindexar()

    @staticmethod
    def _buscar_nombre(texto):
        return (re.search(r"\b(?:me llamo|mi nombre es)\s+([A-Za-zÁÉÍÓÚáéíóúñÑ]+)", texto, re.I)
                or re.search(r"\bsoy\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", texto))

    def _detectar_nombre(self, ses, texto):
        m = self._buscar_nombre(texto)
        if m:
            ses["perfil"]["nombre"] = m.group(1).capitalize()
            self._guardar_perfil(ses)
            return True
        return False

    def _que_sabe_de_ti(self, ses):
        perfil = ses["perfil"]
        partes = []
        if perfil["nombre"]:
            partes.append(f"te llamas {perfil['nombre']}")
        etiquetas = {"comida": "tu comida favorita es", "musica": "te gusta escuchar",
                     "estudio": "estudias", "hobby": "en tu tiempo libre te gusta"}
        partes += [f"{etiquetas[k]} {v}" for k, v in perfil["datos"].items() if k in etiquetas]
        if not partes:
            return "Todavía casi nada ¡Cuéntame de ti!"
        return "Sé que " + "; ".join(partes) + ". ¡Y quiero saber más!"

    # ----- Responder -----
    def _contestar(self, ses, e):
        e["usos"] += 1
        self._guardar()
        if e["tipo"] == "sino":
            si = e["respuestas"][0] == "si"
            texto = e["explica"] or random.choice(S.SI_FRASES if si else S.NO_FRASES)
            return [{"texto": texto, "sino": "si" if si else "no"}], ("feliz" if si else "triste")
        distintas = [r for r in e["respuestas"] if r != ses["ultima"]] or e["respuestas"]
        ses["ultima"] = random.choice(distintas)
        return [{"texto": self.decir(ses, ses["ultima"]), "sino": None}], "neutral"

    def _extras(self, ses, msgs):
        """Hace a Tikky más activa: a veces pregunta de vuelta o te pregunta algo de ti."""
        opciones = []
        if random.random() < 0.3:
            msgs.append({"texto": random.choice(S.SEGUIDAS), "sino": None})
        if ses["turnos"] % 5 == 0:
            faltan = [(k, q) for k, q in S.CURIOSAS if k not in ses["perfil"]["datos"]]
            if faltan:
                clave, pregunta = random.choice(faltan)
                ses["pend"] = {"tipo": "curiosa", "clave": clave}
                msgs.append({"texto": pregunta, "sino": None})
                opciones = [{"texto": "Saltar", "enviar": "saltar"}]
        return opciones

    def bienvenida(self, sid="anon"):
        with self.lock:
            ses = self._sesion(sid)
        return _respuesta(self.decir(ses, random.choice(S.BIENVENIDAS)), "feliz", [
            {"texto": "¿Python es un lenguaje?", "enviar": "¿Python es un lenguaje de programación?"},
            {"texto": "¿Los gatos duermen mucho?", "enviar": "¿Los gatos duermen mucho?"},
            {"texto": "Cuéntame un chiste", "enviar": "Cuéntame un chiste"}])

    def responder(self, sid, texto):
        with self.lock:
            return self._responder(self._sesion(sid), texto.strip())

    def feedback(self, sid, eid, voto, texto_mostrado=""):
        with self.lock:
            ses = self._sesion(sid)
            e = self.por_id.get(eid)
            if not e:
                return _respuesta("Mmm, no encuentro esa respuesta", "confusa")
            e["puntos"] += 1 if voto > 0 else -1
            self._guardar()
            if voto > 0:
                return _respuesta("¡Gracias!", "ronronea")
            if e["origen"] == "usuario" and e["puntos"] <= OLVIDAR:
                self._olvidar(e)
                ses["pend"] = {"tipo": e["tipo"] if e["tipo"] == "sino" else "txt", "q": e["pregunta"]}
                return _respuesta("Varias personas me dijeron que esa respuesta estaba mal, así que ya la olvidé. "
                                  "¿Me enseñas la buena? (o «cancelar»)", "triste",
                                  OPC_SINO if e["tipo"] == "sino" else None)
            ses["pend"] = {"tipo": "correccion", "id": eid, "mal": texto_mostrado}
            if e["tipo"] == "sino":
                return _respuesta("Uy, perdón ¿Entonces cuál es la respuesta correcta?", "triste", OPC_SINO)
            return _respuesta("Uy, perdón ¿Cómo debía responder? (o «cancelar»)", "triste")

    def _responder(self, ses, texto):
        n = limpiar(texto)

        # 1) ¿Estamos en medio de algo (enseñar, confirmar, corregir...)?
        p = ses["pend"]
        if p:
            if n.startswith("cancelar") or n == "saltar":
                ses["pend"] = None
                return _respuesta("¡Sin problema!", "neutral")
            t = p["tipo"]
            if t == "txt":
                ses["pend"] = None
                self.aprender(p["q"], texto)
                return _respuesta(random.choice(S.GRACIAS_APRENDER), "ronronea")
            if t == "sino":
                v = _si_no(texto)
                if v is None:
                    return _respuesta("Respóndeme sí o no (o «cancelar»)", "confusa", OPC_SINO)
                ses["pend"] = None
                self.aprender(p["q"], v, "sino")
                return _respuesta(random.choice(S.GRACIAS_APRENDER), "ronronea")
            if t == "confirma":
                v = _si_no(texto)
                if v == "si":
                    ses["pend"] = None
                    e = self.por_id[p["id"]]
                    self._alias(p["q"], e)
                    msgs, emo = self._contestar(ses, e)
                    return _respuesta(msgs, emo, eid=e["id"])
                if v == "no":
                    ses["pend"] = {"tipo": "txt", "q": p["q"]}
                    return _respuesta("Ay, entonces no lo sé ¿Me enseñas? Escribe la respuesta (o «cancelar»)", "triste")
                ses["pend"] = None            # escribió otra cosa: lo tratamos como mensaje nuevo
            elif t == "curiosa":
                ses["pend"] = None
                es_otra_cosa = ("?" in texto or "¿" in texto or self._buscar_nombre(texto)
                                or (_si_no(texto) and len(n.split()) <= 2))
                if not es_otra_cosa:       # si preguntó algo o dijo su nombre, sigue la charla normal
                    ses["perfil"]["datos"][p["clave"]] = texto
                    self._guardar_perfil(ses)
                    return _respuesta("¡Anotado!Me encanta saber eso de ti", "ronronea")
            elif t == "correccion":
                ses["pend"] = None
                e = self.por_id.get(p["id"])
                if e:
                    self._corregir(ses, e, texto, p.get("mal", ""))
                return _respuesta(random.choice(S.GRACIAS_APRENDER), "ronronea")

        # Un "sí" o "no" suelto, sin que haya preguntado nada, no es algo que aprender
        if _si_no(texto) and len(n.split()) <= 2:
            return _respuesta("Mmm, ¿sí a qué?Cuéntame un poquito más", "confusa")

        # 2) Cosas personales
        if self._detectar_nombre(ses, texto):
            return _respuesta(f"¡Mucho gusto, {ses['perfil']['nombre']}! Ya no se me olvida", "feliz")
        if "que sabes de mi" in n:
            return _respuesta(self._que_sabe_de_ti(ses), "feliz")

        # 3) Saludo / despedida / pregunta
        ses["turnos"] += 1
        intencion = self.intencion(texto)
        if intencion == "saludo":
            return _respuesta(self.decir(ses, random.choice(S.SALUDOS)), "feliz")
        if intencion == "despedida":
            return _respuesta(self.decir(ses, random.choice(S.DESPEDIDAS)), "feliz")

        e, sim = self.buscar(texto)
        if sim >= UMBRAL:
            msgs, emo = self._contestar(ses, e)
            opciones = self._extras(ses, msgs)
            return _respuesta(msgs, emo, opciones, eid=e["id"])
        if sim >= GRIS and not es_sino(texto):
            ses["pend"] = {"tipo": "confirma", "q": texto, "id": e["id"]}
            return _respuesta(f"Mmm, ¿te refieres a «{e['pregunta']}»?", "confusa", OPC_SINO)
        if es_sino(texto):
            ses["pend"] = {"tipo": "sino", "q": texto}
            return _respuesta("Esa es de sí o no, pero aún no sé la respuesta ¿Es sí o no?", "confusa", OPC_SINO)
        ses["pend"] = {"tipo": "txt", "q": texto}
        return _respuesta(random.choice(S.NO_SE), "triste")