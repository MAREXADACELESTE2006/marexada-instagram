# Marexada Celeste · Instagram automático · v113

Diseños de partido + lector de la web del club (rccelta.es).
Descubre las noticias del club, genera las historias y las publica en Instagram (ver las novedades de cada versión).

## Novedades v113 (AS Celtas Fem desde futboleras.io)

- futbolme bloqueaba al programa (HTTP 403). Ahora lee de futboleras.io (`futboleras.py`). Un resultado solo sale si el programa vio antes la fecha de ese partido en «Próximos partidos».

## Novedades v112 (aviso de error 403)

- El aviso de «HTTP 403» nombra la web que de verdad ha rechazado la petición (antes decía siempre rccelta.es, aunque fuera futbolme).

## Novedades v111 (historias repetidas, nombres que no reconocía y la cara de Mateo Sobral)
- **Contra las historias repetidas en Instagram** (se vieron dos veces el resultado final del Celta y la alineación del Fortuna). No se ha podido ver el repositorio para saber la causa exacta, así que hay cuatro barreras:
  1. **Guardado inmediato** (`instagram.py`, `persistir_cola()`): en cuanto se publica una historia, la cola se guarda ya en el repositorio con la API de GitHub, sin esperar al último paso del trabajo. Si el trabajo se corta, se cancela o falla el «git push» final, la historia ya publicada queda apuntada y la siguiente ejecución no la repite. *(Era el único hueco que quedaba entre publicar y apuntarlo.)*
  2. **Misma imagen = misma historia** (`huella.py`): si otra historia con el mismo aspecto ya está en la cola o ya salió en las últimas 36 h, no se vuelve a encolar aunque tenga otra clave, y llega un aviso «♻️ Evitada una historia repetida». En `diario.py` tampoco se vuelve a enviar a Telegram una imagen idéntica a otra de hoy.
  3. **Una alineación por equipo y día** en Instagram (como ya pasaba con el resultado final): si el club la publica dos veces con otro identificador, solo sale la primera.
  4. El trabajo de GitHub tenía un límite de **5 minutos** (`timeout-minutes`); ahora **10**, para que un día lento de las fuentes no lo corte a medias.
  - Si vuelve a repetirse alguna, hay que mirar en Telegram si llegaron dos mensajes «✅ Publicada en Instagram» con el mismo texto y a qué hora, y si aparece algún «♻️».
- **Nombres que no reconocía** (`caras.py` + `alias_caras.json`, nuevo): «López Salgueiro» → Joel López; «Germain Jonathan Miller» → Germain Milla. El archivo `alias_caras.json` se puede ampliar a mano: a la izquierda el nombre como lo escribe la fuente y a la derecha el nombre de la foto de `assets/caras`.
- **Cara de Mateo Sobral** añadida (`assets/caras/mateo-sobral.webp`).
- Archivos nuevos: `huella.py`, `alias_caras.json`, `assets/caras/mateo-sobral.webp`. Cambiados: `instagram.py`, `diario.py`, `caras.py`, `.github/workflows/diario.yml`, `LEEME.md`.

## Novedades v110 (aviso «Faite socio» cada 15 días con 5 estilos; historias antiguas como siempre)
- **Las historias antiguas (convocatoria, alineación, previa, próximo partido, resultado, gol, clasificación, entradas, cumpleaños, efemérides…) vuelven a ser exactamente las de la v102**: `generar_historia.py` es el de la v102. (En la v109 se les había dado el estilo nuevo y se ha deshecho.)
- **Aviso «Faite socio» cada 15 días** (`feed.py` + `diario.py`): una historia a las 19:00 con el botón **«ESCRÍBENOS POR MD»** y «ou mira como facerte socio na nosa web». **5 estilos que rotan** para que no se repita la imagen: 
  1. *Grada*: «FAITE SOCIO!» sobre la afición. 
  2. *Carné*: réplica del carné real de la peña (cabecera con el escudo, nombre, nº de socio, tempada y **QR de la web**), con nombre de ejemplo «MAREXADA CELESTE» y nº 00; la tempada se calcula sola (26/27, 27/28…). 
  3. *Sitio libre*: una grada de aficionados con un asiento vacío y «RESERVADO PARA TI» — «FALTAS TI!». 
  4. *Pregunta*: «AÍNDA NON ES DA PEÑA?». 
  5. *Chat*: «É TAN FÁCIL COMO ISTO», con una conversación de mensajes directos. 
  - Se apunta en `estado/faite_socio.json` cuándo salió el último y cuál toca. Variable de GitHub `FAITE_SOCIO_DIAS` (por defecto 15; `0` lo apaga).
  - El QR del carné (`assets/marca/qr_web.png`) apunta a https://marexadaceleste.com y está comprobado que se lee. Si cambia la web, hay que generar otro.
- Incluye todo lo anterior (vigilante de la v108, fichajes y renovaciones, parte médico y altas con diseño nuevo).
- Archivos nuevos: `vigilante.py`, `.github/workflows/vigilante.yml`, `assets/marca/qr_web.png`. Cambiados: `diario.py`, `feed.py`, `generar.py`, `generar_historia.py`, `.github/workflows/diario.yml`, `LEEME.md`.

## Novedades v108 (vigilante: aviso si el motor deja de funcionar)
- **Vigilante del motor** (`vigilante.py` + `.github/workflows/vigilante.yml`, nuevos). Corre aparte cada 3 horas, mira el historial de «Historias diarias (revisión)» en GitHub y manda un mensaje por Telegram si:
  - lleva **más de 9 horas sin ninguna ejecución correcta** (GitHub no lanza el horario, cron-job.org ha dejado de avisar, el flujo se ha desactivado…), o
  - las **últimas 6 ejecuciones han fallado** seguidas.
  - Mientras el problema siga, repite el aviso cada 3 horas. **Sin mensaje = todo bien.**
  - Cada **lunes** manda un «✅ el motor funciona» (con las ejecuciones correctas de las últimas 24 h) para saber que el propio vigilante está vivo. También puedes lanzarlo a mano: *Actions → Vigilante del motor → Run workflow* (manda ese informe, para probar que llega).
  - Cambiar los umbrales (opcional): variables de GitHub `UMBRAL_HORAS` y `FALLOS_SEGUIDOS`.
  - No necesita secretos nuevos: usa `TELEGRAM_TOKEN` y `TELEGRAM_CHAT_ID`, los mismos del motor.
- Con esto el motor avisa de **cuatro cosas**: no arranca o falla seguido (vigilante), una ejecución completa falla (aviso de siempre), el token de Instagram deja de valer y una fuente lleva horas caída (v103).
- Archivos nuevos: `vigilante.py`, `.github/workflows/vigilante.yml`. Cambiado: `LEEME.md`.

## Novedades v107 (fichajes, renovaciones, cesiones y salidas)
- **Historias de mercado** (`fichajes.py`, nuevo): en cada revisión completa, el motor mira las últimas noticias de rccelta.es (primer equipo y Celta Fortuna), reconoce las de **fichaje, renovación, cesión o salida** de los últimos 2 días y saca una historia por cada una, con el diseño del parte médico:
  - **BENVIDO!** (celeste: posición, edad, contrato y de dónde viene) · **RENOVA!** (dorado, «ata 2028») · **CEDIDO!** (naranja) · **GRAZAS!** (blanco, con el destino). Texto en galego y crédito de fotos del club.
  - **Fichajes: la foto es la imagen principal de la noticia** del club (no hay otra), que se descarga sola. Son gráficos ya diseñados (nombre a la izquierda, jugador a la derecha sobre fondo celeste): el motor los reconoce y **recorta solo la parte del jugador**, a pantalla casi completa, para que no se repita el nombre. Si la imagen es una foto normal, la coloca entera sobre su propio fondo desenfocado. Sin foto: cara recortada de `assets/caras`, y si tampoco, el escudo.
  - **Renovaciones, cesiones y salidas: la cara recortada del jugador** (`assets/caras`, el jugador ya está en la plantilla). La **renovación** tiene diseño propio en los **colores de la peña (celeste y rojo)**: de fondo la **afición** (grada celeste de Balaídos) con cuñas de luz celeste y roja, el **escudo de la peña enorme y transparente** detrás del jugador, el jugador con **borde de pegatina** blanco, un **sello rojo «RENOVADO 2028»** (el año solo sale ahí, una vez) y una banda roja rayada con «RENOVA!». Si no hubiera cara, se usa la imagen del club.
  - Variable de GitHub `FICHAJES_FOTO` (opcional): `grafico` = usar siempre la imagen del club; `cara` = usar la cara recortada también en los fichajes cuando exista; `oro` = renovaciones con el diseño dorado anterior.
  - **Cómo reconoce las noticias** (hecho con noticias reales del club): titular tipo «El Celta apuesta por X…» / «X renueva con el Celta hasta 2028» / «X finaliza su etapa…», o texto con «acuerdo para el traspaso de X… nuevo jugador celeste» y la despedida «Benvido, X!» / «Parabéns, X!». El nombre se saca del titular o de la primera frase y **se comprueba con la despedida**; si no cuadra, no se publica (queda en `control_fichajes.json`).
  - Se ignoran convocatorias, crónicas, partes médicos, altas médicas, entradas y noticias de otras categorías.
  - **POR DEFECTO SOLO VA A TELEGRAM** (para revisarlo hasta fiarnos). Cuando veas que acierta, variable de GitHub `FICHAJES_INSTAGRAM` = `1` y se publicarán solas en Instagram.
  - Si el jugador no tiene su cara recortada llega un aviso («falta a cara…»); no impide la historia, porque se usa la foto de la noticia.
  - Probado con la estructura de 4 noticias reales (Driouech, Cáceres, Román, Durán) reconstruidas en `fixtures/fichajes_RECONSTRUIDO`. Probado con los gráficos reales de Driouech y Román; lo que NO se ha podido probar es la descarga automática de la foto desde internet.
- **Parte de abajo de las historias más cuidada** (renovación, fichaje, alta y parte médico; `suelo()`, `pie()`, `pildoras()` y `destellos()` en `feed.py`): grada de fondo muy suave y dos franjas en diagonal, roja y celeste; **tarjeta grande con el escudo de la peña, la web en grande y el #MarexadaCeleste en celeste** (usa el escudo contrario al de la cabecera); datos en **píldoras** (posición, edad, contrato) y **destellos** brillantes alrededor del jugador en renovaciones y altas.
- Archivos nuevos: `fichajes.py`, `fixtures/fichajes_RECONSTRUIDO`. Cambiados: `diario.py`, `feed.py`, `generar.py`, `.github/workflows/diario.yml`.

## Novedades v106 (feed paralizado; solo historias)
- **El feed de Instagram queda PARALIZADO**: el motor solo publica historias, como hasta ahora. El código de `feed.py` sigue dentro por si se quiere retomar: variable de GitHub `FEED_INSTAGRAM` = `1` lo activa (y `FEED_TIPOS` elige qué sale: por defecto solo `resultado`).
- Esta versión **reúne todo lo hecho desde la v102** (la v103, v104 y v105 no se llegaron a instalar), así que basta con subir esta:
  - **Aviso por Telegram si el token de Instagram deja de valer** (comprobación diaria automática) y **si una fuente (rccelta.es, besoccer, futbolme, FEED…) lleva horas caída**; ver «Novedades v103» más abajo.
  - **Parte médico sin repeticiones**: solo sale historia si entra un jugador, cambia un diagnóstico o alguien recibe el alta; si lo único nuevo son altas, una historia por jugador («DE VOLTA!»). Diseño nuevo en formato historia, altas en verde y en primer lugar, sin días de baja y **en galego** (`parte_gl.py`). La primera ejecución solo guarda el parte actual (no lo publica de nuevo).
  - Archivos nuevos: `feed.py` (diseños del parte y de las altas, y del feed), `parte_gl.py`. Cambiados: `diario.py`, `instagram.py`, `partemedico.py`, `generar.py`, `generar_historia.py`, `.github/workflows/diario.yml`.

## Novedades v103 (avisos automáticos: token de Instagram y fuentes caídas)
- **Comprobación automática del token de Instagram** (`instagram.py`, sin tocar nada en GitHub): una vez al día, en la primera revisión, el programa pregunta a Meta si el token sigue valiendo. Solo escribe por Telegram cuando cambia algo:
  - «🔑❌ Instagram: el token ya no vale…» (o «falta un permiso / la página ya no está vinculada»), con los pasos para arreglarlo. Mientras esté roto se comprueba en cada revisión y **no se gastan los 3 intentos de cada historia**: lo pendiente se queda en cola hasta que se arregle (o caduque, como siempre).
  - «🔑✅ el token vuelve a funcionar» cuando cambias `IG_TOKEN` y la siguiente revisión lo confirma.
  - «🔑⏳ caduca el …» si Meta dice que el token o el acceso a los datos caducan en los próximos 10 días (con el token de la página lo normal es que no caduque nunca y este aviso no salga).
  - Los fallos pasajeros de Meta o de la red no cuentan como token roto. El estado se guarda en `estado/token_instagram.json`.
  - `Actions → Comprobar conexión con Instagram` sigue igual y ahora también dice si hay alguna caducidad cerca.
