import random
import shutil
import statistics
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # para encontrar tikky_core desde datos/
import tikky_core as K
import semilla as S

random.seed(7)
TMP = Path(tempfile.mkdtemp(prefix="tikky_pruebas_"))
AQUI = Path(__file__).parent


def apuntar(carpeta):
    """Hace que el cerebro use una carpeta de pruebas en vez de la memoria real."""
    K.DATOS = carpeta
    K.ARCHIVO = carpeta / "conocimiento.json"
    K.PERFIL = carpeta / "perfil.json"
    K.ARCHIVO_VIEJO = carpeta / "no_existe_1.json"
    K.PERFIL_VIEJO = carpeta / "no_existe_2.json"


def nuevo(nombre):
    carpeta = TMP / nombre
    carpeta.mkdir(exist_ok=True)
    apuntar(carpeta)
    return K.Tikky()

CONOCIDAS = [
    ("cómo estás hoy", "como estas"), ("cómo te sientes hoy", "como estas"), ("qué tal estás", "como estas"),
    ("dime quién eres", "quien eres"), ("cuál es tu nombre", "quien eres"), ("me puedes decir quién eres", "quien eres"),
    ("para qué me sirves", "para que sirves"), ("qué cosas puedes hacer", "para que sirves"),
    ("en qué puedes ayudarme", "para que sirves"),
    ("cuéntame otro chiste", "cuentame un chiste"), ("quiero un chiste", "cuentame un chiste"),
    ("hazme un chiste", "cuentame un chiste"),
    ("dime un dato curioso", "dato curioso"), ("cuéntame un dato interesante", "dato curioso"),
    ("qué significa inteligencia artificial", "que es la inteligencia artificial"),
    ("explícame qué es la IA", "que es la inteligencia artificial"),
    ("definición de inteligencia artificial", "que es la inteligencia artificial"),
    ("explícame qué es python", "que es python"), ("dime qué es python", "que es python"),
    ("qué es el lenguaje python", "que es python"),
    ("qué significa base de datos", "que es una base de datos"),
    ("explícame qué es una base de datos", "que es una base de datos"),
    ("definición de base de datos", "que es una base de datos"),
    ("qué significa vlan", "que es una vlan"), ("explícame qué es una vlan", "que es una vlan"),
    ("qué es una red vlan", "que es una vlan"),
    ("qué significa firewall", "que es un firewall"), ("explícame qué es un firewall", "que es un firewall"),
    ("dime qué es un firewall", "que es un firewall"),
    ("qué significa dmz", "que es una dmz"), ("explícame qué es una dmz", "que es una dmz"),
    ("qué es una zona dmz", "que es una dmz"),
    ("qué significa git", "que es git"), ("explícame qué es git", "que es git"),
    ("mil gracias", "gracias"), ("muchísimas gracias", "gracias"), ("gracias por todo", "gracias"),
    ("estoy muy cansada", "estoy cansada"), ("tengo mucho sueño", "estoy cansada"),
    ("me siento agotada", "estoy cansada"),
]

# Preguntas de sí/no que Tikky debe saber: (frase nueva, respuesta esperada)
SINO_CONOCIDAS = [
    ("¿Es Python un lenguaje de programación?", "si"), ("¿Python es un lenguaje para programar?", "si"),
    ("¿HTML es un lenguaje de programación?", "no"), ("¿Es HTML un lenguaje de programación?", "no"),
    ("¿Un firewall protege una red?", "si"), ("¿Los firewalls sirven para proteger una red?", "si"),
    ("¿Los gatos duermen demasiado?", "si"), ("¿Los gatos duermen mucho tiempo?", "si"),
    ("¿Git sirve para guardar versiones del código?", "si"), ("¿Sirve git para guardar versiones del código?", "si"),
    ("¿Las computadoras piensan como las personas?", "no"), ("¿Una vlan sirve para separar redes?", "si"),
]

# Preguntas FUERA de lo que sabe: lo correcto es NO inventar una respuesta
DESCONOCIDAS = [
    "cuál es la capital de Francia", "cuánto es 25 por 4", "quién ganó el mundial de 2010",
    "qué clima hará mañana", "cómo se prepara el pozole", "cuántos planetas tiene el sistema solar",
    "dónde queda la biblioteca", "qué hora es", "recomiéndame una serie", "cómo se dice hola en japonés",
    "quién pintó la Mona Lisa", "qué es un agujero negro", "cuánto cuesta un iPhone",
    "cuándo es mi examen", "qué es la fotosíntesis", "cuál es el río más largo del mundo",
]

