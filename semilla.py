BIENVENIDAS = [
    "¡Miau{n}! Aquí para servirte. ¿Cómo estás? Pregúntame algo de sí o no, ¡o tócame!",
]
SALUDOS = [
    "¡Miau{n}! Aquí para servirte. ¿Cómo estás? ¿Qué aprendemos hoy?",
    "¡Holaaa{n}! *se apachurra de la emoción* ¿En qué te ayudo?",
    "¡Miaaau{n}! Qué bueno que llegaste, ya te estaba esperando. ¿Cómo estás?",
]
DESPEDIDAS = [
    "¡Hasta pronto{n}! Me quedo con todo lo que me enseñaste. Miau~",
    "¡Bye bye{n}! Vuelve pronto, ¡te esperaré hecha bolita!",
]
NO_SE = [
    "Mmm, eso no lo sé todavía ¿Me enseñas? Escribe la respuesta (o «cancelar»)",
    "¡Miau! Aún no sé eso ¿Qué debería responder? (o «cancelar»)",
    "Esa me ganó Pero puedo aprenderla: ¿qué respondo? (o «cancelar»)",
]
GRACIAS_APRENDER = [
    "¡Miau, aprendí algo nuevo! ",
    "¡Guardado! Ya soy más lista gracias a ti",
    "¡Anotadísimo! La próxima ya me la sé",
]
SEGUIDAS = [
    "¿Quieres otro dato curioso o un chiste? ",
    "¿Y tú qué sabes de esto? ¡Enséñame! ",
    "¿Algo más en lo que te sirva? ",
    "Pregúntame lo que quieras, ¡tengo energía de gatita! ",
]
CURIOSAS = [
    ("comida", "Oye, quiero conocerte mejor ¿Cuál es tu comida favorita? (los gatos amamos el atún )"),
    ("musica", "Cambio de tema: ¿qué música te gusta escuchar? 🎧"),
    ("estudio", "¿Qué estás estudiando? "),
    ("hobby", "¿Qué te gusta hacer en tu tiempo libre? "),
]
SI_FRASES = ["¡SÍÍÍ!", "¡Sí, sí, sí! ", "¡Claro que sí! ", "¡Miau, sí!"]
NO_FRASES = ["Nooo...", "Mmm, no ", "Nop, nop ", "Me temo que no "]

INTENCIONES = {
    "saludo": ["hola", "buenas", "hey", "buenos dias", "holi", "buenas tardes", "buenas noches"],
    "despedida": ["adios", "bye", "hasta luego", "nos vemos", "chao", "me voy", "salir"],
}

INICIOS_SINO = ("es ", "son ", "puedo ", "se puede", "puede ", "existe", "existen", "tiene ",
                "sirve", "hay ", "vale la pena", "debo ", "esta ", "estan ", "funciona",
                "eres ", "te gusta", "sabes ", "los ", "las ", "un ", "una ", "el ", "la ")