- **Aviso de fuente caída** (`diario.py`): cada fuente (rccelta.es, besoccer, futbolme, BetExplorer, FEB, ESPN…) lleva la cuenta de sus fallos seguidos en `estado/fuentes.json`. Si una falla **3 revisiones seguidas y lleva al menos 60 minutos caída**, llega **un solo** «⚠️ Fuente caída: …» con el último error; cuando vuelve, «✅ Vuelve a funcionar: … (estuvo caída 3 h 20 min)». Entre medias, silencio.
  - Los fallos pasajeros siguen saliendo en el resumen como antes; esto solo avisa de las caídas largas.
  - Para cambiar los umbrales: variables de GitHub (Settings → Secrets and variables → Actions → Variables) `FUENTE_FALLOS` y `FUENTE_MINUTOS`. Si no existen, 3 y 60.
- Archivos cambiados: `diario.py`, `instagram.py`, `.github/workflows/diario.yml` y este LEEME. El resto, igual que la v102.

## Novedades v102 (fotos de los jugadores en el parte médico)
- **Foto del jugador en cada tarjeta del parte médico** (Celta y Celta Fortuna), en círculo y con una insignia pequeña abajo a la derecha: **cruz roja = baja, check verde = alta**. Ejemplos: `ejemplos/ejemplo_partemedico_alta.jpg` (Celta) y `ejemplos/ejemplo_partemedico_fortuna_fotos.jpg` (Fortuna).
- Las fotos son las de `assets/caras`. Si un jugador no tiene foto (o el nombre deja dudas), la tarjeta sale como antes, con el círculo blanco y la cruz roja o el check verde.
- **Celta Fortuna:** todo lo de la v101 (altas, jugadores sin fecha de lesión) y la v102 (fotos) se aplica igual que al primer equipo, porque usan el mismo lector y el mismo diseño. Al leer los «Lesionado el -», en el parte del Fortuna sale ahora Anthony Khayat, que antes se saltaba.

## Novedades v101 (escudo del Villarreal, altas en el parte médico y jugadores sin fecha de lesión)
- **Escudo que no salía en la convocatoria del Villarreal (causa real):** el club titula «Convocatoria del Celta para recibir el Villarreal CF **en Abanca Balaídos**» y el programa leía como rival «Villarreal CF en Abanca Balaídos», que no coincidía con ningún escudo. Ahora el rival se corta antes del «en <estadio>» (y, por si acaso, también al buscar el escudo). Además se reconocen erratas («Villareal», «Vila-real»…) y cualquier errata de una o dos letras en clubes con escudo. Ejemplo: `ejemplos/ejemplo_convocatoria_villarreal.jpg`.
- **Parte médico con altas:** el jugador que recibe el alta (Borja Iglesias, Starfelt…) ya no lleva la cruz roja. Sale con un **check verde**, la tarjeta en verde y **«ALTA MÉDICA»** (con la fecha del alta si el club la da, y «tras N días» de baja) en lugar de «DENDE». Ejemplo: `ejemplos/ejemplo_partemedico_alta.jpg`.
  - El club lo escribe en observaciones («Entrenamiento con el grupo. ALTA»): se detecta «alta» (también «Alta médica», «Alta deportiva», «Medical discharge», «Discharged»…) en el diagnóstico, el tratamiento o las observaciones, o en un campo propio «Alta / Fecha de alta».
  - **Sale una historia nueva** cuando alguien recibe el alta (la firma del parte cambia). El texto separa bajas y altas: «3 xogadores en baixa. … ✅ Reciben a alta: Borja Iglesias, Carl Starfelt.» Los de alta no cuentan como bajas.
- **Jugadores sin fecha de lesión:** el club pone «Lesionado el -» (como Hugo González) y el programa se lo saltaba. Ahora sale en el parte con «—» en lugar de la fecha. Si la lesión es de hoy, pone «hoxe» en vez de «0 días».
- El resto de la versión no cambia (el chat de Telegram para X de la v100 sigue igual).

## Novedades v100 (chat de Telegram aparte para publicar en X, gratis)
- **Nuevo, opcional:** un segundo chat de Telegram («Marexada X») con el secreto `TELEGRAM_CHAT_ID_X`. Si no existe, todo funciona exactamente como en la v99.
- **Qué llega a ese chat:** todas las historias **menos** el directo (goles, tarjetas, penaltis parados) y los pronósticos (enquisas). Sí llegan inicio, descanso, final, convocatorias, alineaciones, entradas, cumpleaños, etc.
- **Cada aviso lleva** la imagen, el texto ya preparado para X (sin la hora del principio, sin menciones `@jugador` de Instagram —se deja `@rccelta`— y recortado a 280 caracteres sin perder los hashtags) y el botón **«🐦 Publicar en X»**, que abre X con el texto escrito. La imagen se guarda desde Telegram y se adjunta a mano (X no permite adjuntarla por enlace). No usa la API de X, que es de pago.
- **Un solo final por equipo y día** en el chat de X (resultado o crónica, el primero que salga); en el chat de siempre siguen llegando los dos.
- **El chat de siempre no cambia** (ni el resumen diario, ni los «✅ Publicada en Instagram»). Si falla el envío al chat de X, el chat de siempre no se repite: solo recibe un «⚠️ No se pudo enviar al chat de X».
- Al lanzar el trabajo **a mano**, el chat de X recibe un mensaje «✅ Chat de X conectado» para comprobar que está bien enlazado.
- Cambia `SIN_X` (arriba del bloque de Telegram en `diario.py`) para dejar fuera o meter otros tipos de historia.

## Novedades v99 (el final del partido ya no se publica dos veces en Instagram)
- **Fallo corregido:** el resultado (marcador, con o sin goleadores) y la crónica de rccelta.es del mismo partido tienen claves distintas (`resultado-…` y `cronica-…`), y las dos se subían a Instagram: el Celta 1-2 Bournemouth salió dos veces.
- **Ahora:** en Instagram solo sale **un final por equipo y partido** (grupo `final-<equipo>`, en `instagram.encolar`): la primera que se genera; si ya hay una pendiente, publicada o simulada de las últimas 30 h, la segunda no se encola. **En Telegram siguen llegando las dos** (la de la crónica con el aviso de «substitúea»), por si quieres subir tú la mejor.

## Novedades v98 (UNA sola imagen para las entradas de visitante)
- **Una sola imagen, la del club:** los datos que da el club (competición, escudos de los dos equipos, jornada, día y hora del partido, y los 3 puntos: pre-reserva, precio, localidades) **más un bloque de la peña** abajo: «**Se non che toca polo club, ponte en contacto connosco**», con el WhatsApp, el correo y «**Prazo na peña: ata o venres 27/11**». Ejemplo: `ejemplos/ejemplo_entradas_visitantes_aviso.jpg`.
  - Se quitan las publicaciones aparte: ya **no salen** «Para peñistas / Solicítaa á peña», «Únete á peña!» ni «Último día para peñistas» (se borraron `aviso_pena`, `aviso_socio` y sus ejemplos).
  - Para que quepa, en las imágenes de entradas de **visitante** se compacta un poco la parte de arriba (logo de la competición más pequeño, escudos algo más arriba) y las tarjetas de datos son más bajas. Las entradas normales (partidos en casa) quedan exactamente como estaban.
- **Aviso «últimas horas» (día que cierra el club, 10:00):** misma imagen, con el bloque «ÚLTIMAS HORAS · A PRE-RESERVA PECHA HOXE · ÁS 12:00 H» en lugar de los 3 puntos, y debajo el mismo bloque de la peña. Ejemplo: `ejemplos/ejemplo_entradas_visitantes_ultimas.jpg`.
- **Fecha de la peña:** sigue siendo el cierre del club + `PENA_DIAS_DESPUES` día (1, en `entradas.py`): la peña va un día DESPUÉS, para quien no resulta seleccionado por el club. Solo se muestra mientras queda por llegar (si ya pasó, el bloque sale sin fecha). El WhatsApp y el correo están en `CONTACTO_PENA` (`generar_historia.py`; el teléfono también en `HIST_TEL` de `diario.py` para el texto de la publicación).
- Los **textos de las publicaciones** añaden «Se non che toca polo club, ponte en contacto connosco ata o venres 27/11: WhatsApp 623 785 395.»
- Recorrido con Marsella: 23-25/11 una imagen (anuncio); 26/11 anuncio (si no salió ya) + «últimas horas»; 27/11 nada (el club ya cerró).

## Novedades v97 (SUSTITUIDO por la v98: ya no hay publicaciones aparte para la peña ni para hacerse socio)
Orden de las publicaciones: **1) el anuncio del club** (sin cambios) → **2) «Se non che toca polo club, solicítaa á peña»** → **3) «Únete á peña!»**.
- **La publicación de la peña (2.ª) cambia de titular:** ahora el mensaje principal es «**SE NON CHE TOCA POLO CLUB, SOLICÍTAA Á PEÑA!**» (la última línea en color de acento), con «Xestionámosche a entrada de visitante», la fecha de cierre de la peña en grande («**ATA O VENRES 27/11**») y el WhatsApp y el correo. Ya no lleva el «Queres que che xestionemos…». Ejemplo: `ejemplos/ejemplo_aviso_pena.jpg`.
- **Último día de la peña:** misma imagen con «ÚLTIMO DÍA PARA PEÑISTAS» y «SÓ ATA HOXE, VENRES 27/11» (`ejemplos/ejemplo_aviso_pena_ultimo_dia.jpg`).
- **La 3.ª («ÚNETE Á PEÑA!») y el anuncio del club no cambian.** En el aviso «últimas horas» del club, la nota pasa a «Se non che toca, solicítaa á peña ata o venres 27/11».
- Los textos de las publicaciones usan la misma fórmula («Se non vos toca polo club, solicitádea á peña ata o venres 27/11…»).

## Novedades v96 (la fecha de la peña sigue valiendo; las publicaciones aparte, sustituidas por la v98)
- **Corrección de fondo:** la peña cierra la gestión **un día después** que la pre-reserva del club, para quien **no resulta seleccionado por el club** y quiere pedirla por la peña. (En la v95 estaba al revés.) La constante es `PENA_DIAS_DESPUES = 1` (arriba de `entradas.py`; `diario.py` la importa). Fecha de la peña = cierre del club + 1 día (Marsella: club jueves 26/11 12:00 → peña viernes 27/11). Solo se da el día, no la hora.
  - Como la peña va después, la noticia de entradas ahora se sigue tratando como vigente un día más tras el cierre del club (`entradas.py` y `control_actualidad`), y ese día **no salen historias del club** (la pre-reserva ya cerró), solo la del último día de la peña.
- **El aviso para peñistas se parte en DOS publicaciones** (antes era una sola, muy cargada), cada una con más aire:
  1. **«PARA PEÑISTAS»** (`aviso_pena`): «Queres que che xestionemos a entrada visitante?» + «**Se non che toca polo club, pódela pedir pola peña — ATA O VENRES 27/11**» + WhatsApp y correo. Ejemplo: `ejemplos/ejemplo_aviso_pena.jpg`.
  2. **«ÚNETE Á PEÑA!»** (`aviso_socio`, nueva): la invitación a hacerse socio/a, con 4 ventajas (prioridade nas entradas de visitante, xestión das entradas pola peña, sorteos/viaxes/descontos, porra e liga Biwenger) y el contacto. Ejemplo: `ejemplos/ejemplo_aviso_socio.jpg`. Sale justo después de la anterior (clave `entradas-socio-…`), solo junto a la normal (no el último día).
- **Último día de la peña (viernes 27/11, a las 09:00 y vale todo el día):** sale «**ÚLTIMO DÍA PARA PEÑISTAS — SÓ ATA HOXE, VENRES 27/11**» en lugar de la normal. Ejemplo: `ejemplos/ejemplo_aviso_pena_ultimo_dia.jpg`.
- **Aviso del último día del club (jueves 26/11, 10:00):** debajo de «Fai a pre-reserva agora no Portal do Celtista» ahora dice «**Se non che toca, pídea pola peña ata o venres 27/11**» (sustituye a la nota de la v95).
- **Textos de las publicaciones** (en gallego) mencionan la peña: «Peñistas: se non che toca polo club, pódela pedir pola peña ata o venres 27/11».
- Recorrido con Marsella: 23-24/11 entradas + peñistas + socio; 26/11 «últimas horas» del club (con la nota de la peña); 27/11 «último día para peñistas»; 28/11 nada.

## Novedades v95 (SUSTITUIDO por la v96: allí la peña cerraba un día ANTES que el club y es un día DESPUÉS)
- **Problema:** la pre-reserva del club cierra un día DESPUÉS de que la peña cierre la gestión de las entradas de visitante, y las historias solo daban la fecha del club.
  **Se ha montado así: la peña cierra `PENA_DIAS_ANTES = 1` día antes que el club** (constante al principio de `diario.py`; si fuera al revés o distinto, se cambia ahí, y si la peña tiene una hora de cierre, se puede añadir). La fecha de la peña se calcula sola a partir de la del club (Marsella: club jueves 26/11 12:00 → peña mércores 25/11).
