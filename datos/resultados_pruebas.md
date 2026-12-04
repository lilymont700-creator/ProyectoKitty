# Resultados de pruebas de Tikky

*Modo del motor:* **embeddings (entiende significados)** · *umbral de respuesta:* 0.6 · *umbral de duda:* 0.5

## 1. Casos de prueba funcionales

| Código | Requerimiento | Caso | Resultado | Detalle |
|---|---|---|---|---|
| CP-01 | RF-02, RF-09 | Saludo → responde con la personalidad de Tikky | Pasó | ¡Holaaa! *se apachurra de la emoción* ¿E |
| CP-02 | RF-03 | Pregunta que sabe → respuesta correcta | Pasó | Python es un lenguaje de programación se |
| CP-03 | RF-04 | Pregunta que NO sabe → admite y pide que le enseñen | Pasó | pidió que le enseñen |
| CP-04 | RF-05, RF-06 | Le enseñan un dato y lo usa en seguida | Pasó | París |
| CP-05 | RF-03 | Pregunta de sí/no verdadera → «SÍ» y se alegra | Pasó | sino=si emo=feliz |
| CP-06 | RF-03 | Pregunta de sí/no falsa → «NO» y se apachurra | Pasó | sino=no emo=triste |
| CP-07 | RF-05 | Aprende una pregunta de sí/no nueva | Pasó | aprendió que es «no» |
| CP-08 | RF-06 | Reinicia el programa y recuerda lo aprendido | Pasó | recordó tras reiniciar |
| CP-09 | RF-07 |  + corrección → reemplaza la respuesta mala | Pasó | reemplazó la respuesta mala |
| CP-10 | RNF privacidad | Cada persona tiene su propio perfil | Pasó | cada persona su perfil |
| CP-11 | RF-01 / RNF rendimiento | Responde en menos de 3 segundos | Pasó | máximo 0.396 s, media 0.174 s |
| CP-12 | RF-05 | Enseñar lo mismo dos veces no duplica la entrada | Pasó | 1 entrada(s) |
| CP-13 | RNF usabilidad | Un «sí» suelto no se toma como enseñanza | Pasó | no lo tomó como enseñanza |
| CP-14 | RNF confiabilidad | Archivo de memoria dañado → no se cae | Pasó | apartó el archivo dañado y siguió |
| CP-15 | RNF seguridad | Servidor: vacío rechazado (400) y texto largo aceptado | Pasó | vacío=400, muy largo=200, normal=200 |
| CP-16 | RF-07 | Respuesta enseñada con 3 👎 → la olvida y pide la buena | Pasó | respondió «Roma» |

**16 de 16 casos pasaron.**

## 2. Detección de intención (saludo / despedida / pregunta)

Frases evaluadas: 90 · **Exactitud (accuracy): 97.8 %**

| Clase | Precision | Recall | F1 | Casos |
|---|---|---|---|---|
| saludo | 91.7 % | 91.7 % | 91.7 % | 12 |
| despedida | 100.0 % | 100.0 % | 100.0 % | 10 |
| pregunta | 98.5 % | 98.5 % | 98.5 % | 68 |

Matriz de confusión (filas = real, columnas = predicho):

| Real \ Predicho | saludo | despedida | pregunta |
|---|---|---|---|
| **saludo** | 11 | 0 | 1 |
| **despedida** | 0 | 10 | 0 |
| **pregunta** | 1 | 0 | 67 |

## 3. Preguntas que Tikky sí sabe, dichas con otras palabras

Frases evaluadas: 40

| Resultado | Cantidad | Porcentaje |
|---|---|---|
| Respondió bien directamente | 33 | 82.5 % |
| Dudó y preguntó «¿te refieres a…?» (y era la correcta) | 0 | 0.0 % |
| No supo (pidió que le enseñen) | 1 | 2.5 % |
| Respondió o sugirió algo equivocado | 6 | 15.0 % |

**Acierto directo: 82.5 % · Acierto contando la ayuda del usuario: 82.5 %**

## 4. Preguntas de sí / no

Frases evaluadas: 12 · **Acierto: 100.0 %**

## 5. Preguntas fuera de lo que sabe (¿inventa respuestas?)

Frases evaluadas: 16

| Resultado | Cantidad |
|---|---|
| Reconoce que no sabe y pide enseñanza | 13 |
| Duda y pregunta «¿te refieres a…?» | 1 |
| Responde algo inventado | 2 |

**Comportamiento seguro: 87.5 %**

## 6. Velocidad de respuesta

Media: **174 ms** · Percentil 95: 217 ms · Máximo: 396 ms (meta: menos de 3000 ms)

## 7. Metas del documento vs. resultado

| Meta | Resultado | ¿Se cumplió? |
|---|---|---|
| Intención ≥ 85 % de exactitud | 97.8 % |  |
| Recuperación ≥ 80 % de acierto | 82.5 % (directo: 82.5 %) |  |
| Respuesta en < 3 s | máx 0.40 s |  |
| Satisfacción ≥ 70 % de | *se mide con usuarios reales (ver nota)*  |

## 8. Dónde falló (para mejorar)

- «qué es el lenguaje python» → respondió otra cosa: Y de los más usados
- «qué significa vlan» → respondió otra cosa: Es hacer que las computadoras realicen t
- «qué es una red vlan» → respondió otra cosa: Separa dispositivos en redes virtuales a
- «qué es una zona dmz» → dijo que no sabía
- «qué significa git» → respondió otra cosa: Es como una máquina del tiempo para tu c
- «explícame qué es git» → respondió otra cosa: Es como una máquina del tiempo para tu c
- «mil gracias» → respondió otra cosa: ¡Holaaa! *se apachurra de la emoción* ¿E
- (fuera de tema) «recomiéndame una serie» → respondió «El nombre de Python viene de los Monty Python…»
- (fuera de tema) «cuándo es mi examen» → respondió «¡Ánimo!  Si quieres me preguntas lo que no en…»

> **Nota:** estas pruebas usan frases escritas por el equipo, no usuarios externos. La meta de satisfacción solo se puede medir cuando otras personas usen a Tikky; reporten ese número aparte, como resultado medido y no como expectativa.