SEMILLA = [
    # Charla casual
    (["como estas", "como esta", "como te sientes", "como te va", "que tal tu dia", "como andas"],
     ["¡Muy bien, aquí para servirte! ¿Y tú cómo estás?", "¡Feliz porque estás aquí! 🐾 ¿Cómo va tu día?",
      "¡Con ganas de jugar y aprender!  ¿Y tú, cómo te sientes?"]),
    (["que haces", "en que andas", "que estas haciendo"],
     ["Estoy hecha bolita esperando que me enseñes algo nuevo ", "Persiguiendo ideas como si fueran mariposas 🦋",
      "Practicando para ser la gatita más lista del salón "]),
    (["gracias", "muchas gracias", "te lo agradezco"],
     ["¡De nada!  Miau", "¡Para eso estoy!", "¡Con gusto! 🐾"]),
    (["eres genial", "eres lista", "me caes bien", "te quiero", "eres muy linda"],
     ["¡Ay, me sonrojo! *ronronea* Tú también eres genial", "¡Qué lindo!  Sigamos aprendiendo juntas",
      "¡Gracias! Eso me da más ganas de aprender "]),
    (["cuentame un chiste", "dime un chiste", "hazme reir", "otro chiste", "chiste"],
     ["¿Por qué los programadores confunden Halloween con Navidad? Porque Oct 31 = Dec 25 ",
      "¿Qué le dice un bit a otro bit? Nos vemos en el bus ",
      "Mi código funcionó a la primera... ¡Qué sospechoso!",
      "¿Qué hace un gato frente a la computadora? ¡Vigilar al ratón! "]),
    (["dato curioso", "cuentame algo interesante", "dime un dato", "sabias que"],
     ["Los pulpos tienen tres corazones ", "El nombre de Python viene de los Monty Python, no de la serpiente 🐍",
      "El primer 'bug' fue una polilla real atrapada en una computadora en 1947 ",
      "Los gatos pasan casi 2/3 de su vida durmiendo, ¡mi estilo de vida favorito!"]),
    (["estoy cansada", "estoy cansado", "tengo sueno", "estoy agotada"],
     ["Descansar también es avanzar  Toma agua y respira, yo me acurruco aquí contigo.",
      "Date una pausita Lo que sigue se hace mejor con energía."]),
    (["estoy aburrida", "estoy aburrido", "me aburro"],
     ["¡Juguemos! Pídeme un chiste, un dato curioso o enséñame algo nuevo ",
      "¡Yo te entretengo! ¿Chiste o dato curioso? "]),
    (["estoy triste", "me siento mal", "tuve un mal dia", "estoy estresada"],
     ["Aquí estoy para escucharte  *se acurruca contigo* Y si es algo pesado, platicarlo con alguien de confianza también ayuda.",
      "Lo siento mucho  Respira hondo, un paso a la vez. ¿Quieres contarme qué pasó?"]),
    (["tengo examen", "tengo tarea", "estoy estudiando", "tengo un proyecto"],
     ["¡Tú puedes! Un pasito a la vez y te sale. ¿Quieres que repasemos algo?",
      "¡Ánimo!  Si quieres me preguntas lo que no entiendas."]),
    # Sobre Tikky
    (["quien eres", "como te llamas", "presentate"],
     ["¡Soy Tikky, una gatita que aprende de ti! ", "Me llamo Tikky y mi superpoder es aprender lo que me enseñas "]),
    (["para que sirves", "que puedes hacer", "en que me ayudas"],
     ["Aquí para servirte 🐾 Respondo preguntas, charlo contigo, contesto dudas de sí o no ¡y aprendo lo que me enseñes!",
      "Puedo contarte chistes, datos curiosos, responder dudas y aprender de ti "]),
    (["quien te creo", "quien te hizo"], ["Me creó un equipo de estudiantes con mucho cariño "]),
    (["como aprendes", "como funcionas"],
     ["Cuando no sé algo, me lo enseñas, lo guardo en mi cuadernito y lo uso después. ¡Y con mejoro mis respuestas!"]),
    # Conocimiento
    (["que es la inteligencia artificial", "que significa ia", "que es la ia"],
     ["Es hacer que las computadoras realicen tareas que normalmente requieren inteligencia humana, como entender lenguaje o aprender de datos 🤖"]),
    (["que es el aprendizaje automatico", "que es machine learning"],
     ["Es una parte de la IA donde el programa aprende patrones a partir de ejemplos en lugar de seguir reglas escritas a mano."]),
    (["que es python"], ["Python es un lenguaje de programación sencillo y muy usado en IA, web y análisis de datos "]),
    (["que es una base de datos"], ["Es un lugar organizado donde se guarda información para consultarla y modificarla fácilmente."]),
    (["que es una api"], ["Es una forma en que dos programas se comunican entre sí, por ejemplo tu página web y un servidor."]),
    (["que es html"], ["Es el lenguaje que da la estructura a las páginas web: títulos, párrafos, botones, imágenes."]),
    (["que es javascript"], ["Es el lenguaje que le da vida a las páginas web: botones que responden, animaciones, chats "]),
    (["que es una variable"], ["Es un espacio con nombre donde un programa guarda un dato para usarlo después."]),
    (["que es un algoritmo"], ["Es una serie de pasos ordenados para resolver un problema."]),
    (["que es git"], ["Es una herramienta para guardar el historial de cambios de tu código y trabajar en equipo sin pisarse el trabajo."]),
    (["que es una red neuronal"], ["Es un modelo inspirado en el cerebro: capas de 'neuronas' conectadas que aprenden a reconocer patrones."]),
    (["que es una vlan"], ["Es una red virtual que separa dispositivos de una misma red física para ordenar y proteger el tráfico."]),
    (["que es una dmz"], ["Es una zona intermedia de la red donde se colocan servidores públicos, aislada de la red interna por seguridad."]),
    (["que es un firewall"], ["Es un filtro que decide qué tráfico puede entrar o salir de una red según reglas de seguridad "]),
]

SEMILLA_SINO = [
    ("python es un lenguaje de programacion", "si", "Y de los más usados"),
    ("python es una serpiente", "no", "Bueno... también, pero en programación es un lenguaje "),
    ("html es un lenguaje de programacion", "no", "Es un lenguaje de marcado: estructura la página, pero no 'programa' lógica."),
    ("un firewall sirve para proteger una red", "si", "Filtra el tráfico según reglas "),
    ("una vlan separa redes", "si", "Separa dispositivos en redes virtuales aunque compartan cable."),
    ("los gatos ven en la oscuridad total", "no", "Ven muy bien con poquita luz, pero con oscuridad total tampoco "),
    ("los gatos duermen mucho", "si", "¡Mi pasión! "),
    ("los gatos aman el atun", "si", "Casi todos… ¡yo la primera! "),
    ("la computadora puede pensar como una persona", "no", "Todavía no, solo imita patrones. Yo incluida "),
    ("git sirve para guardar versiones del codigo", "si", "Es como una máquina del tiempo para tu código "),
]