- **Qué cambia en las historias de entradas de visitante:**
  - **Historia para peñistas:** debajo de «Ponte en contacto connosco» sale la fecha de cierre de la peña en grande: «**ATA O MÉRCORES 25/11**». También en el texto de la publicación («Prazo para peñistas: ata o mércores 25/11»).
  - **Historia de entradas (la del club):** el texto de la publicación añade «Peñistas: a peña xestiona a entrada ata o mércores 25/11.»
  - **Nuevo: último día para peñistas.** El día que cierra la peña (a las 09:00, y vale todo el día) sale una historia para peñistas con «**ÚLTIMO DÍA PARA PEÑISTAS**» y «**SÓ ATA HOXE, MÉRCORES 25/11**». Ese día sale esta en lugar de la historia normal para peñistas (nunca las dos). Ejemplo: `ejemplos/ejemplo_aviso_pena_ultimo_dia.jpg`.
  - **Aviso del último día del club (v94):** debajo de «Fai a pre-reserva agora no Portal do Celtista» añade «**A xestión de entradas da peña xa pechou**», para que un peñista que lo vea ese día no crea que aún puede pedírselo a la peña.
  - Si la fecha de la peña ya pasó cuando el motor detecta la noticia, no sale historia para peñistas. Si el club no da plazo, la historia para peñistas sale sin fecha, como antes.
- Recorrido con Marsella: 24/11 → entradas + peñistas con «ata o mércores 25/11»; 25/11 → «último día para peñistas»; 26/11 → «últimas horas» del club con la nota de que la peña ya cerró.

## Novedades v94
- **El aviso del último día de la pre-reserva (entradas de visitante) ahora enseña la hora de cierre.** La historia que sale el día que remata el plazo (a las 10:00) ya no repite los puntos 1-2-3: lleva un bloque con «**ÚLTIMAS HORAS**», «A PRE-RESERVA PECHA HOXE» y la hora en grande («**ÁS 12:00 H**»), y debajo «Fai a pre-reserva agora no Portal do Celtista». Ejemplo: `ejemplos/ejemplo_entradas_visitantes_ultimas.jpg`.
  - Solo se crea ese día (`crear_aviso_pena` escribe un `ultimas_*.json`); los demás días la historia de entradas es la de siempre. Si el cierre es a medianoche, pone «ATA A MEIANOITE».
  - El texto de la publicación dice «Non o deixes para o final! A pre-reserva de entradas para X remata ás 12:00 h do 26/11…». (No usa «últimas horas» ni «hoxe» en el texto, porque el control de actualidad descarta las historias con lenguaje temporal; en la imagen sí, porque solo existe el día de cierre.)
  - La historia **no se publica después de la hora de cierre**: la ventana de publicación se corta a esa hora (`ventana_instagram`).
- Sin cambios en el resto.

## Novedades v93
- **Historia para peñistas:** el titular pasa a «QUERES QUE CHE XESTIONEMOS A ENTRADA VISITANTE?» (sin el «DE»), y «PARA PEÑISTAS» y «E SE AÍNDA NON ES SOCIO/A?» salen bastante más grandes y en negrita.
- **Arreglo posible de historias repetidas.** `estado/publicado.json` solo guarda un número limitado de claves y, al recortarlo, `diario.py` se quedaba con las 400 últimas **por orden alfabético** (no las más nuevas): según se llenaba, iba perdiendo claves recientes que empiezan por letras tempranas (`alineacion-`, `clasificacion-`, `convocatoria-`, `cumpleanos-`, `efemeride-`, `entradas-`…) y esas historias podían volver a generarse. Ahora se conservan las **800 claves más nuevas**.
  Esto es una causa posible, no confirmada: depende de cuántas claves tenga el `publicado.json` de tu repositorio.
- Sin cambios en cuándo sale cada historia.

## Novedades v92 (rediseño de los avisos de entradas de visitante)
- **AVISO más discreto y profesional.** Sin pastilla roja ni halo: una campana de alarma ámbar y «A V I S O» con letras espaciadas y dos líneas finas a los lados, en el sitio del «REAL CLUB CELTA» (o «CELTA FORTUNA»). Vale también para el recordatorio del último día de la pre-reserva. Ejemplo: `ejemplos/ejemplo_entradas_visitantes_aviso.jpg`.
- **Historia para peñistas rediseñada (en gallego).** Mismo lenguaje que el resto de historias: cabecera con AVISO, título y partido; «PARA PEÑISTAS» y el mensaje «**Queres que che xestionemos a entrada de visitante? Ponte en contacto connosco**»; una tarjeta translúcida con dos filas (círculo de acento con icono + WhatsApp y correo, como los puntos 1, 2 y 3 de las entradas); y debajo «**E se aínda non es socio/a? ÚNETE Á PEÑA!**» con las ventajas. Sin cajas de colores ni bordes. Ejemplo: `ejemplos/ejemplo_aviso_pena.jpg`.
- **Correo de la peña cambiado a marexadaceleste2006@gmail.com** (imagen y texto de la publicación). El contacto está en `CONTACTO_PENA` (`generar_historia.py`).
- Sin cambios en cuándo sale: la historia para peñistas sale una vez por noticia de entradas de visitante, justo después de la de entradas (`crear_aviso_pena` en `diario.py`, clave `entradas-pena-…`).

## Novedades v90
- **Calendario del baloncesto desde la web de la Federación, como el resultado.** `baloncesto.py` ahora lee también `feb.es/competiciones/calendario.aspx?g=4&t=AAAA&nm=lfendesa` (tabla Local | Resultado | Visitante de cada jornada; en los partidos por jugar la columna del medio trae «SÁBADO 28/11/2026 16:45»).
  Función `leer_calendario_feb`; el año de temporada `t` se calcula solo (agosto-diciembre = año actual, enero-julio = año anterior). Ahora el **próximo partido sale de la FEB** (día y hora oficiales) y **BetExplorer queda de reserva**: si la FEB no da calendario, se usa BetExplorer como antes.
  - Una hora «0:00» en la FEB significa «sin hora todavía»: el partido sale sin hora.
  - El calendario de la FEB tarda días en poner los marcadores: por eso un partido que ya tiene marcador en la página de resultados nunca se da como «próximo», aunque el calendario lo siga viendo pendiente.
  - Prueba sin internet: `python baloncesto.py --feb fixtures/feb_resultados_RECONSTRUIDO.html --calendario-feb fixtures/feb_calendario_RECONSTRUIDO.html --calendario fixtures/betexplorer_baloncesto_calendario_RECONSTRUIDO.html --resultados fixtures/betexplorer_baloncesto_resultados_RECONSTRUIDO.html --hoy 2026-11-25`
    (debe dar «Innova-TSN Leganés - Celta Femxa Zorka, Sáb 28/11 · 16:45»). `fixtures/feb_calendario_RECONSTRUIDO.html` es una copia RECONSTRUIDA: equipos, días, horas y marcadores (jornadas 7 a 11) reales leídos el 25/11/2026, pero el HTML lo he rehecho con la forma que creo que tiene.
  - **A comprobar con la primera ejecución real:** si la FEB cambia la tabla, se guarda `baloncesto_calendario_feb_DEBUG.html` en `datos/` y el programa sigue con BetExplorer.
- Se probó y se descartó un resumen semanal de los lunes (resultados de la semana y próximo partido de cada equipo): no está incluido.

## Novedades v88
- **Entradas de visitante (Europa League, Liga…): ahora se entienden las noticias del club con el formato nuevo** («El Celta abre el proceso de solicitud de entradas para el partido ante el Marsella», «Ya disponibles las entradas para apoyar al Celta en el Camp Nou»).
  Antes salían sin rival, sin escudos y sin fecha. Ahora `entradas.py`: saca el rival del texto («frente al Olympique de Marsella», «medirse al FC Barcelona»; Marsella→Marseille para el escudo), la fecha y la hora aunque no lleven día de la semana («10 de diciembre a las 18:45»),
  detecta que es Europa League («competición continental»), marca `visitantes` y pone al club rival de local con su escudo. Los puntos clave son los del proceso (en gallego): **pre-reserva ata o xoves 26/11 ás 12:00 h · 5 €**, **entrada de visitante 15 € · 800 localidades**, **adxudicación 75 % antigüidade / 25 % sorteo**.
- **Recordatorio el día que remata la pre-reserva** (`entradas-ultimas-…`, 10:00, vale 2 horas): «⏰ Remata a pre-reserva de entradas para …: ata o 26/11 ás 12:00 h no Portal do Celtista». La noticia sigue vigente mientras dure el plazo (`plazo_fin` en el JSON).
- También se detectan noticias que no llevan «entradas» en el nombre, como «¡Acompaña al Celta Fortuna en su visita al Carlos Tartiere!», si el texto habla de entradas/pre-reserva/Portal Celtista/localidades.
- Pruebas sin internet: `python entradas.py --desde fixtures/entradas_RECONSTRUIDO --hoy 2026-11-23 --dias 5` (copias RECONSTRUIDAS de las dos noticias; el texto de la del Marsella es el real, el del Camp Nou está incompleto).

## Novedades v87
- **Celta Femxa Zorka (baloncesto femenino, Liga Femenina Endesa): próximo partido y resultado**, como el AS Celtas Fem (nada de directo, alineación ni convocatoria). Nuevo `baloncesto.py`: lee el calendario y los resultados del equipo en BetExplorer
  (`betexplorer.com/basketball/team/celta/pMyy6Tm6/…`) y escribe `proximo_baloncesto_fem.json` y `resultado_baloncesto_fem.json`. `diario.py` los publica igual que los del AS Celtas Fem: «Hoxe/Mañá xogamos!» a las 10:00 y «Final: …» al acabar
  (no antes de 115 min desde el inicio). También entra en el modo rápido (resultado al momento) y en la agenda de partidos.
- **Diseño propio:** azul marino con acento naranja, cabecera «CELTA FEMXA ZORKA», «LF Endesa · Xornada N», y fotos de fondo de la peña (pabellón de Navia en el próximo partido y afición en el resultado: `assets/fondos/fondo_baloncesto_*.jpg`).
  Los 16 escudos están en `assets/escudos/` (`celta-femxa-zorka-…`, `innova-tsn-leganes-…`, etc.); si sale un equipo nuevo o con otro nombre, saldrá con sus siglas hasta que se añada a `EQUIPOS` de `baloncesto.py`.
- **Clasificación de la Liga Femenina Endesa (v87b), de la web de la Federación:** nuevo `clasificacion_baloncesto.py` lee la «pasarela» oficial de la FEB (`feb.es/lfendesa/Pasarela/clasificacion.aspx?g=4`: tabla en HTML con la jornada y la fecha;
  se comprobó con la jornada 8 del 22/11/2026) y escribe `clasificacion_baloncesto_fem.json`. Se publica **los lunes a las 13:00** (ninguna otra historia usa esa hora; las clasificaciones del fútbol van a las 19:00, los próximos partidos a las 10:00 y los cumpleaños a las 09:00),
  una sola vez por jornada y solo si la jornada es de los últimos 6 días. Puntos de la FEB (2 por victoria, 1 por derrota) y DG = puntos a favor - en contra. Texto: «Así está a clasificación da Liga Femenina Endesa tras a xornada N. O Celta Femxa Zorka é Nº con X puntos.»
  Si la FEB cambia la página, se guarda `clasificacion_baloncesto_DEBUG.html` y no se publica nada. Prueba sin internet: `python clasificacion_baloncesto.py --desde fixtures/feb_clasificacion_RECONSTRUIDO.html`.
- **El resultado y el día/hora del baloncesto salen primero de la web oficial de la Federación** (`feb.es/lfendesa/resultados.aspx`: marcador, «Día» y «Hora» de cada partido de la jornada, hora de Madrid). `baloncesto.py` la lee primero (`leer_feb`) y BetExplorer queda de reserva
  y para el calendario de las jornadas que aún no enseña la FEB; si el mismo día hay dato de las dos, manda la FEB. Si la FEB falla, se sigue con BetExplorer. La jornada se calcula con la lista «Jornada N(fecha)» de esa misma página.
  Prueba sin internet: `python baloncesto.py --feb fixtures/feb_resultados_RECONSTRUIDO.html --calendario fixtures/betexplorer_baloncesto_calendario_RECONSTRUIDO.html --resultados fixtures/betexplorer_baloncesto_resultados_RECONSTRUIDO.html --hoy 2026-11-23`.
- **A comprobar con el primer partido real:** BetExplorer es una web de apuestas y su HTML no se ha podido ver aquí (las pruebas usan copias RECONSTRUIDAS en `fixtures/`). Si no se entiende la página, el programa guarda `baloncesto_*_DEBUG.html` en el artifact y no publica nada.
  Las horas se dan por buenas como hora de Madrid; si salieran desplazadas, se corrige poniendo la variable `BALONCESTO_DESFASE_MIN` (minutos, p. ej. -60 o 60) en GitHub → Settings → Variables → Actions.
- Prueba sin internet: `python baloncesto.py --calendario fixtures/betexplorer_baloncesto_calendario_RECONSTRUIDO.html --resultados fixtures/betexplorer_baloncesto_resultados_RECONSTRUIDO.html --hoy 2026-11-27`.
- Los escudos llegaron en un `.rar` comprimido: se abrió con un lector propio de RAR5 (cada archivo verificado con su CRC); las fotos del Fortuna, igual.

