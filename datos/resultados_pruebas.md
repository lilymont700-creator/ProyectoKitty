# Resultados de pruebas de Tikky

*Modo del motor:* **básico (TF-IDF)** · *umbral de respuesta:* 0.45 · *umbral de duda:* 0.35

## 1. Casos de prueba funcionales

| Código | Requerimiento | Caso | Resultado | Detalle |
|---|---|---|---|---|
| CP-01 | RF-02, RF-09 | Saludo → responde con la personalidad de Tikky | Pasó | ¡Miaaau! Qué bueno que llegaste, ya te e |
| CP-02 | RF-03 | Pregunta que sabe → respuesta correcta | Pasó | Python es un lenguaje de programación se |
| CP-03 | RF-04 | Pregunta que NO sabe → admite y pide que le enseñen | Pasó | pidió que le enseñen |
| CP-04 | RF-05, RF-06 | Le enseñan un dato y lo usa en seguida | Pasó | París |
| CP-05 | RF-03 | Pregunta de sí/no verdadera → «SÍ» y se alegra | Pasó | sino=si emo=feliz |
| CP-06 | RF-03 | Pregunta de sí/no falsa → «NO» y se apachurra | Pasó | sino=no emo=triste |
| CP-07 | RF-05 | Aprende una pregunta de sí/no nueva | Pasó | aprendió que es «no» |
| CP-08 | RF-06 | Reinicia el programa y recuerda lo aprendido | Pasó | recordó tras reiniciar |
| CP-09 | RF-07 |  + corrección → reemplaza la respuesta mala | Pasó | reemplazó la respuesta mala |
| CP-10 | RNF privacidad | Cada persona tiene su propio perfil | Pasó | cada persona su perfil |
| CP-11 | RF-01 / RNF rendimiento | Responde en menos de 3 segundos | Pasó | máximo 0.027 s, media 0.013 s |
| CP-12 | RF-05 | Enseñar lo mismo dos veces no duplica la entrada | Pasó | 1 entrada(s) |
| CP-13 | RNF usabilidad | Un «sí» suelto no se toma como enseñanza | Pasó | no lo tomó como enseñanza |
| CP-14 | RNF confiabilidad | Archivo de memoria dañado → no se cae | Pasó | apartó el archivo dañado y siguió |
| CP-15 | RNF seguridad | Servidor: vacío rechazado (400) y texto largo aceptado | Pasó | vacío=400, muy largo=200, normal=200 |
| CP-16 | RF-07 | Respuesta enseñada con 3 👎 → la olvida y pide la buena | Pasó | respondió «Roma» |

**16 de 16 casos pasaron.**

## 2. Detección de intención (saludo / despedida / pregunta)

Frases evaluadas: 90 · **Exactitud (accuracy): 95.6 %**

| Clase | Precision | Recall | F1 | Casos |
|---|---|---|---|---|
| saludo | 90.9 % | 83.3 % | 87.0 % | 12 |
| despedida | 100.0 % | 90.0 % | 94.7 % | 10 |
| pregunta | 95.7 % | 98.5 % | 97.1 % | 68 |

Matriz de confusión (filas = real, columnas = predicho):

| Real \ Predicho | saludo | despedida | pregunta |
|---|---|---|---|
| **saludo** | 10 | 0 | 2 |
| **despedida** | 0 | 9 | 1 |
| **pregunta** | 1 | 0 | 67 |

## 3. Preguntas que Tikky sí sabe, dichas con otras palabras

Frases evaluadas: 40

| Resultado | Cantidad | Porcentaje |
|---|---|---|
| Respondió bien directamente | 38 | 95.0 % |
| Dudó y preguntó «¿te refieres a…?» (y era la correcta) | 0 | 0.0 % |
| No supo (pidió que le enseñen) | 1 | 2.5 % |
| Respondió o sugirió algo equivocado | 1 | 2.5 % |

**Acierto directo: 95.0 % · Acierto contando la ayuda del usuario: 95.0 %**

## 4. Preguntas de sí / no

Frases evaluadas: 12 · **Acierto: 75.0 %**

## 5. Preguntas fuera de lo que sabe (¿inventa respuestas?)

Frases evaluadas: 16

| Resultado | Cantidad |
|---|---|
| Reconoce que no sabe y pide enseñanza | 12 |
| Duda y pregunta «¿te refieres a…?» | 0 |
| Responde algo inventado | 4 |

**Comportamiento seguro: 75.0 %**

## 6. Velocidad de respuesta

Media: **13 ms** · Percentil 95: 18 ms · Máximo: 27 ms (meta: menos de 3000 ms)

## 7. Metas del documento vs. resultado

| Meta | Resultado | ¿Se cumplió? |
|---|---|---|
| Intención ≥ 85 % de exactitud | 95.6 % |  |
| Recuperación ≥ 80 % de acierto | 95.0 % (directo: 95.0 %) |  |
| Respuesta en < 3 s | máx 0.03 s |  |
| Satisfacción ≥ 70 % de | *se mide con usuarios reales (ver nota)*  |

## 8. Dónde falló (para mejorar)

- «cuál es tu nombre» → dijo que no sabía
- «quiero un chiste» → respondió otra cosa: ¡Qué lindo!  Sigamos aprendiendo juntas
- (sí/no) «¿Un firewall protege una red?» no se resolvió bien
- (sí/no) «¿Las computadoras piensan como las personas?» no se resolvió bien
- (sí/no) «¿Una vlan sirve para separar redes?» no se resolvió bien
- (fuera de tema) «quién ganó el mundial de 2010» → respondió «¡Soy Tikky, una gatita que aprende de ti! …»
- (fuera de tema) «cómo se dice hola en japonés» → respondió «¡Miau! Aquí para servirte. ¿Cómo estás? ¿Qué …»
- (fuera de tema) «quién pintó la Mona Lisa» → respondió «Me llamo Tikky y mi superpoder es aprender lo…»
- (fuera de tema) «cuándo es mi examen» → respondió «¡Ánimo!  Si quieres me preguntas lo que no en…»

> **Nota:** estas pruebas usan frases escritas por el equipo, no usuarios externos. La meta de satisfacción solo se puede medir cuando otras personas usen a Tikky; reporten ese número aparte, como resultado medido y no como expectativa.