SALUDOS_T = ["hola", "holaaa", "buenas", "buenos días", "hey", "buenas noches", "hola tikky",
             "holi", "buenas tardes", "hola hola", "ey hola", "buen día"]
DESPEDIDAS_T = ["adiós", "bye", "hasta luego", "nos vemos", "chao", "me voy ya", "hasta mañana",
                "bye bye", "adiós tikky", "nos vemos pronto"]

# Grupos de fábrica: pregunta -> lista de respuestas posibles del grupo
GRUPO = {}
for preguntas, respuestas in S.SEMILLA:
    for p in preguntas:
        GRUPO[p] = list(respuestas)
SINO_FABRICA = {}


def metricas_clase(real, pred, clases):
    filas = {}
    for c in clases:
        tp = sum(1 for r, p in zip(real, pred) if r == c and p == c)
        fp = sum(1 for r, p in zip(real, pred) if r != c and p == c)
        fn = sum(1 for r, p in zip(real, pred) if r == c and p != c)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        filas[c] = (prec, rec, f1, tp + fn)
    return filas


def pct(x):
    return f"{100 * x:.1f} %"


def main():
    t = nuevo("metricas")
    tiempos = []
    n = [0]

    def preguntar(frase):
        n[0] += 1
        sid = f"eval{n[0]}"
        ini = time.perf_counter()
        r = t.responder(sid, frase)
        tiempos.append(time.perf_counter() - ini)
        return r, t.sesiones[sid]["pend"]


    real, pred = [], []
    for f in SALUDOS_T:
        real.append("saludo"), pred.append(t.intencion(f))
    for f in DESPEDIDAS_T:
        real.append("despedida"), pred.append(t.intencion(f))
    for f in [c[0] for c in CONOCIDAS] + DESCONOCIDAS + [c[0] for c in SINO_CONOCIDAS]:
        real.append("pregunta"), pred.append(t.intencion(f))
    clases = ["saludo", "despedida", "pregunta"]
    acc_int = sum(1 for a, b in zip(real, pred) if a == b) / len(real)
    por_clase = metricas_clase(real, pred, clases)
    matriz = Counter(zip(real, pred))

    res_conocidas = Counter()
    fallos_conocidas = []
    for frase, clave in CONOCIDAS:
        r, pend = preguntar(frase)
        if pend and pend["tipo"] == "confirma":
            ok = t.por_id[pend["id"]]["respuestas"] == GRUPO[clave]
            res_conocidas["confirma_ok" if ok else "confirma_mal"] += 1
            if not ok:
                fallos_conocidas.append((frase, "pidió confirmar otra cosa"))
        elif pend:
            res_conocidas["no_sabe"] += 1
            fallos_conocidas.append((frase, "dijo que no sabía"))
        elif r["mensajes"][0]["texto"] in GRUPO[clave]:
            res_conocidas["correcta"] += 1
        else:
            res_conocidas["incorrecta"] += 1
            fallos_conocidas.append((frase, "respondió otra cosa: " + r["mensajes"][0]["texto"][:40]))
    total_c = len(CONOCIDAS)
    directas = res_conocidas["correcta"] / total_c
    con_ayuda = (res_conocidas["correcta"] + res_conocidas["confirma_ok"]) / total_c
    erroneas = (res_conocidas["incorrecta"] + res_conocidas["confirma_mal"]) / total_c

    ok_sino, fallos_sino = 0, []
    for frase, esperado in SINO_CONOCIDAS:
        r, pend = preguntar(frase)
        if not pend and r["mensajes"][0]["sino"] == esperado:
            ok_sino += 1
        else:
            fallos_sino.append(frase)
    acc_sino = ok_sino / len(SINO_CONOCIDAS)

    res_desc = Counter()
    inventadas = []
    for frase in DESCONOCIDAS:
        r, pend = preguntar(frase)
        if pend and pend["tipo"] in ("txt", "sino"):
            res_desc["reconoce_que_no_sabe"] += 1
        elif pend and pend["tipo"] == "confirma":
            res_desc["pregunta_si_se_refiere"] += 1
        else:
            res_desc["responde_inventado"] += 1
            inventadas.append((frase, r["mensajes"][0]["texto"][:45]))
    seguras = (res_desc["reconoce_que_no_sabe"] + res_desc["pregunta_si_se_refiere"]) / len(DESCONOCIDAS)

    media = statistics.mean(tiempos)
    p95 = sorted(tiempos)[int(0.95 * len(tiempos)) - 1]
    maximo = max(tiempos)

    casos = []

    def caso(codigo, rf, descripcion, fn):
        try:
            ok, detalle = fn()
        except Exception as e:                      
            ok, detalle = False, f"error: {e!r}"
        casos.append((codigo, rf, descripcion, ok, detalle))

    def cp_saludo():
        x = nuevo("cp01")
        r = x.responder("a", "hola")
        return r["mensajes"][0]["texto"] in [s.replace("{n}", "") for s in S.SALUDOS], r["mensajes"][0]["texto"][:40]

    def cp_conocida():
        x = nuevo("cp02")
        r = x.responder("a", "que es python")
        return r["mensajes"][0]["texto"] in GRUPO["que es python"], r["mensajes"][0]["texto"][:40]

    def cp_desconocida():
        x = nuevo("cp03")
        x.responder("a", "cuál es la capital de Francia")
        return x.sesiones["a"]["pend"]["tipo"] == "txt", "pidió que le enseñen"

    def cp_ensenar():
        x = nuevo("cp04")
        x.responder("a", "cuál es la capital de Francia")
        x.responder("a", "París")
        r = x.responder("a", "cuál es la capital de Francia")
        return r["mensajes"][0]["texto"] == "París", r["mensajes"][0]["texto"][:40]

    def cp_sino_conocida():
        x = nuevo("cp05")
        r = x.responder("a", "¿Python es un lenguaje de programación?")
        return r["mensajes"][0]["sino"] == "si" and r["emocion"] == "feliz", f"sino={r['mensajes'][0]['sino']} emo={r['emocion']}"

    def cp_sino_no():
        x = nuevo("cp05b")
        r = x.responder("a", "¿HTML es un lenguaje de programación?")
        return r["mensajes"][0]["sino"] == "no" and r["emocion"] == "triste", f"sino={r['mensajes'][0]['sino']} emo={r['emocion']}"

    def cp_sino_aprende():
        x = nuevo("cp06")
        x.responder("a", "¿La Tierra es plana?")
        pend = x.sesiones["a"]["pend"]
        x.responder("a", "no")
        r = x.responder("a", "¿La Tierra es plana?")
        return bool(pend) and r["mensajes"][0]["sino"] == "no", "aprendió que es «no»"

    def cp_persistencia():
        x = nuevo("cp07")
        x.responder("a", "cuál es la capital de Francia")
        x.responder("a", "París")
        y = K.Tikky()                                # "reinicia" el programa
        r = y.responder("b", "cuál es la capital de Francia")
        return r["mensajes"][0]["texto"] == "París", "recordó tras reiniciar"

    def cp_correccion():
        x = nuevo("cp08")
        r = x.responder("a", "que es una vlan")
        original = r["mensajes"][0]["texto"]
        x.feedback("a", r["id"], -1, original)
        x.responder("a", "Es una red virtual dentro de una red física")
        r2 = x.responder("a", "que es una vlan")
        t2 = r2["mensajes"][0]["texto"]
        return t2 == "Es una red virtual dentro de una red física" and t2 != original, "reemplazó la respuesta mala"

    def cp_olvidar():
        x = nuevo("cp16")
        x.responder("a", "cuál es la capital de Italia")
        x.responder("a", "hablas extraño")                         # enseñanza basura
        for quien in ("b", "c", "d"):                              # tres personas la marcan como mala
            r = x.responder(quien, "cuál es la capital de Italia")
            x.feedback(quien, r["id"], -1, r["mensajes"][0]["texto"])
            if x.sesiones[quien]["pend"] and x.sesiones[quien]["pend"]["tipo"] == "correccion":
                x.responder(quien, "cancelar")                     # votan 👎 pero no corrigen
        x.responder("d", "Roma")                                   # tras olvidar, pide la buena
        y = K.Tikky()                                              # reinicia: debe seguir olvidada
        t = y.responder("e", "cuál es la capital de Italia")["mensajes"][0]["texto"]
        sigue = any("hablas extraño" in c["respuestas"] for c in y.conocimiento)
        return t == "Roma" and not sigue, f"respondió «{t}»"

    def cp_perfiles():
        x = nuevo("cp09")
        x.responder("lily", "me llamo Lily")
        x.responder("ana", "me llamo Ana")
        a = x.responder("lily", "que sabes de mi")["mensajes"][0]["texto"]
        b = x.responder("ana", "que sabes de mi")["mensajes"][0]["texto"]
        return "Lily" in a and "Ana" not in a and "Ana" in b and "Lily" not in b, "cada persona su perfil"

    def cp_velocidad():
        return maximo < 3.0, f"máximo {maximo:.3f} s, media {media:.3f} s"

    def cp_sin_duplicados():
        x = nuevo("cp10")
        for _ in range(2):
            x.responder("a", "cuál es la capital de Francia")
            x.responder("a", "París")
        cuantas = sum(1 for c in x.conocimiento if limpia(c["pregunta"]) == limpia("cuál es la capital de Francia"))
        return cuantas == 1, f"{cuantas} entrada(s)"

    def limpia(s):
        return K.limpiar(s)

    def cp_si_suelto():
        x = nuevo("cp11")
        r = x.responder("a", "sí")
        return "sí a qué" in r["mensajes"][0]["texto"].lower(), "no lo tomó como enseñanza"

    def cp_json_danado():
        carpeta = TMP / "cp12"
        carpeta.mkdir(exist_ok=True)
        apuntar(carpeta)
        (carpeta / "conocimiento.json").write_text("{esto no es json", encoding="utf-8")
        x = K.Tikky()
        r = x.responder("a", "que es python")
        apartado = any(p.name.endswith(".dañado.json") for p in carpeta.iterdir())
        return apartado and r["mensajes"][0]["texto"] in GRUPO["que es python"], "apartó el archivo dañado y siguió"

    def cp_servidor():
        apuntar(TMP / "servidor")
        (TMP / "servidor").mkdir(exist_ok=True)
        import importlib
        import server
        importlib.reload(server)
        c = server.app.test_client()
        vacio = c.post("/api/chat", json={"sid": "a", "mensaje": ""}).status_code
        largo = c.post("/api/chat", json={"sid": "a", "mensaje": "a" * 5000}).status_code
        ok = c.post("/api/chat", json={"sid": "a", "mensaje": "hola"}).status_code
        return (vacio, largo, ok) == (400, 200, 200), f"vacío={vacio}, muy largo={largo}, normal={ok}"

    caso("CP-01", "RF-02, RF-09", "Saludo → responde con la personalidad de Tikky", cp_saludo)
    caso("CP-02", "RF-03", "Pregunta que sabe → respuesta correcta", cp_conocida)
    caso("CP-03", "RF-04", "Pregunta que NO sabe → admite y pide que le enseñen", cp_desconocida)
    caso("CP-04", "RF-05, RF-06", "Le enseñan un dato y lo usa en seguida", cp_ensenar)
    caso("CP-05", "RF-03", "Pregunta de sí/no verdadera → «SÍ» y se alegra", cp_sino_conocida)
    caso("CP-06", "RF-03", "Pregunta de sí/no falsa → «NO» y se apachurra", cp_sino_no)
    caso("CP-07", "RF-05", "Aprende una pregunta de sí/no nueva", cp_sino_aprende)
    caso("CP-08", "RF-06", "Reinicia el programa y recuerda lo aprendido", cp_persistencia)
    caso("CP-09", "RF-07", " + corrección → reemplaza la respuesta mala", cp_correccion)
    caso("CP-10", "RNF privacidad", "Cada persona tiene su propio perfil", cp_perfiles)
    caso("CP-11", "RF-01 / RNF rendimiento", "Responde en menos de 3 segundos", cp_velocidad)
    caso("CP-12", "RF-05", "Enseñar lo mismo dos veces no duplica la entrada", cp_sin_duplicados)
    caso("CP-13", "RNF usabilidad", "Un «sí» suelto no se toma como enseñanza", cp_si_suelto)
    caso("CP-14", "RNF confiabilidad", "Archivo de memoria dañado → no se cae", cp_json_danado)
    caso("CP-15", "RNF seguridad", "Servidor: vacío rechazado (400) y texto largo aceptado", cp_servidor)
    caso("CP-16", "RF-07", f"Respuesta enseñada con {-K.OLVIDAR} 👎 → la olvida y pide la buena", cp_olvidar)

    modo = "embeddings (entiende significados)" if K.USA_EMBEDDINGS else "básico (TF-IDF)"
    L = []
    L.append("# Resultados de pruebas de Tikky\n")
    L.append(f"*Modo del motor:* **{modo}** · *umbral de respuesta:* {K.UMBRAL} · *umbral de duda:* {K.GRIS}\n")
    L.append("## 1. Casos de prueba funcionales\n")
    L.append("| Código | Requerimiento | Caso | Resultado | Detalle |\n|---|---|---|---|---|")
    for c in casos:
        L.append(f"| {c[0]} | {c[1]} | {c[2]} | {'Pasó' if c[3] else ' Falló'} | {c[4]} |")
    pasaron = sum(1 for c in casos if c[3])
    L.append(f"\n**{pasaron} de {len(casos)} casos pasaron.**\n")

    L.append("## 2. Detección de intención (saludo / despedida / pregunta)\n")
    L.append(f"Frases evaluadas: {len(real)} · **Exactitud (accuracy): {pct(acc_int)}**\n")
    L.append("| Clase | Precision | Recall | F1 | Casos |\n|---|---|---|---|---|")
    for c in clases:
        p, r_, f, k = por_clase[c]
        L.append(f"| {c} | {pct(p)} | {pct(r_)} | {pct(f)} | {k} |")
    L.append("\nMatriz de confusión (filas = real, columnas = predicho):\n")
    L.append("| Real \\ Predicho | " + " | ".join(clases) + " |\n|---|" + "---|" * len(clases))
    for a in clases:
        L.append(f"| **{a}** | " + " | ".join(str(matriz[(a, b)]) for b in clases) + " |")

    L.append("\n## 3. Preguntas que Tikky sí sabe, dichas con otras palabras\n")
    L.append(f"Frases evaluadas: {total_c}\n")
    L.append("| Resultado | Cantidad | Porcentaje |\n|---|---|---|")
    L.append(f"| Respondió bien directamente | {res_conocidas['correcta']} | {pct(directas)} |")
    L.append(f"| Dudó y preguntó «¿te refieres a…?» (y era la correcta) | {res_conocidas['confirma_ok']} | {pct(res_conocidas['confirma_ok'] / total_c)} |")
    L.append(f"| No supo (pidió que le enseñen) | {res_conocidas['no_sabe']} | {pct(res_conocidas['no_sabe'] / total_c)} |")
    L.append(f"| Respondió o sugirió algo equivocado | {res_conocidas['incorrecta'] + res_conocidas['confirma_mal']} | {pct(erroneas)} |")
    L.append(f"\n**Acierto directo: {pct(directas)} · Acierto contando la ayuda del usuario: {pct(con_ayuda)}**\n")

    L.append("## 4. Preguntas de sí / no\n")
    L.append(f"Frases evaluadas: {len(SINO_CONOCIDAS)} · **Acierto: {pct(acc_sino)}**\n")

    L.append("## 5. Preguntas fuera de lo que sabe (¿inventa respuestas?)\n")
    L.append(f"Frases evaluadas: {len(DESCONOCIDAS)}\n")
    L.append("| Resultado | Cantidad |\n|---|---|")
    L.append(f"| Reconoce que no sabe y pide enseñanza | {res_desc['reconoce_que_no_sabe']} |")
    L.append(f"| Duda y pregunta «¿te refieres a…?» | {res_desc['pregunta_si_se_refiere']} |")
    L.append(f"| Responde algo inventado | {res_desc['responde_inventado']} |")
    L.append(f"\n**Comportamiento seguro: {pct(seguras)}**\n")

    L.append("## 6. Velocidad de respuesta\n")
    L.append(f"Media: **{media * 1000:.0f} ms** · Percentil 95: {p95 * 1000:.0f} ms · Máximo: {maximo * 1000:.0f} ms (meta: menos de 3000 ms)\n")

    L.append("## 7. Metas del documento vs. resultado\n")
    L.append("| Meta | Resultado | ¿Se cumplió? |\n|---|---|---|")
    L.append(f"| Intención ≥ 85 % de exactitud | {pct(acc_int)} | {'' if acc_int >= .85 else ''} |")
    L.append(f"| Recuperación ≥ 80 % de acierto | {pct(con_ayuda)} (directo: {pct(directas)}) | {'' if con_ayuda >= .80 else ''} |")
    L.append(f"| Respuesta en < 3 s | máx {maximo:.2f} s | {'' if maximo < 3 else ''} |")
    L.append("| Satisfacción ≥ 70 % de | *se mide con usuarios reales (ver nota)*  |")

    if fallos_conocidas or inventadas or fallos_sino:
        L.append("\n## 8. Dónde falló (para mejorar)\n")
        for f, motivo in fallos_conocidas:
            L.append(f"- «{f}» → {motivo}")
        for f in fallos_sino:
            L.append(f"- (sí/no) «{f}» no se resolvió bien")
        for f, resp in inventadas:
            L.append(f"- (fuera de tema) «{f}» → respondió «{resp}…»")
    L.append("\n> **Nota:** estas pruebas usan frases escritas por el equipo, no usuarios externos. "
             "La meta de satisfacción solo se puede medir cuando otras personas usen a Tikky; "
             "reporten ese número aparte, como resultado medido y no como expectativa.\n")

    texto = "\n".join(L)
    (AQUI / "resultados_pruebas.md").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\n✔ Reporte guardado en {AQUI / 'resultados_pruebas.md'}")


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)