## Novedades v86
- **La cara de Radu (y la de cualquier jugador del once) ya sale en la alineación.** ESPN lo llama «Andrei Radu» y el programa lo conocía como «Ionuț Radu», así que no encontraba la foto. Ahora, en la alineación del Celta, si el nombre no cuadra del todo
  se acepta el apellido cuando solo un jugador de la plantilla lo lleva y está en la misma línea (portero, defensa...). Con rivales y goleadores se sigue sin adivinar (`caras.buscar(..., plantilla=True)`).
- **Sin etiquetas a jugadores en Instagram:** se quitan las menciones (`user_tags`) de los goles y de los cumpleaños. Las historias salen igual, sin el aviso «⚠️ Instagram no aceptó la etiqueta…». El «@cuenta» escrito en la imagen o en el texto no se toca.
- **Todo en gallego en las imágenes del directo:** «COMEZA O ENCONTRO», «GOOOOOOL!», «PENALTI PARADO!», «NON PASA!», «VERMELLA DIRECTA!», «DOBRE AMARELA!», «EN PORTA PROPIA», y el crédito «Fotos: Web oficial do RC Celta». Sin el «¡» de apertura, que no se usa en gallego.
  (`generar.py` reconoce ya «COMEZA…» para el fondo de inicio.)
- **Celta Fortuna: directo y alineación, como el Celta.** `directo.py` ahora saca también los goles («GOOOOOOL!»), las expulsiones y los penaltis parados del Fortuna (`directo_fortuna_gol_NN.json`, `_tarjeta_NN.json`, `_penalti_NN.json`),
  además del inicio y el descanso de siempre. `alineacion.py` saca el once del Fortuna (ESPN, Hypermotion) a `datos_reales/alineacion_fortuna.json`. Todo con el estilo turquesa del Fortuna y los mismos textos en gallego («Forza Celta Fortuna!»).
  De la alineación del Fortuna no se pone el estadio (no sabemos dónde juega cada partido).
- **Caras del Fortuna:** 16 fotos nuevas en `assets/caras/` (las otras 8 del archivo ya estaban). `caras.py` ahora reconoce cualquier foto de esa carpeta aunque el jugador no esté en `cumpleanos.json` (el nombre sale del archivo).
- **Arreglo importante: las tarjetas rojas y los penaltis parados NO se publicaban en el modo rápido** (faltaban en `CLAVES_RAPIDAS` de `diario.py`) y solo salían en la ejecución diaria. Ya se publican al momento y valen 45 minutos.
- Pruebas sin internet: `python directo.py --desde fixtures/espn_directo_fortuna_EJEMPLO.json` y `python alineacion.py --desde fixtures/espn_alineacion_fortuna_EJEMPLO.json --equipo fortuna --ahora 2026-11-22T15:30:00` (ejemplos INVENTADOS con la forma que creo que tiene ESPN).

## Novedades v85
- **Alineación del Celta (primer equipo) antes del partido, automática.** Nuevo `alineacion.py`: entre 2 h 30 min antes y 10 min después del inicio mira ESPN (`summary?event=ID`, la misma fuente que `directo.py`)
  y, cuando el once está, escribe `datos_reales/alineacion_celta.json`. `diario.py` la publica como historia («Aliñación! 📋 O once do Celta para o partido…») en el modo rápido, una sola vez por partido.
- **Diseño nuevo (`_alineacion_posiciones` en `generar_historia.py`):** el once por líneas (portero, defensas, centrocampistas, delanteros; sin rótulos, se sobreentiende), con la **cara** de cada jugador (de `assets/caras/`), su dorsal en una chapa y el apellido debajo
  («H. Álvarez» si hay dos con el mismo apellido). Sin foto sale el dorsal en el círculo. Los suplentes, en una línea abajo. El crédito de las fotos se añade solo al texto. Vale también para Europa League y Copa (usan su tema).
  Las alineaciones antiguas (JSON sin `grupos`) siguen saliendo con el diseño de lista de siempre.
- **Cómo decide la posición de cada jugador** (por este orden): 1.º la abreviatura de ESPN (G, CD-L, LB, DM, AM, F…); 2.º la formación (4-2-3-1) y el lugar de cada titular; 3.º la posición de `cumpleanos.json`.
  Delanteros incluye a los extremos; centrocampistas, a los pivotes y mediapuntas. **Nunca se publica un once dudoso:** tiene que haber 11 titulares, 1 portero y posiciones claras; si no, no sale nada y se vuelve a intentar en 5 min.
- **Aviso (importante):** el formato del resumen de ESPN no está documentado y aquí no hay internet. `alineacion.py` se ha probado con `fixtures/espn_alineacion_EJEMPLO.json` (INVENTADO con la forma que creo que tiene ESPN, no es una copia real). Hay que comprobarlo con el primer partido real.
  Qué mirar: `datos_reales/alineacion_log.txt` en el artifact «historias» (dice si ESPN no traía el once). Prueba sin internet: `python alineacion.py --desde fixtures/espn_alineacion_EJEMPLO.json --ahora 2026-11-22T18:30:00`.
- **Reserva con besoccer: todavía NO funciona.** Si ESPN no da el once, a 40-60 min del partido se guarda la página de besoccer en `datos_reales/alineacion_besoccer_RAW.html` (la dirección `.../equipo/partidos/rc-celta` es una suposición) pero NO se interpreta:
  hace falta una copia real de la página de alineaciones para escribir el lector. Mientras tanto, la alineación solo sale si ESPN la trae.
- **Cabecera compacta en la alineación:** título más pequeño, una sola fila con los dos escudos y el logo de la competición, y la fecha con el estadio en una píldora. Así las caras salen ~40 % más grandes que en la primera versión de la v85.
  Si algún día quieres caras todavía mayores, poner `"sin_suplentes": true` en el JSON de la alineación quita la línea de suplentes (o cambiar `datos.get("sin_suplentes")` en `_alineacion_posiciones` para que sea siempre así).
- **Fondo de la alineación:** foto de Balaídos (`assets/fondos/fondo_alineacion_balaidos.jpg`, elegida por la peña) para todas las alineaciones, menos las de Europa League, que siguen con su fondo europeo. Se elige en `foto_especial()` de `generar.py`.
- **Pronóstico da peña con hueco para la encuesta de Google:** diseño más compacto (escudos y títulos más pequeños, sin los círculos 1·X·2) y «Vota na enquisa!» con unas flechas; debajo queda LIBRE (aprox. y 1170-1580 de 1920) el espacio para que pongas tú la pegatina de enlace de la encuesta al subir la historia. El texto sugerido lo recuerda. Instagram no permite poner pegatinas de enlace desde el programa.
- **El pronóstico NO se publica solo en Instagram** (aunque la publicación automática esté activada): va solo a Telegram, para que pongas tú la pegatina de la encuesta en el hueco libre.
- Se añade `alineacion.py` a las fuentes del modo rápido y `alineacion-` a las historias del modo rápido (`diario.py`). `diario.yml` no cambia.

## Novedades v84
- **Historia de gol:** el logo de la competición es más grande (190 px, antes 112) y sube para no dejar hueco encima. **Sin la cara del goleador** (`CARAS_EN_GOL = False` por defecto);
  la etiqueta de Instagram al goleador se mantiene, con una píldora «@cuenta» bajo el nombre.
- **Nuevas historias en directo (solo Celta):** «¡ROJA DIRECTA!» y «¡DOBLE AMARILLA!» (icono de tarjeta roja, o amarilla+roja) cuando es expulsado un jugador del Celta **o del rival**,
  y «¡PENALTI PARADO!» cuando el Celta detiene un penalti. Salen de `directo.py` (`directo_celta_tarjeta_NN.json`, `directo_celta_penalti_NN.json`) y llevan el estilo de la competición (Europa, Copa...).
  **Aviso:** ESPN no documenta su formato; el motor lee banderas (`redCard`, `yellowCard`) y el texto del evento. Es doble amarilla si el texto lo dice o si el jugador ya tenía una amarilla antes en el partido.
  El penalti solo se publica si se sabe que lo lanza el rival y que fue «parado» (no «fallado»). Hay que comprobarlo con el primer partido real. Prueba sin internet: `python directo.py --desde fixtures/espn_directo_tarjetas_EJEMPLO.json`.
- **Resultado final:** escudos más grandes (y el marcador algo más pequeño cuando hay goleadores, para dar sitio a escudos y caras). Con muchos goleadores el espacio manda y todo se hace algo más pequeño.
- `caras.py`: `posicion_de(nombre)` (se usa para saber si el nombre de un penalti parado es un portero del Celta).

## Novedades v83
- **Caras más grandes en el resultado final:** las caras de los goleadores del Celta crecen (hasta ~96 px con pocos goles) y se ve la cabeza entera. Para darles sitio, cuando el resultado lleva caras
  el marcador se reduce un poco; con muchos goleadores las caras se hacen más pequeñas (se adaptan al espacio). La historia de gol se queda igual que en la v82.

## Novedades v82
- **Rediseño de la cara del goleador en la historia de gol:** ya no es un círculo pequeño. El jugador va recortado, sobre el fondo, con un resplandor detrás y el nombre justo debajo;
  la línea «@cuenta» va en una píldora bajo la barbilla (la mención de Instagram se pone encima). El tamaño de la cara se calcula según el hueco (nombre en dos líneas, «de penalti»...).
- **Interruptores** al principio de `generar_historia.py`: `CARAS_EN_GOL = False` quita la cara (y con ella la etiqueta y el crédito) de las historias de gol;
  `CARAS_EN_RESULTADO = False` quita las caras de la lista de goleadores del resultado. Basta cambiar `True` por `False` y subir el archivo.

## Novedades v81
- **Historia de gol:** etiqueta (mención pulsable) al goleador cuando es del primer equipo y se conoce su Instagram. Se reserva una línea «@cuenta» bajo su foto y la mención se coloca encima.
  El texto sugerido también lo menciona. Si Instagram rechaza la cuenta, la historia sale igual sin etiquetar y Telegram avisa.
- **Resultado final:** los goleadores del Celta (primer equipo) llevan su cara en la lista de goleadores. Sin foto para el Fortuna, el femenino ni los goles en propia puerta.
- **Crédito automático:** siempre que una historia lleva caras (goles, resultados, cumpleaños), el texto sugerido añade «📸 Fotos: Web oficial del RC Celta (@rccelta)» (`retocar_tras_generar` en `diario.py`).
- `caras.py`: `instagram_de(nombre)` devuelve la cuenta del jugador reconocido.

## Novedades v80
- **Gol en directo de Europa League:** ahora lleva el fondo del estadio de Europa y los colores de Europa (naranja), como el resto de historias europeas. Antes salía con la grada de LaLiga.
  Lo decide `foto_especial()` en `generar.py` (partidos con `logo: europa`); los goles de las demás competiciones no cambian.

## Novedades v79 (importante: arreglo de historias que no se generaban)
- **ERROR CORREGIDO desde la v71:** `generar_historia.py` tenía la función `_brillo` definida dos veces con parámetros distintos (la de «Tesouros Celestes» pisaba a la de partidos).
  Por eso **no se generaban las historias de próximo partido, resultado, gol ni directo (inicio/descanso)**. Ahora la segunda se llama `_brillo_suave`. Probadas las 27 historias de ejemplo y datos reales.
- **Foto del goleador** en la historia de gol (`caras.py` busca la cara por el nombre: «Iago Aspas», «I. Aspas» o «Aspas»). Si hay duda (nombre de pila suelto, jugador sin foto) o es gol en propia puerta,
  la historia sale como siempre, sin foto. Con foto, el diseño se compacta y lleva el crédito «Fotos: Web oficial del RC Celta (@rccelta)», también en el texto.
- **Aviso por Telegram si el motor falla** (solo ejecuciones completas o lanzadas a mano; las rápidas no avisan por fallos puntuales de red). Va en `diario.yml`.
- Token de Instagram: según esta guía (paso 3) es el `access_token` de la página, que no caduca; por eso no se añade aviso de caducidad.

## Novedades v78
- Cuentas de Instagram añadidas a Coke Carrillo, Caio Barone, Joel López, Óscar Marcos y Stefan Bajcetic (solo `cumpleanos.json`). Solo falta Fredi Álvarez.

## Novedades v77 (etiqueta de verdad al jugador en la historia de cumpleaños)
- **Corrección de lo dicho en v76:** la API de Instagram **sí** permite mencionar usuarios en historias (`user_tags`, desde julio de 2025). La v77 lo usa:
  la historia de cumpleaños sale con la mención pulsable a la cuenta del jugador (sobre la línea «@cuenta» de la imagen). La cuenta se guarda en la cola (`etiquetas`).
- Si Instagram rechaza la etiqueta (cuenta mal escrita, inexistente...), la historia **se publica igual sin etiquetar** y Telegram avisa de qué cuenta falló.
- No he podido probarlo contra Instagram real desde aquí (solo con una API simulada). Compruébalo con el próximo cumpleaños; hay que tener en cuenta que el permiso
  `instagram_business_content_publish`/`instagram_content_publish` de tu token debe estar activo (el mismo que ya usas para publicar).

