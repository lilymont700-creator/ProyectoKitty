# Tikky 🐱

Tikky es una gatita virtual que platica contigo, contesta preguntas y **aprende lo que le enseñas**.
Si no sabe algo, te lo pide; si responde mal, puedes corregirla con 👍 / 👎.

Funciona completa en tu computadora: no usa internet ni servicios de IA externos.

## Qué puede hacer

- **Platicar** con personalidad propia: saluda, se despide, cuenta chistes y datos curiosos.
- **Contestar preguntas de sí o no** con una animación de alegría («¡SÍ!») o tristeza («NO»).
- **Aprender**: cuando no sabe algo, pregunta «¿me enseñas?» y guarda tu respuesta para usarla después.
- **Entender otras formas de preguntar**: si duda, pregunta «¿te refieres a…?», y si le dices que sí, recuerda tu forma de decirlo.
- **Mejorar con tu opinión**: 👍 da prioridad a una respuesta; 👎 te deja corregirla. Si una respuesta enseñada junta 3 votos negativos, la olvida y pide la buena.
- **Recordarte**: tu nombre y tus gustos se guardan en un perfil solo tuyo; otras personas no los ven.

## Cómo usarla

Necesitas **Python 3.10 o más nuevo** ([python.org](https://www.python.org/downloads/)).

**En Windows:** da doble clic en `iniciar_tikky.bat`. Instala lo necesario, prende el servidor y abre el navegador solo.

**A mano (cualquier sistema):**

```bash
pip install -r requirements.txt
python server.py
```

Luego abre <http://127.0.0.1:5000>. Para apagarla, presiona `Ctrl + C` en la terminal.

### Modo básico y modo «entiendo significados»

| Modo | Cómo compara tu pregunta | Cómo activarlo |
|---|---|---|
| **Básico** | Por palabras en común (TF-IDF) | Viene por defecto |
| **Entiendo significados** | Por significado (embeddings), así «cuál es tu nombre» se parece a «cómo te llamas» aunque no compartan palabras | `pip install sentence-transformers` |

Tikky elige sola: si `sentence-transformers` está instalado, usa el segundo modo. En la esquina del chat se ve cuál está activo.
La primera vez que arranca en ese modo descarga el modelo (unos cientos de MB), así que tarda un poco más.

## Cómo funciona

Tikky no es una red neuronal que se entrena: funciona como un **cuaderno de preguntas y respuestas**.

1. Llega tu mensaje y Tikky revisa si es saludo, despedida o pregunta.
2. Busca en su cuaderno la pregunta guardada **más parecida** a la tuya.
3. Si se parece lo suficiente, contesta. Si se parece un poco, pregunta «¿te refieres a…?». Si no se parece, te pide que le enseñes.
4. Lo que le enseñas se guarda en `datos/conocimiento.json` y queda disponible para la siguiente pregunta, incluso después de reiniciar.

```
Navegador (index.html)  ──►  server.py (Flask)  ──►  tikky_core.py (el «cerebro»)
   dibuja y anima           recibe los mensajes        busca, decide y aprende
                                                            │
                                               datos/conocimiento.json  (lo que sabe)
                                               datos/perfil.json        (perfil de cada persona)
```

## Archivos del proyecto

| Archivo | Para qué sirve |
|---|---|
| `server.py` | Servidor web: recibe los mensajes del chat y devuelve las respuestas |
| `tikky_core.py` | El cerebro: entiende, busca, responde y aprende |
| `semilla.py` | Lo que Tikky sabe «de fábrica»: frases, chistes, datos y preguntas de sí/no |
| `index.html` | La página: la gatita animada y el chat |
| `iniciar_tikky.bat` | Arranque con doble clic en Windows |
| `datos/evaluar.py` | Pruebas automáticas y métricas |
| `tikky.py`, `tikky_v4.py` | Versiones anteriores de consola (historial del proyecto) |

Los archivos `datos/conocimiento.json` y `datos/perfil.json` **no se suben** al repositorio: tienen lo aprendido y los datos de quienes la usaron. Tikky las crea sola la primera vez.

## Cómo enseñarle más

- **Chateando**: cuando no sepa algo, escribe la respuesta; usa 👍 / 👎 y contesta «sí» cuando pregunte «¿te refieres a…?».
- **Desde el código**: agrega entradas en `semilla.py`. Cada entrada lleva **varias formas de preguntar** lo mismo, por ejemplo:

  ```python
  (["quien eres", "como te llamas", "cual es tu nombre"],
   ["¡Soy Tikky, una gatita que aprende de ti!"]),
  ```

  Respuestas cortas, una idea por entrada. Evita cosas que cambian o son de una sola persona («qué hora es», «cuándo es mi examen»).

## Pruebas y resultados

```bash
python datos/evaluar.py
```

Corre 16 casos de prueba y mide qué tan bien entiende y responde. Usa una carpeta temporal, así que **no toca la memoria real**. El reporte completo queda en `datos/resultados_pruebas.md`.

Resultados actuales:

| Métrica | Modo básico | Entiendo significados |
|---|---|---|
| Casos de prueba que pasan | 16 / 16 | 16 / 16 |
| Detecta saludo / despedida / pregunta | 95.6 % | 97.8 % |
| Contesta bien preguntas conocidas dichas con otras palabras | 95.0 % | 82.5 % |
| Acierta preguntas de sí o no | 75.0 % | 100 % |
| No inventa respuestas a lo que no sabe | 75.0 % | 87.5 % |
| Tiempo de respuesta promedio | 25 ms | 224 ms |

> Estas pruebas usan frases escritas por el equipo, no por usuarios externos. La satisfacción de usuarios reales se mide aparte.

## Limitaciones conocidas

- Solo sabe lo que tiene en su cuaderno; no razona ni busca en internet.
- A veces contesta algo parecido en lugar de admitir que no sabe (ver «No inventa respuestas» arriba).
- Lo que se le enseña es compartido por todas las personas que la usan, y cualquiera puede enseñarle algo incorrecto. Los votos 👎 ayudan a limpiarlo, pero no distinguen quién vota.
- Corre en una sola computadora (`127.0.0.1`). Para que otras personas la usen desde su celular habría que subirla a un servidor.