## Novedades v76 (cuentas de Instagram en los cumpleaños)
- `cumpleanos.json` lleva ahora el campo `"instagram"` de 28 jugadores (sin la @). Sin cuenta: Coke Carrillo, Caio Barone, Joel López, Óscar Marcos, Stefan Bajcetic y Fredi Álvarez; añadirla es poner `"instagram": "cuenta"` en su línea.
- La historia de cumpleaños muestra **@cuenta** bajo el nombre, y el texto sugerido (Telegram) la menciona. **Ojo:** en la imagen es solo texto; Instagram no permite
  etiquetas pulsables en historias publicadas por API (eso solo se puede poner a mano al subirla desde el móvil).
- `diario.yml` (v75): casilla **forzar** en «Run workflow» para volver a generar lo de hoy aunque ya esté enviado.

## Novedades v75 (arreglo del paso de guardado de la v74: `pull --rebase --autostash`, que fallaba si había archivos modificados sin guardar)

## Novedades v74 (historias repetidas: parte médico y clasificación)
- **Causa 1 (mía): el zip llevaba `estado/publicado.json` vacío (`{}`).** Al subir una versión nueva por la web de GitHub, ese archivo pisaba la lista de
  lo ya publicado y la siguiente ejecución volvía a generar y mandar todo lo de «hoy» (parte médico del Celta y del Fortuna, clasificación...).
  **Ahora el zip NO lleva la carpeta `estado/`**: al subir la versión nueva no se toca el estado del repositorio. (No subas nunca `estado/` desde un zip.)
- **Causa 2: el guardado del estado podía fallar sin avisar.** Si durante la ejecución entraba algo en `main` (una subida a mano), el `git push`
  se rechazaba y `publicado.json` no se guardaba. Ahora el paso «Recordar lo ya generado» hace `pull --rebase` y reintenta (4 veces) y, si no puede, falla
  en rojo para que se vea. **Este cambio es de `.github/workflows/diario.yml`: hay que reemplazar ese archivo en GitHub a mano.**

## Novedades v73 (las 10 caras que faltaban y la fecha de Hugo Burcio)
- **Hugo Burcio cumple el 31/10/2006** (se quita «pendiente» de `cumpleanos.json`): ya sale en las historias de cumpleaños el 31 de octubre, con su foto.
- **10 caras nuevas** en `assets/caras/` (394 KB en WebP; los PNG pesaban 3 MB): Andrés Antañón, Caio Barone, Coke Carrillo, Couhaib Driouech, Hugo Álvarez, Joel López, Óscar Marcos, Stefan Bajcetic, Williot Swedberg y **Hugo González** (el archivo se llamaba solo «hugo.png»; se ha asignado a Hugo González por descarte, porque Hugo Álvarez y Hugo Burcio tienen su propio archivo).
- Ya hay foto de **33 de las 34 personas** de `cumpleanos.json`. Solo falta **Fredi Álvarez** (adestrador del Fortuna), que sigue saliendo con el diseño de siempre (círculo con la edad) y sin crédito.
- Se han generado las 34 historias de cumpleaños de prueba (con foto y sin ella) sin errores; los nombres largos caben.

## Novedades v72 (caras de los jugadores en los cumpleaños)
- Las historias de **cumpleaños** llevan ahora la cara del jugador (recortes de la web oficial del RC Celta): el jugador sale de un círculo celeste, la edad va en una insignia y debajo van el nombre, la posición con la fecha y «Parabéns da Marexada Celeste!».
- **Crédito obligatorio:** cuando se usa una foto, la imagen lleva abajo «Fotos: Web oficial del RC Celta (@rccelta)» con una cámara dibujada, y el texto de Telegram termina con «📸 Fotos: Web oficial del RC Celta (@rccelta)».
- Las 23 fotos están en `assets/caras/` (WebP con fondo transparente, 36 KB de media; los PNG originales pesaban 6,7 MB). Cada archivo se llama como el nombre en `cumpleanos.json` pasado a minúsculas, sin tildes y con guiones: `javi-galan.webp`, `iago-aspas.webp`, `ionut-radu.webp`…
- **Para añadir la cara de alguien:** deja su recorte (idealmente 356×550, fondo transparente) en `assets/caras/` con ese nombre y listo. Quien no tiene foto sigue saliendo con el diseño de siempre (círculo con la edad), sin crédito.
- (La lista de quién no tenía foto se ha quedado anticuada: ver v73.)

## Novedades v71 (Tesouros Celestes, con las fotos de la peña de fondo)
- La sección de los miércoles se llama ahora **TESOUROS CELESTES** (cabecera, pie de Telegram y avisos). Se ha quitado el número de edición.
- **Fotos de fondo de la peña** (carpeta `assets/fondos_tesouros/`): el recorte de periódico «El Celta, un grande en Europa» sale en las 35 efemérides europeas (las de la categoría Europa / Gran noite europea y las que hablan de Champions, UEFA, Recopa, EuroCelta…), y la foto histórica de la bandera en todas las demás. Si dejas más fotos en esa carpeta, el programa las va rotando: las que empiezan por `europa_` son para las noites europeas y las demás para el resto. La foto apaisada se usa a todo el ancho y nítida (es pequeña, 640×360) sobre una versión desenfocada de sí misma; la vertical ocupa toda la historia.
- **«HAI 27 ANOS»**: ya no es un recuadro; ahora es un sello tipográfico con el número enorme entre «HAI» y «ANOS» y filetes con rombos a los lados.
- **Invitación a deslizar**: pastilla oscura con el texto en blanco y más grande, y tres flechas que se van apagando.
- El fondo se oscurece por zonas: la foto se ve en el centro y queda oscura donde hay texto, para que siempre se lea.

## Novedades v70 (imagen de las efemérides más seria y editorial)
- Nuevo diseño del Almanaque, pensado como publicación de referencia y no como cartel: cabecera «ALMANAQUE CELESTE · Nº 001» (el número es el de la edición: del 1 al 209), marco fino con esquinas, fondo de foto antigua más oscuro y sobrio, y luz suave tras el protagonista.
- **Portada:** placa de fecha (día enorme | mes y año), los dos escudos con doble aro y el nombre de cada club, placa «HAI 20 ANOS» y titular en serif. Si el partido no tiene rival claro (fundación, ascenso…), sale el escudo del Celta solo.
- **Historia 2:** marcador gigante con los escudos, los datos en un panel con rótulo «A HISTORIA EN DATOS» y los protagonistas en cursiva.
- **Historia 3:** «E TI?», el peche en cursiva, la pregunta en una placa y «CÓNTANOLO POR MENSAXE». Barras de avance 1-2-3 en las historias 2 y 3.
- Nuevas tipografías libres incluidas en `assets/fuentes`: Big Shoulders (números y rótulos, estilo marcador de estadio) y Lora (textos, serif editorial), además de Poppins.
- Corregido el resplandor tras los escudos, que dejaba cortes rectos.

## Novedades v69 (el horario de GitHub deja de coincidir con cron-job)
- cron-job.org lanza el modo rápido cada 5 minutos (:00, :05, :10…). El horario propio de `diario.yml` pasa a **cada 10 minutos en los minutos :02, :12, :22…** de 15:00 a 00:52 (invierno), como copia de seguridad: nunca coincide con cron-job. Si una ejecución de cron-job falla, la de GitHub lo recoge en pocos minutos.
- Las ejecuciones se hacen de una en una (`concurrency`), y las webs delicadas siguen con su freno (rccelta.es 1 vez por hora; besoccer y futbolme cada 10 min).

## Novedades v68 (Almanaque en gallego, imagen nueva y modo rápido cada 5 minutos)
- **Textos en gallego.** `assets/almanaque.json` sale ahora del Excel «Almanaque_Celta_48_meses_GL.xlsx» (209 miércoles, del 18/11/2026 al 13/11/2030). `convertir_almanaque.py` entiende el Excel en español y en gallego.
- **Imagen nueva de las 3 historias del miércoles.** Portada: el año enorme de fondo, rayos de luz celestes, escudos con brillo, cinta inclinada «HAI 20 ANOS», fecha completa en gallego y titular en mayúsculas con «DESLIZA PARA VER A HISTORIA». Historia 2: marcador gigante con escudos y los datos en tarjeta, con los protagonistas. Historia 3: «E TI?», el cierre y la pregunta en un recuadro grande con «CÓNTANOLO POR MENSAXE». Si el titular empezaba por «Hai 13 anos: …» se quita ese comienzo en la portada (ya lo dice la cinta).
- **Modo rápido cada 5 minutos** (lo lanza cron-job.org cada 5 minutos; ver v69 para el horario de GitHub). Para no parecer un robot hay un **freno por web** en el modo rápido: rccelta.es como mucho **1 vez por hora**; besoccer.com y futbolme.com cada 10 minutos. Los goles, el inicio y el descanso salen de ESPN/TheSportsDB (datos abiertos) y se miran cada 5 minutos. Las 3 ejecuciones completas del día consultan siempre. Se puede cambiar con las variables `MIN_RCCELTA`, `MIN_BESOCCER` y `MIN_FUTBOLME` (minutos). La hora de la última consulta se guarda en `estado/consultas_web.json`.
- Si usas cron-job.org para lanzar el flujo, no hace falta duplicar: o el horario de `diario.yml` o cron-job, pero no los dos a la vez.
- Ojo con los minutos de GitHub Actions: cada 5 minutos son unas 120 ejecuciones al día. En un repositorio público no hay límite; en uno privado la cuota gratuita (2000 min/mes) se gasta en pocos días.

## Novedades v67 (Almanaque Celta + escudos de Europa)
- **Miércoles = Almanaque Celta.** Cada miércoles (a partir de las 19:00) salen **3 historias** con los textos del Excel «Almanaque Celta 48 meses»: 1) gancho, 2) datos (con marcador y escudos si es un partido) y 3) cierre con la pregunta para la afición. Cubre del 18/11/2026 al 13/11/2030 (209 miércoles). Hoy, 18/11/2026: «20 años de una victoria celeste en Riazor» (Deportivo 0-1 Celta).
- El programa NO lee el Excel: lee `assets/almanaque.json` (228 KB). Si cambias textos en el Excel: `pip install openpyxl` y luego `python convertir_almanaque.py TuExcel.xlsx` (regenera el json) y sube el json.
- Los textos salen tal cual están en el Excel (se quitan solo los emojis, que la tipografía no puede dibujar, y la pregunta final si ya está repetida en el recuadro).
- Nuevo diseño `almanaque` en `generar_historia.py` (mismo fondo de «foto antigua» y marco que la portada de la historia celeste). Escudos de los dos equipos cuando el dato trae marcador o rival y el club tiene escudo; si no, solo el del Celta.
- El buscador automático de partidos históricos en ESPN (v63) queda de reserva: solo se usa si un miércoles no está en el Excel. Mientras haya Excel ya no calienta su caché de lunes a martes.
- **20 escudos nuevos** de equipos europeos (Arsenal, Aston Villa, Borussia Dortmund, Club Brugge, Fenerbahçe, Feyenoord, Galatasaray, Liverpool, Lille, Manchester United, PSV, Lens, Roma, Shakhtar, Slovan Bratislava, Slavia Praha, Sporting CP, VfB Stuttgart, AEK Atenas y Oporto), reducidos a 360 px y 128 colores como los que ya había: 244 KB en total (12 KB cada uno, en vez de 2,7 MB originales). Los otros 20 del paquete ya estaban y se han dejado como estaban.
- No incluye la v66 (la de espaciar las consultas a rccelta.es): esta versión está hecha sobre la v65.

## Novedades v65 (rccelta.es da «403 Forbidden»)
- Síntoma: noticias, parte médico y entradas fallaban a la vez con `HTTP Error 403: Forbidden`. A diferencia del 502, un 403 no es una caída: la web rechaza la petición.
- `red.py` ahora identifica todas las descargas como un navegador Chrome normal (cabeceras completas) en lugar de «compatible; MarexadaCeleste/1.0». Es lo primero que suelen filtrar las webs.
- Si rccelta.es sigue respondiendo 403, el programa deja de insistir al segundo intento (no se martillea una web que nos bloquea) y avisa: «rccelta.es bloquea las peticiones (HTTP 403 Forbidden); no es un fallo pasajero».
- Si tras esto sigue el 403, lo más probable es que bloqueen las IP de GitHub Actions y no el nombre del programa; en ese caso hay que cambiar desde dónde se descarga, no el código.

## Novedades v64 (fondos propios)
- Tres fotos nuevas en `assets/fondos/`: `fondo_victoria.jpg` (resultado con victoria del Celta, primer equipo), `fondo_inicio.jpg` (inicio de partido del Celta, primer equipo) y `fondo_europa.jpg` (todos los partidos de Europa League: previa, próximo partido, convocatoria, alineación, inicio, descanso y resultado).
- Las fotos se colocan sin deformar (nítidas arriba, fundiéndose con el color de la competición hacia abajo). El resto de historias no cambia. Si en Europa League gana el Celta, manda la foto de Europa.
- Para cambiar una foto, basta con sustituir el archivo por otro con el mismo nombre.

## Novedades v63
- **«ESTA SEMANA NA HISTORIA CELESTE»**, todo automático. Cada miércoles (a partir de las 19:00) sale una **portada** y después **una historia por partido** (hasta 3). El programa busca solo en ESPN los partidos del Celta de temporadas pasadas que cumplen años esa semana (±3 días), de **Copa del Rey, Europa (Europa League/Champions) y LaLiga**, y elige los más interesantes: solo victorias del Celta; puntúan más Europa y Copa, las goleadas y los rivales grandes.
- Las de `efemerides.json` marcadas `"revisada": true` entran siempre y primero (son las comprobadas a mano).
- **Foto de la portada**: se usa `assets/fondos/historia.jpg` (si no existe, una provisional).
- Seguridad: los goleadores solo salen si cuadran con el marcador y no hay goles en propia puerta. Si ESPN no responde, no se inventa nada.
- Nuevo `historia.py` y `fixtures/espn_historia_EJEMPLO.json` (para probar sin internet). La caché se guarda en `estado/historia_cache.json`: la primera vez se descargan las temporadas poco a poco (máx. 2 min por ejecución) y el miércoles solo publica cuando el histórico está completo.

## Novedades v62 (rccelta.es caída: 502 / tiempo agotado)
- Nuevo `red.py`: las descargas de rccelta.es (parte médico, entradas, noticias) reintentan 3 veces (pausas de 3 y 8 s) si la web devuelve 502/503/504 o no contesta.
- Si sigue caída, se marca como «caída» y el resto de peticiones fallan al instante: antes `entradas.py` probaba decenas de direcciones y se cortaba a los 4 minutos («tardó demasiado»); ahora termina en ~11 s.
- Los fallos pasajeros de la web ya no salen como «ERROR»: van en un apartado aparte («Fallos pasajeros de la web (no hay que hacer nada)») y no disparan por sí solos un mensaje de Telegram. Se reintentan solos en la siguiente ejecución.
- Los errores definitivos (404, cambio de formato de la web…) se siguen avisando como antes.

## Novedades v61
- Menos brillo alrededor de los escudos (próximo partido, resultado y gol).
- Cada equipo con su color también en el parte médico (Celta Fortuna = turquesa, aunque no lleve logo de competición) y en las clasificaciones: la fila destacada usa el color de la competición.
- En los equipos/competiciones con color propio la foto de fondo se desatura un poco, así el turquesa, el lila, el rojo y el naranja se notan de verdad.
- Bordes de las tarjetas (fecha, goleadores) en el color de la competición y viñeteado más suave para que el blanco de los títulos no se apague.

## Novedades v60 (diseño de las historias)
- **Color por competición**: LaLiga = celeste, Copa del Rey = rojo, Europa League = naranja, LaLiga Hypermotion (Celta Fortuna) = turquesa, AS Celtas femenino = lila. Cambia el fondo, los rótulos, las píldoras y el halo.
- **Próximo partido**: cuenta atrás en píldora («FALTAN 3 DÍAS», «MAÑÁ», «HOXE», hasta 14 días antes), resplandor tras los escudos y «VS» más grande.
- **Resultado**: marcador más grande con borde y resplandor, el que gana en el color de la competición y su escudo resaltado.
- **Acabado en todas las historias**: sombra suave en los textos, halo de color arriba, viñeteado en los bordes y grano muy fino.
- Para probar la cuenta atrás con otra fecha: `MAREXADA_HOY=2026-11-20 python generar.py datos_ejemplo/proximo_celta_EJEMPLO.json salida.jpg`.

## Novedades v59
- Arreglo en `instagram.py`: al crear por primera vez la rama «imagenes» daba el error `'default_branch'` (la prueba de v58 falló por eso; la publicación real habría fallado igual).
  Ahora la rama se crea a partir del commit que ejecuta el workflow.

## Novedades v58
- **Prueba de publicación real** sin activar el diario: nuevo workflow «Prueba de Instagram» (`.github/workflows/prueba-instagram.yml`) y `python instagram.py --prueba`.
  Publica UNA historia fija («PRUEBA DE PUBLICACIÓN») en la cuenta, aunque `IG_SIMULACRO=1`. Hay que escribir SI en la casilla de confirmación. No toca la cola ni el diario.

## Novedades v57
- **Publicación automática en Instagram** (historias): `instagram.py` + guía de montaje en `INSTAGRAM.md`. Las imágenes se alojan en la rama `imagenes` del repositorio (público),
  se apuntan en `estado/cola_instagram.json` y se publican con la API oficial. Avisos por Telegram (✅ publicada, ⏱️ caducada, ❌ error). Modo prueba `IG_SIMULACRO=1` y freno `IG_PAUSA=1`.

## Novedades v56
- Arreglo del directo (goles, inicio y descanso): la lista de partidos del equipo en ESPN (`/schedule`) solo trae los ya terminados, por eso un partido en juego no se veía
  (comprobado con el Albacete – Celta Fortuna del 16/11). Ahora `directo.py` mira además `/schedule?fixture=true` y el marcador de la liga (`/scoreboard`).
- Nuevo `directo_log.txt` dentro de `salida/AAAA-MM-DD/datos/` (artifact «historias»): dice qué ha visto ESPN en cada revisión (eventos y estados), para comprobar el directo.

## Novedades v55
- El «Hoxe xogamos!» del día del partido (Celta, Fortuna, AS Celtas Fem) ya es una publicación independiente del «Mañá xogamos!»: antes, si el de «Mañá» ya había salido,
  el del día del partido no salía. No sale si el partido ya ha empezado.

## Qué hay en el zip
- `generar.py`: lee un JSON y crea la imagen (1080x1350, vertical de Instagram).
- `rccelta.py`: lee el título y el texto de una noticia del club y la convierte en ese JSON.
  Entiende hoy, del primer equipo y del Celta Fortuna: convocatorias (con dorsales, bajas por lesión y
  por sanción) y crónicas (resultado, goleadores, jornada, competición). Reconoce el club rival y elige su escudo.
- `fixtures/`: noticias reales del club: primer equipo (Celta–Levante, convocatoria y crónica; Celta 1-2 Union Saint-Gilloise)
  y Celta Fortuna (convocatorias ante Córdoba, Burgos y Sporting; crónica del Celta Fortuna 2-2 Córdoba).
- `datos_reales/`: el JSON que sale de esas noticias.
- `datos_ejemplo/`: JSON de ejemplo (los dos resultados `EJEMPLO` son inventados).
- `ejemplos/`: imágenes generadas (`real_*` salen de las noticias reales del club).
- `assets/`: fondos, 74 escudos con `equipos.json`, tipografía Poppins.

## Cómo usarlo
1. `pip install pillow`
2. `python generar.py` (genera todos los ejemplos) o
   `python generar.py datos_ejemplo/convocatoria_celta_osasuna.json salida.png`

## Formato de los datos
Todos llevan: `tipo` (convocatoria, alineacion o resultado), `competicion` (liga o europa),
`local` y `visitante` (nombre del escudo, por ejemplo `celta-vigo`, `real-madrid`; la lista está en
`assets/equipos.json`), `jornada`, `lugar` y `fecha_hora`. Opcional: `tag` para cambiar la etiqueta de arriba.
- convocatoria: `convocados` = grupos (Porteiros, Defensas...) con la lista de jugadores.
- alineacion: `once`, `suplentes` y `entrenador` (opcional).
- resultado: `goles_local`, `goles_visitante`, `goleadores_local` y `goleadores_visitante`.
Cada jugador puede ser un texto ("Iago Aspas") o `{"dorsal": 10, "nombre": "Iago Aspas"}`.
El texto se ajusta solo si hay nombres largos o más jugadores de lo normal.

## Decisiones tomadas
- Contenido: convocatorias, alineaciones, resultados, lesiones (parte médico de la web del club)
  y fichajes (solo con anuncio oficial). Del Celta, Celta Fortuna y AS Celtas.
- Más contenido para llegar a dos publicaciones al día: cuenta atrás, clasificación, efemérides,
  Celta Fortuna / cantera, AS Celtas, cumpleaños, entradas, recuerdos de viajes (galería de la web),
  merchandising (web) y "hazte socio".
- Ventajas de socio para las publicaciones de captación: prioridad en entradas de visitante,
  gestión de entradas por la peña, descuentos en merchandising, sorteos, viajes organizados a dos
  partidos fuera, porra semanal con premio, liga propia en Biwenger y más sorpresas.
- Idioma: gallego, como la web.
- Alineación: se publica como lista (once inicial, suplentes y entrenador), como hace el club.
- Fondo azul con la foto de Balaídos para LaLiga y Copa; fondo negro y naranja con el trofeo
  para la Europa League.
- Fuente de datos: rccelta.es. Todo gratis (GitHub Actions + API oficial de Instagram,
  cuenta profesional).

## Novedades v53
- **Goles del Celta en directo («¡GOOOOOOL!»)**: vuelve la historia por gol (se quitó en v51), ahora con diseño propio: tu foto de la grada (`assets/fondos/fondo_gol.jpg`),
  «¡GOOOOOOL!», goleador, minuto (con «de penalti» o «en propia puerta» si toca), marcador en ese momento con los dos escudos (el del equipo que marca, resaltado), logo de la
  competición, «EN DIRECTO», logo de la peña y la web. Funciona en LaLiga, Copa del Rey (tono rojo) y Europa League (tono naranja). Solo salen los goles **del Celta**
  (primer equipo); los del rival no se publican. Si hay dos goles entre dos revisiones salen las dos imágenes, cada una con su marcador. Un gol de hace más de 30 min de juego
  no se saca (por si el programa estuvo parado). Un gol en propia puerta del rival cuenta como gol del Celta.
- **Celta Fortuna en directo**: «COMIENZA EL PARTIDO» y «DESCANSO» (con marcador y goleadores de la primera parte), igual que el primer equipo. El final ya salía por `resultados.py`.
  El Fortuna no lleva historia por gol.
- `directo.py` ahora vigila los dos equipos (ESPN: LaLiga, Europa League, Copa y Hypermotion). Prueba sin internet: `python directo.py --desde fixtures/espn_directo_EJEMPLO.json --salida /tmp/prueba`.
- Nuevo tipo de historia `gol` (`generar_historia.py`, función `gol`). Ejemplo: `datos_ejemplo/gol_celta_EJEMPLO.json` → `ejemplos/gol_celta_EJEMPLO.jpg`. Campos: `goleador`, `minuto`,
  `goles_local`, `goles_visitante`, `lado` (`local`/`visitante`: quién marca), `modo` (`""`, `penalti` o `propia`) y `titulo` (opcional, por defecto «¡GOOOOOOL!»).
- Arreglo: el Getafe (y otros clubes cuyo nombre en la base lleva «C.F») no salía con escudo cuando la fuente lo llamaba solo «Getafe».
- Ojo con el retraso: el programa mira cada 15 min (30 min por la mañana), así que el gol puede salir con unos minutos de retraso. Para acortarlo, cambiar el `cron` de
  `.github/workflows/diario.yml` a `*/5` (en un repositorio privado de GitHub gasta más minutos gratuitos al mes).

## Novedades v52
- Fondos distintos por tipo de historia (misma capa azul y mismo pie, solo cambia la foto): convocatoria y alineación → vestuario; parte médico → Ciudad Deportiva;
  clasificación → mural de Balaídos; el resto sigue con la grada. Se configura en `FONDO_POR_TIPO` (`generar_historia.py`); fotos en `assets/fondos/fondo_*.jpg`.

## Novedades v51
- Directo del Celta simplificado: ya no hay publicación por gol. Solo salen (los días de partido del Celta, primer equipo): inicio del partido, descanso
  (con marcador y goleadores de la primera parte; si se pasa el descanso entre revisiones se reconstruye con los goles ≤ 45') y el resultado final de siempre.

## Novedades v50
- Arreglo: el AS Celtas Fem ya no puede salir como «RESULTADO FINAL» al empezar el partido (marcador en directo 0-0). Se recuerda la hora de inicio
  (`estado/agenda.json`) y no se da por terminado hasta 115 min después; además `besoccer.py` exige «FIN» en la página.
- Nuevo `directo.py` (solo Celta, primer equipo): al empezar el partido saca «COMIENZA EL PARTIDO» y con cada gol «¡GOL!» con marcador y goleadores;
  después sigue saliendo el resultado final de siempre. Se vigila cada 15 min (workflow `diario.yml`), así que llegan con un retraso de unos minutos.

## Novedades v49
- El mensaje de Telegram ya no lleva el «Control de actualidad» (ocupaba mucho texto). Sigue apareciendo completo en `resumen.md` (artifact `historias`).
  Los avisos de error sí siguen llegando a Telegram.

## Novedades v48
- El pie alterna entre dos versiones, una por historia: escudo azul + letras, o letras + escudo rojo (nunca los dos a la vez). `LOGO_PIE` en
  `generar_historia.py`: `"alternar"` (por defecto), `"azul"`, `"rojo"` o `"ambos"`.

## Novedades v47
- Pie simplificado: se quita el escudo rojo (sobrecargaba). Queda el escudo azul + letras MAREXADA CELESTE + la web. Para volver a verlo: `LOGO_PIE = "ambos"`.

## Novedades v46
- Nuevo pie de todas las imágenes (`_pie_marca` en `generar_historia.py`): escudo azul de la peña + letras MAREXADA CELESTE (más pequeñas) + escudo rojo,
  los tres en la misma fila y con el escudo rojo centrado verticalmente con las letras. Logos más grandes.
- Calidad: el logo de texto se ha separado en `assets/marca/logo_marexada_letras.png` y `logo_marexada_rojo.png` (recortes de `logo_marexada_texto.png`
  sin reescalar) y cada logo se reduce una sola vez con LANCZOS desde su original grande.
- `LOGO_PIE = "ambos"` (por defecto) enseña los dos escudos; con `"alternar"` sale un día solo el azul y otro solo el rojo (nunca los dos).

## Novedades v28
- Se quita el `diario.yml` suelto de la carpeta principal del ZIP (era una copia vieja que confundía): el archivo que vale es SOLO `.github/workflows/diario.yml`.
  GitHub únicamente ejecuta los archivos de esa carpeta. Tiempo máximo de cada ejecución: 5 minutos.

## Novedades v27
- ARREGLO IMPORTANTE: el programa no leía la fecha de las noticias de rccelta.es (salía `_fecha: null`) y por eso las convocatorias y las crónicas
  NO llegaban a publicarse. Ahora `noticias.py` tolera «RC Celta 12-noviembre-2026» pegado o separado, prueba también los metadatos de la página
  y avisa en el resumen si una noticia no tiene fecha o no se puede interpretar. `CANDIDATA` ya no exige que la convocatoria empiece el título.
- `diario.py`: si una convocatoria no trae fecha de noticia, vale si el partido es hoy, mañana o pasado mañana (fecha del partido del propio texto).
- Ejecuciones rápidas más espaciadas: cada 30 minutos (10:05-14:35 y, de jueves a lunes, 15:05-23:35, horas de invierno). Consumo orientativo: unos 29 minutos
  de Actions al día (≈ 880 al mes de los 2.000 gratuitos).

## Novedades v26
- MODO RÁPIDO (`python diario.py --modo rapido`): solo convocatorias y resultados (fuentes: calendario, noticias de rccelta.es, resultados y AS Celtas).
  Se ejecuta cada 15 minutos de 10:00 a 14:45 (convocatorias) y cada 20 minutos de 15:00 a 23:40, de jueves a lunes (resultados), horas de invierno.
  Antes de gastar tiempo mira `estado/agenda.json`: si no hay partido de nadie entre ayer y dentro de 2 días, termina enseguida.
  En modo rápido Telegram manda SOLO la foto con su texto (con ⚡ delante), sin el resumen, y no avisa de errores (esos salen en las completas).
- Ejecuciones COMPLETAS (parte médico, entradas, cumpleaños, clasificaciones, resumen del día): 07:00, 17:30 y 23:30 (invierno) y al pulsar Run workflow.
- `estado/agenda.json`: fechas de los partidos cercanos; la crea la primera ejecución completa y la actualizan todas.
- `diario.yml`: una sola ejecución a la vez (concurrency), caché de pip y `estado/` completo en el commit.
- `plantillas/esta_semana_na_historia_celeste_EJEMPLO.json`: plantilla de la portada de la serie de los miércoles (solo cambian los datos cada semana).
- Consumo orientativo: unos 45 minutos de GitHub Actions al día (≈1.350 al mes; el plan gratuito de un repositorio privado trae 2.000).

## Novedades v25
- El pronóstico da peña tiene diseño PROPIO, verde, para distinguirlo del resto (fondo `assets/fondos/pronostico_verde.jpg` con el escudo «Sempre Celta · dende 1923»):
  título grande, escudos, píldora menta con día y hora, «Cal será o resultado?» y tres círculos 1 · X · 2 con el nombre de cada opción.
  La gente responde a la historia o comenta con 1, X o 2 (no depende de las pegatinas de Instagram). El texto sugerido lo dice así.

## Novedades v24
- Pronóstico da peña (`generar_historia.py` tipo `pronostico`, `diario.py`): los VIERNES, si el Celta juega de viernes a lunes, sale una historia con los dos
  escudos y «Cal será o resultado?». Se crea a partir del calendario oficial (`proximo_celta.json`). El texto sugerido trae las opciones de la enquisa:
  1 (local) · X (empate) · 2 (visitante). La pegatina de enquisa de Instagram la pone la persona al subir la historia (la imagen deja libre la zona de abajo).
- Nuevo tipo `efemeride` (partido histórico, serie «Tal semana coma esta»): SOLO para hacerlo a mano; no está en el programa diario.
- El pronóstico pasa por el control de actualidad (el partido no puede haberse jugado y el texto no usa «hoxe/mañá»).

## Novedades v23
- CONTROL DE ACTUALIDAD obligatorio antes de generar la imagen de entradas (`diario.py`, `entradas.py`):
  1. fecha de la noticia: se guarda cuándo se publicó; solo se avisa de noticias de los últimos 2 días;
  2. fecha del partido: si ya se jugó, se descarta; si la noticia no trae fecha se contrasta con el calendario (próximo partido); si no se puede confirmar, se descarta;
  3. estado actual: la noticia se vuelve a descargar de rccelta.es justo antes de generar la imagen (se guarda la hora de la comprobación);
  4. lenguaje temporal: «hoy», «desde hoy», «mañana», «últimas horas»... se convierten en la fecha real de la noticia o la frase no se usa.
  El resultado de cada comprobación sale en `resumen.md`, apartado «Control de actualidad» (OK o DESCARTADA con el motivo).
- Entradas con el diseño de la competición: logo y colores de Copa del Rey (rojo), Europa League (naranja), LaLiga e Hypermotion; escudo del Salamanca UDS.
- Parte médico rediseñado: escudo del Celta arriba, filete con cruz, barra de acento, días de baja, fecha de actualización en gallego y 6 jugadores por imagen.
- Cumpleaños: la fecha va escrita («19 de novembro»), sin «hoxe».

## Novedades v22
- `cumpleanos.py` + `cumpleanos.json`: historia «FELIZ ANIVERSARIO» el día que cumple años un jugador o miembro del cuerpo técnico del Celta o del
  Celta Fortuna (edad en un círculo grande, nombre y posición). Los datos están en `cumpleanos.json`; para añadir o corregir a alguien se edita
  ese archivo en GitHub. Las líneas con `"pendiente": true` no se usan (Hugo Burcio, hasta confirmar su fecha: 22/05/2006 o 31/10/2006).
- Entradas: ahora con los escudos de los dos equipos (como el resto de historias) y, si el Celta o el Fortuna juegan fuera, el título
  pasa a «ENTRADAS VISITANTES» (también si la noticia habla de visitantes o desplazamiento). Si un rival no tiene escudo en `assets/escudos`,
  sale con sus siglas.

## Novedades v21
- `entradas.py`: avisa de las noticias de ENTRADAS del Celta y del Celta Fortuna que publica el club en https://rccelta.es/club/actualidad/<noticia>/
  (ejemplo: `entradas-celta-fortuna-real-valladolid`). La lista de la página de actualidad se carga con JavaScript, así que busca las noticias
  por la API de WordPress (`/wp-json/wp/v2/search?search=entradas`), por el mapa del sitio (sitemap) y por los enlaces de la página y de
  «Noticias recomendadas». Solo noticias de los últimos 8 días, de partidos que aún no se han jugado, sin As Celtas ni femenino ni canteira.
  Lee el partido, la jornada, la fecha y hasta 3 puntos (venta general y precio, prioridad de carnés, canje) y escribe `entradas_<noticia>.json`.
- Nuevo tipo de historia `entradas` (`generar_historia.py`). Ejemplo: `ejemplos/ejemplo_entradas_fortuna_valladolid.jpg`.
- `diario.py`: una historia por cada noticia de entradas nueva (la clave es el nombre de la noticia), con el enlace en el texto sugerido.
- SIN PROBAR con internet real: de las tres formas de encontrar la lista, ninguna se ha podido comprobar desde aquí. Si fallan, sale un aviso
  «ERROR entradas» en `resumen.md` y se guarda `entradas_DEBUG.txt` en `datos/` con lo que probó cada una.

## Novedades v20
- `partemedico.py`: parte médico del Celta y del Celta Fortuna desde rccelta.es (`/equipos/primer-equipo/parte-medico/` y `/equipos/celta-fortuna/parte-medico/`).
  Lee cada lesionado (nombre, fecha de lesión, diagnóstico, observaciones) y escribe `partemedico_celta.json` y `partemedico_fortuna.json`
  (7 lesionados por imagen; si hay más, `_2`, `_3`...). Si el parte está vacío, sale una historia «Sen baixas por lesión».
- Nuevo tipo `partemedico` (diseño historia 1080x1920, `generar_historia.py`). Ejemplo: `ejemplos/real_partemedico_celta.jpg`
  (datos del parte del Celta del 07/11/2026; el del Fortuna de `fixtures/` es inventado).
- `diario.py`: la historia del parte médico sale solo cuando el parte cambia (entra o sale alguien o cambia un diagnóstico; la «firma» del JSON).
  La primera vez saldrá el parte actual del Celta y del Fortuna.
- `diario.py`: Telegram avisa cuando hay historias nuevas o algún aviso de error, y además manda el resumen del día (con el contenido propio que
  toca hoy: noticia del día, efeméride...) UNA vez, en la primera ejecución de la mañana (de 05:00 a 13:00 hora de Madrid), o siempre que lances el
  trabajo a mano con Run workflow. Si Telegram falla, no se anota nada como hecho y se reintenta en la siguiente ejecución.
- `diario.yml`: ahora corre 6 veces al día (07:00, 13:00, 18:30, 20:00, 22:00 y 23:30 hora de invierno, aprox.).
- Probado con copias REALES de las dos páginas del parte (`fixtures/partemedico_REAL/`, descargadas por GitHub el 11/11/2026): los datos vienen en el HTML,
  no hace falta JavaScript. Si la página en español no existe, el programa prueba la gallega y la inglesa (los diagnósticos saldrían en inglés).

## Novedades v13
- `noticias.py`: convocatorias y crónicas del Celta y del Celta Fortuna desde rccelta.es, sin ayuda manual. Las páginas de categoría de la web
  (https://rccelta.es/categorias-actualidad-equipo/primer-equipo/) traen la lista de noticias dentro del HTML (comprobado hoy desde aquí),
  así que no hace falta navegador. Toma las noticias candidatas (título «Convocatoria del Celta…» o con marcador), las descarga, las
  interpreta con `rccelta.py` y deja `convocatoria_<equipo>.json` y `cronica_<equipo>.json` (la más reciente de cada tipo).
  Fortuna: se usa https://rccelta.es/categorias-actualidad-fundacion/celta-fortuna/ y, si falla, https://rccelta.es/fundacion/actualidad/
  (SIN comprobar). Alineaciones: no se generan (decidido).
- `diario.py`: saca la convocatoria el día que se publica (o al siguiente) y la crónica con goleadores al acabar el partido. Si hay crónica,
  no saca el resultado por marcador (si ya subiste el del marcador, sustitúyelo: el resumen lo avisa).
- Copa del Rey: las historias de partidos de Copa usan tu imagen: el logo de la Copa (recorte cuadrado de tu imagen) en el hueco del logo
  de la competición y el fondo de Balaídos teñido de rojo con rótulos en rosa claro (`usar_tema` en `generar_historia.py`).
  Ejemplo: `ejemplos/proximo_copa_EJEMPLO.jpg`. Si prefieres el fondo rojo liso de tu imagen, se cambia en un minuto.
- Probado SOLO con copias HTML reconstruidas a mano (`fixtures/rccelta_web_RECONSTRUIDO/`) a partir de los textos de las noticias reales; no
  con la web en directo. Dudas abiertas: si rccelta.es deja descargar las páginas desde los servidores de GitHub, y la estructura exacta del HTML
  de las noticias (si cambia, saldrá un aviso en `resumen.md`).

## Novedades v12
- `resultados.py`: resultado final por marcador del Celta (LaLiga, Europa League, Copa del Rey) y del Celta Fortuna (Hypermotion), con
  las fuentes de tu web: ESPN (`teams/<id>/schedule`) y TheSportsDB de respaldo. Crea `resultado_celta.json` y `resultado_fortuna.json`
  sin goleadores (esos vendrán de la crónica de rccelta.es) y sin jornada. Probado solo con `fixtures/espn_resultados_EJEMPLO.json`,
  construido a mano con el formato de ESPN (no son datos en directo).
- `diario.py` genera el resultado del Celta, del Fortuna y de AS Celtas Fem el mismo día o al día siguiente del partido, y ejecuta a las
  06:00 UTC y a las 22:30 UTC (el resultado de la tarde-noche). Lo ya generado no se repite.
- El anuncio de partidos ya estaba desde v11: «próximo partido» el día antes y el mismo día (Celta, Fortuna y AS Celtas Fem).

## Novedades v11
- `diario.py`: programa diario en MODO REVISIÓN. Lee calendario (tu web), clasificaciones y besoccer, decide qué historias tocan
  hoy (previa de la Kiev en casa; próximo partido el día antes y el mismo día de Celta, Fortuna y AS Celtas Fem; resultado del AS Celtas
  Fem; clasificaciones: lunes LaLiga, martes Fortuna, jueves AS Celtas Fem) y deja en `salida/AAAA-MM-DD/` las imágenes y un
  `resumen.md` con hora y texto sugeridos (en gallego, editables) y los avisos. Anota lo generado en `estado/publicado.json`.
  No publica en Instagram. Opcional: envío a Telegram (variables TELEGRAM_TOKEN y TELEGRAM_CHAT_ID; sin probar).
- `.github/workflows/diario.yml` (copia en `diario.yml`): ejecución diaria a las 06:00 UTC y botón para lanzarlo a mano; guarda las
  historias como archivo descargable (14 días). Instalación paso a paso en `INSTALAR.md`.
- Probado SOLO sin internet (`python diario.py --offline --hoy 2026-11-08`, con 5 días distintos). La primera ejecución real puede
  necesitar ajustes en los lectores; los avisos salen en `resumen.md`.
- Lo que sigue sin automatizar: noticias y crónicas/convocatorias/alineaciones de rccelta.es, efemérides, cumpleaños y contenido de peña.

## Novedades v10
- TODO SE PUBLICA COMO HISTORIA (1080x1920): también la Europa League, que antes usaba un diseño cuadrado de publicación.
  Todos los tipos (resultado, próximo partido, convocatoria, alineación, clasificación y previa) salen con el mismo diseño historia.
- Imágenes y ZIP ligeros: las imágenes se guardan en JPEG (calidad 86, ~300 KB) en vez de PNG (~1,6 MB); `python generar.py datos.json`
  crea `ejemplos/datos.jpg` (si pones nombre de salida .png, sale PNG). Escudos y logos reducidos (de 10,9 MB a 1,3 MB) y ejemplos en JPEG de calidad 72 (4,6 MB). El ZIP completo pesa unos 7 MB.
- `clasificaciones.py`: clasificación de LaLiga (Celta), Europa League (fase liga) y LaLiga Hypermotion (Celta Fortuna), con las
  MISMAS fuentes y comprobaciones que tu web (js/clasificacion.js): ESPN primero y TheSportsDB (lookuptable) como respaldo.
  Escribe `datos_reales/clasificacion_celta_{laliga,europa,fortuna}.json`. Prueba sin internet con
  `python clasificaciones.py --desde fixtures/web_respaldo_jornada8_LL_EL_HM.json` (son los datos de respaldo de la web, jornada 8/9).
  Las tablas largas (Europa, 36 equipos) salen en una ventana de 18 equipos alrededor del Celta («postos 17-34 de 36»).
- `calendario.py`: lee https://marexadaceleste.com/api/partidos (tu función de Netlify, que junta ESPN y TheSportsDB) y crea
  `proximo_celta.json`, `proximo_fortuna.json` y, solo si hoy el Celta juega en casa y la hora está confirmada, `previa_hoy.json`
  (la previa de la Cafetería Kiev). Si hoy no hay previa borra `previa_hoy.json`. Con esto ya se puede enganchar la previa de
  cada mañana de partido a la ejecución automática.
- Probado SOLO sin internet: `fixtures/partidos_api_EJEMPLO.json` está construido a mano con el formato de la función
  (no son datos en directo) y las clasificaciones de prueba son los respaldos de la web. Primera ejecución real = posible ajuste.
- Si `/api/partidos` devuelve lista vacía o falla, `calendario.py` termina con un error claro (en tu captura se veían errores 403 y CORS
  de TheSportsDB: es la ruta de respaldo del navegador, que solo se usa cuando `/api/partidos` no da partidos de LaLiga y Europa).

## Novedades v9
- Previa: cervezas rehechas como dos jarras con asa (cristal grueso, cerveza ámbar, espuma abundante) brindando.
  Se quita la frase «dúas horas antes do partido»: la hora de la previa (hora del partido menos 2 h) se calcula sola.
- (Corregido en v10) Aquí había un aviso de tabla desactualizada: era el texto de relleno de la web antes de cargar los datos; la tabla en directo va al día.

## Novedades v8
- Nuevo tipo `previa` (diseño historia 1080x1920, mismo fondo): «PREVIA · NA NOSA SEDE · CAFETERÍA KIEV», con dos cervezas
  brindando, la hora de la previa en grande (hora del partido menos 2 horas), «dúas horas antes do partido» y el partido
  (escudos, hora, lugar y fecha). Ejemplo: `datos_reales/previa_celta_levante.json` -> `ejemplos/real_previa_celta_levante.png`.
  Datos: `local`, `visitante`, `lugar` y `fecha_hora` con hora («Dom 08/11 · 18:30»); si no hay hora da un error claro.
  Las horas de antelación se pueden cambiar con `horas_antes` (por defecto 2).
- Regla del calendario: la mañana de cada partido del Celta en Balaídos se publica esta previa (el Celta Fortuna y los partidos
  fuera no la llevan). En partidos de tarde la previa va a mediodía de antelación; si el partido es por la mañana, publicarla
  a primera hora. Falta engancharlo a la ejecución automática (necesita la lista de partidos en casa).
- Logo de la peña en alta calidad (1024 px, el que se adjuntó) en `assets/marca/escudo_marexada.png`; en el pie de todas las
  imágenes de diseño historia sale algo más grande (164 px) y más nítido. Todas las imágenes de `ejemplos/` regeneradas.

## Novedades v7
- `besoccer.py`: lector de AS Celtas Fem. Lee la clasificación y la página de partidos de besoccer y escribe en `datos_reales/`
  `clasificacion_as_celtas_fem.json`, `resultado_as_celtas_fem.json` (último partido jugado) y `proximo_as_celtas_fem.json`
  (próximo partido, con hora si besoccer ya la publica). Uso: `python besoccer.py` (lee internet) o
  `python besoccer.py --clasif archivo.html --partidos archivo.html --hoy 2026-11-10`.
  Soporta Segunda Federación Femenina y Copa de la Reina (con penaltis). Si besoccer cambia y no encuentra la tabla o los
  partidos, da un error claro en vez de inventar datos.
- AS Celtas lleva el escudo del Celta. Los escudos que faltan en el pack salen con siglas (decidido: no importa).
- PROBADO SOLO CON COPIAS RECONSTRUIDAS: `fixtures/besoccer_*_RECONSTRUIDO.html` están escritas a mano a partir del texto de
  las páginas, no son el HTML original de besoccer. La primera ejecución real (GitHub Actions) puede necesitar un ajuste.
- La copia de la página de partidos que se usó era de septiembre: el `resultado_as_celtas_fem.json` de ejemplo es el 5-0 al
  Osasuna B (xornada 2), no el último partido real. Con la página en directo saldrá el último.
- Sin goleadores: besoccer los tiene en la página de cada partido, no en el listado. Pendiente.

## Novedades v6
- Nuevo tipo `clasificacion` (diseño historia 1080x1920): tabla completa con posición, escudo, equipo, PJ, DG y puntos;
  resalta la fila del equipo indicado en `destacado`. Ejemplo real: `datos_reales/clasificacion_as_celtas_fem.json`
  (AS Celtas Fem, Segunda Federación Femenina Grupo 1, tras 8 jornadas) -> `ejemplos/real_clasificacion_as_celtas_fem.png`.
  Los clubes sin escudo en `assets/escudos/` salen con sus siglas en un círculo azul.
- Diseño historia con tipografía Poppins (antes DejaVu) y la jornada visible en resultados y próximos partidos.
  En los resultados, la fecha y los goleadores tienen más separación.
- AS Celtas: solo el equipo femenino. Datos de besoccer, que se leen como texto sin JavaScript:
  clasificación https://es.besoccer.com/equipo/clasificacion/ud-mos y partidos https://es.besoccer.com/equipo/partidos/ud-mos
  (el nombre «ud-mos» es el del equipo anterior). Desde la v7 las lee `besoccer.py`. Conviene revisar los términos de uso de besoccer.
- Escudos de AS Celtas Fem: se han asignado los que ya estaban en el pack (Deportivo, Oviedo, Sporting, Eibar, Burgos,
  Racing, Osasuna, Rayo). Faltan Real Avilés, CD Arratia, Club Bizkerre, Victoria CF, Madrid CFF B y el propio AS Celtas.

## Diseño «historia» (novedad v5)
- LaLiga, Hypermotion (Celta Fortuna) y Copa usan el diseño de las demos de la peña: 1080x1920, título grande, logo de la
  competición, escudos redondos, fecha y hora en grande, escudo y web de la peña abajo. Código en `generar_historia.py`.
  Europa League sigue con el diseño anterior (1080x1350, fondo negro y naranja).
- Tipos: `proximo` (nuevo), `resultado`, `convocatoria` y `alineacion`. `generar.py` elige el diseño solo según `competicion`.
- Logos de competición y escudo de la peña en `assets/marca/` (recortados de las demos: 280 px; con los originales saldrían más nítidos).
- Fecha larga en gallego («Sábado 31 de outubro»). En los resultados sale la fecha de publicación de la crónica.
- FONDO PROVISIONAL: `assets/fondos/historia_provisional.jpg` es la foto de Balaídos del proyecto ampliada y desenfocada.
  Para usar la foto original de las demos, copiarla (1080x1920) como `assets/fondos/historia.jpg`: se usa sola.
- Posiciones (POR/DEF/MED/DEL) de las demos: el club no las publica en la convocatoria. Si el JSON trae `pos` en un
  jugador, sale «Nombre (POS)»; si no, solo el nombre. Falta una tabla de plantilla para rellenarlas.
- Próximo partido: ya se dibuja desde un JSON (`datos_ejemplo/proximo_*.json`); falta leer los datos de la web.

## Celta Fortuna (v4)
- Juega en LaLiga Hypermotion 2026/27 (ascendió en junio de 2026). Los 22 rivales de la liga ya tienen escudo en `assets/`.
- Sus noticias están en rccelta.es/fundacion/actualidad/ (no en /equipo/actualidad/) y llevan la etiqueta «Celta Fortuna»
  (rccelta.es/categorias-actualidad-fundacion/celta-fortuna/).
- Las convocatorias tienen el mismo formato que las del primer equipo, pero pueden no nombrar al rival en el título
  («para su visita al estadio El Molinón»): el lector lo saca del primer párrafo. La jornada va en letra («duodécima»).
- Las crónicas tienen título libre («Un empate con sabor a poco ... (2-2)»): el lector toma equipos y marcador de la
  FICHA TÉCNICA (el primero que sale es el local). Los goles vienen separados por «. » y no por «;»: soportados los dos.
- En la imagen sale la etiqueta CELTA FORTUNA arriba, «Hypermotion · Xornada N» y el nombre del equipo. Usa el escudo del Celta
  (si el Fortuna tiene escudo propio, basta añadir un `celta-fortuna-logo-footylogos.png` y un cambio de una línea).
- Real Sociedad B sale con el escudo de la Real Sociedad y el nombre «REAL SOCIEDAD B».
- Bajas: las de sanción ahora también salen (antes solo las de lesión). Los que siguen concentrados con su selección no se listan.
- Los vídeos «Resumen y goles» del Fortuna no son crónicas: el lector los ignora.

## Calendario semanal (2 publicaciones al día, mañana ~10:00 y tarde ~19:00)
| Día | Mañana | Tarde |
|---|---|---|
| Lunes | Noticia del día (lesión, fichaje o rueda de prensa) | Clasificación |
| Martes | Noticia del día | Celta Fortuna / cantera |
| Miércoles | Noticia del día | Efeméride |
| Jueves | Noticia del día | AS Celtas |
| Viernes | Cuenta atrás / previa | Convocatoria |
| Sábado | Cumpleaños o goleadores | Contenido de peña (viaje, merchandising, socios) |
| Domingo | Entradas / abonos o peña | Contenido de peña o adelanto de la semana |

En día de partido: cuenta atrás, alineación una hora antes y resultado al terminar. Si el Celta juega en Balaídos,
además, por la mañana, la previa en la Cafetería Kiev (dos horas antes del comienzo).
Si un día no hay noticia nueva se usa contenido de relleno. Nunca se repite una publicación.

## Cómo está hecha la web del club (lo que se ha comprobado)
- Convocatoria: título "Convocatoria del Celta para recibir al X" y un párrafo "La lista de convocados la formarán
  Nombre (dorsal), ..." más "Serán baja por lesión Nombre (dorsal), ...". Fecha, hora y jornada van en el primer párrafo.
- Crónica: título "Frase | Celta 0-0 Levante"; al final "FICHA TÉCNICA" con los dos onces y los cambios,
  una línea "Goles: 1-0, min. 11: Nombre; ..." si hay goles, y "Incidencias" con la jornada y la competición.
- La página de listado de noticias carga las noticias con JavaScript: leída como texto simple no
  muestra la lista. Hay que descubrir las noticias nuevas por otro camino (feed, sitemap o API de WordPress,
  o un navegador automático). Se prueba en la primera ejecución en GitHub.

## Pendiente
1. Noticias del día (lesiones, fichajes, ruedas de prensa): la lista de rccelta.es ya se lee (v13); falta decidir cuáles merecen historia.
2. Alineación antes del partido: no se ha visto dónde la publica el club. La ficha técnica de la crónica
   solo sale al terminar.
3. Lesiones (parte médico) y fichajes oficiales: falta ver noticias de ejemplo.
4. Diseños de peña: viajes, merchandising, hazte socio, cuenta atrás, clasificación.
5. Publicación automática en Instagram (la ejecución diaria en GitHub Actions ya está en v11, en modo revisión).
6. AS Celtas Fem (Segunda Federación Femenina, Grupo 1): lector de besoccer, partido a partido y escudos que faltan (ver v6).
   Clubes que no estén en los packs (por ejemplo Salamanca UDS, de la Copa del Rey): hoy salen con sus siglas.
7. Fotos de fondo de más resolución, si se consigue.
