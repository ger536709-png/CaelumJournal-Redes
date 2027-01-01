# Producción de contenido · CaelumJournal

Gerardo delegó las redes (@caelumjournal en Instagram y el canal Caelum en YouTube).
Ritmo (pedido por Gerardo el 2026-12-17): **1 día con 3 videos → al día siguiente 3 carruseles → se repite.** Publicación a las 18:00 America/Mazatlan (los 3 del día, con ~2 min entre cada uno).
Todo lo programado vive en `calendario.json` (raíz del repo). Las imágenes y videos se sirven desde
`https://raw.githubusercontent.com/ger536709-png/caelumjournal-redes/main/<ruta>`.

## 1. Preparar el motor (sesión nueva)
```
mkdir -p /home/claude/work /home/claude/fonts
cp -r <repo>/engine/* /home/claude/work/
cp /home/claude/work/fonts/*.ttf /home/claude/fonts/
pip install --break-system-packages opencv-python-headless pillow numpy scipy   # si faltan
which ffmpeg
cd /home/claude/work && python3 -c "import lib4"   # debe imprimir nada y no fallar
```
Motor v5 además: `pip install --break-system-packages kokoro-onnx soundfile`; modelo Kokoro (kokoro-v1.0.int8.onnx y voices-v1.0.bin de github.com/thewh1teagle/kokoro-onnx/releases/model-files-v1.0) en /home/claude/tts; `cp engine/fonts/InstrumentSerif-Italic.ttf /home/claude/fonts5/`; fuentes AnonymousPro-Bold, DMSans y CrimsonText de raw.githubusercontent.com/google/fonts a /usr/share/fonts/truetype/google-fonts/ofl/<familia>/; copia engine/v5/* a /home/claude/v5 y trabaja desde ahí.
Motor v6 (lecciones): todo lo del v5 y además `cp engine/v6/* /home/claude/v5/`; trabaja en /home/claude/v5. El logo se lee de `/home/claude/repo/engine/logo_official.png` (clona el repo ahí o crea un enlace).
Las rutas están fijas a /home/claude/work y /home/claude/fonts. Fuentes Inter Display y Anonymous Pro vienen del sistema.

## 2. Formato v6 · LECCIONES DE TRADING (pedido por Gerardo el 2026-12-17, es el formato actual)
Gerardo dijo que el contenido anterior "no estaba funcionando". Ahora **todo** video es una lección explicativa de trading de 60-100 s, sin muñeco:
- Motor `engine/v6/` (ver su README). Tema oscuro Caelum, **gráfico realista tipo plataforma** (velas 5m, volumen, eje de precios, etiqueta de precio actual, herramientas: línea, zona, posición larga/corta con objetivo y stop, medición, marcador COMPRA/VENTA) con la leyenda "EJEMPLO ILUSTRATIVO". Tarjetas de cristal oscuras para fórmulas, tablas y comparaciones.
- Voz en off Kokoro em_alex (SPD=1.08), subtítulos palabra por palabra, música chill-hop suave (`audio5.mix2`), -14 LUFS. Serie "LECCIÓN NN · TRADING DESDE CERO" con título arriba.
- **Investigación de verdad**: cada dato con fuente fiable (CME, ESMA, BIS, bróker) y números que cuadren (haz la cuenta). Nada de señales ni asesoría.
- Estructura: gancho fuerte (dato o pregunta) → explicación paso a paso con el gráfico haciendo los movimientos → ejemplo con números → error típico / ojo → **promo ligera de CaelumJournal** (`app_card`, "link en el perfil") → "Siguiente lección: …" + "Información general, no asesoría financiera.".
- Guiones en `engine/v6/scripts6.py` (texto hablado con números en letra y anglicismos escritos como suenan: tréiding, márgin col, suap; marca hablada "Célum Yórnal"). Escena por lección `engine/v6/v6_<tema>.py` (plantillas: v6_trading, v6_apalanca, v6_futcfd, v6_divisas, v6_instrum, v6_vela, v6_costos, v6_ordenes, v6_stop, v6_sopres, v6_tendencia, v6_liquidez, v6_sesiones, v6_noticias, v6_rrb, v6_winrate, v6_drawdown, v6_fondeo, v6_ob, v6_fvg6, v6_gestion, v6_correl (2 gráficos apilados compact), v6_temporal (3 series 4H/1H/15m), v6_sesgos; curva en R con eqlib.equity).
- Pasos: `SPD=1.08 python3 tts6.py NOMBRE` → `python3 v6_x.py frames 3 10 20 …` (hoja de contacto, corrige solapes) → `python3 v6_x.py audio` → `python3 v6_x.py render` (sale `CaelumJournal_LNN_<tema>.mp4`) → copia a `videos/lecciones/`.

## 2a. Estilo v5 (2026-12-12, reemplazado por §2 para contenido nuevo)
- **Todo video nuevo se hace con el motor v5** (`engine/v5/`, ver su README): voz en off (Kokoro, voz em_alex), subtítulos palabra por palabra (palabra activa en píldora negra, palabras clave en verde/rojo/azul), golpes de cámara y temblor en los momentos fuertes, música **chill-hop suave** (`audio5.mix2`, nada de trap saturado) y mezcla a -14 LUFS.
- **Sin el logo cromado de fondo** (blobs). Solo la marca de agua de abajo: logo oficial pequeño + "CaelumJournal".
- Duración 30 s a 2 min. Gancho hablado en el segundo 0 (el dolor o el resultado primero), cierre con tarjeta "LA REGLA" + "Comenta PALABRA" + "Síguenos @caelumjournal" + aviso "Información general, no asesoría financiera.".
- Dos formatos que se alternan:
  1. **Psicotrading con metáfora** (muñeco): escena nueva `pN.py` con el motor viejo (sin hook2/pill/closing2) + guion en `engine/v5/scripts.py` con tramo de la animación por frase + config en `engine/v5/r_gen.py` (`python3 r_gen.py NOMBRE audio|render`).
  2. **Conceptos en gráfico** (FVG, Order Block, liquidez…): plantilla `engine/v5/v_fvg.py`; guiones listos en `engine/v5/PLAN_Y_GUIONES_V5.md`. Siguiente: Order Block. Siempre dice "EJEMPLO" en el gráfico, nada de señales.
- Color solo para datos: verde ganancia, rojo pérdida/alerta, azul acento, ámbar advertencia. Sin asesoría financiera, sin señales, sin prometer resultados. No copiar LiquidJournal ni otras cuentas.

## 2b. Estilo anterior (v4, solo referencia)
- Vertical 1080x1920, 30 fps, 23-27 s. Fondo claro, tarjetas blancas de cristal, blob cromado, pie con **logo oficial** (`logo_official.png`) + "CaelumJournal". Nunca recrear el logo.
- Color solo para datos: verde ganancia, rojo pérdida/alerta, azul acento, ámbar advertencia.
- Muñeco con cara (`face`), emociones (`emote`: '!', '?', 'sweat', 'steam', 'spark', 'calm'). Camina HACIA ADELANTE (usa `walker`, `runner`, `stander`, `pose` de lib4; rodillas al frente).
- Estructura: `hook2(t, 'TEMA · NN', [...])` 0-3.7 s → escena 1 (el error) → giro → escena 2 (el proceso correcto) → `closing2(..., 'LA REGLA')` con aviso "Información general, no asesoría financiera." (ya incluido).
- Siempre una tarjeta de dato en vivo arriba (`stat_card` o `stat2`) que traduzca la metáfora a trading (R, R:B, $ de riesgo, % del límite, trades).
- Textos con personalidad: la voz interna del trader entre comillas ("Esta sí es la buena").
- Sin asesoría financiera, sin señales, sin prometer resultados. No copiar LiquidJournal ni otras cuentas.

## 3. Hacer un video (pasos del motor viejo; para v5 ver §2 y engine/v5/README.md)
1. Copia `p1.py` … `p6.py` como plantilla (`pN.py`, key `pN`). Una metáfora física nueva por video (deporte, oficio, objeto) que no se haya usado.
2. Revisa fotogramas antes de renderizar: `python3 pN.py frames 2 6 10 14 18 22` y haz hoja de contacto; corrige solapes (tarjetas vs. figura, texto vs. pie).
3. Audio: agrega un bloque en un script como `aud_p.py` con `make_audio2(T, eventos, tension, warm_t, 'a_pN.wav')`.
4. Render y mezcla:
```
python3 pN.py pN 0 2 & python3 pN.py pN 1 2 & wait
printf "file 'pN_0.mp4'\nfile 'pN_1.mp4'\n" > list_pN.txt
ffmpeg -y -v error -f concat -safe 0 -i list_pN.txt -c copy join_pN.mp4
ffmpeg -y -v error -i join_pN.mp4 -i a_pN.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart CaelumJournal_<id>.mp4
```
5. Copia el mp4 a `videos/` del repo.

## 4. Hacer carruseles
**v6 (actual):** carruseles oscuros de 7 diapositivas con `engine/v6/posts6.py` (portada con gancho grande y gráfico, 5 de contenido con número, tabla/fórmula/comparación, cierre "Guárdalo" + promo de la app + aviso). Funciones `car_*` en posts6.py como plantilla; el formato que más se guarda es la "guía rápida / tabla para guardar". `python3 posts6.py <carpeta>` → `<id>_1..7.jpg`. Copia a `posts/`.
Formato anterior (v4):
JSON como `engine/data/posts_batch1.json` (4 slides: cover → 2 de contenido [list | formula | compare] → rule). `python3 posts.py data/posts_batchN.json` genera `posts/<id>_1..4.jpg` (1080x1350 JPEG). Revisa la hoja de contacto: que nada se salga ni se encime y que los números cuadren (haz la cuenta).
Copia los JPG a `posts/` del repo.

## 5. Textos
- Instagram (caption): gancho con palabra clave en la 1.ª línea + emoji · 3-6 líneas con el dato/lección · "Comenta "PALABRA"…" · 📌 guardar / 📤 compartir · "@caelumjournal · Información general, no asesoría financiera." · 5 hashtags de nicho. Más `first_comment` con otra pregunta.
- YouTube: título de curiosidad ≤ 60 caracteres + " #Shorts".

## 6. Calendario
Agrega entradas a `calendario.json → entries` siguiendo el patrón: un día con 3 entradas `video` (misma fecha, en orden de lección) y al día siguiente 1 entrada `posts` con 3 carruseles. Formato:
- video: `{"date","type":"video","id","file":"videos/CaelumJournal_<id>.mp4","yt_title","caption","first_comment"}`
- posts: `{"date","type":"posts","items":[{"id","images":["posts/<id>_1.jpg",…],"caption","first_comment"} ×3]}`
Commit y push a `main`. Verifica con curl que los raw URLs respondan 200.

## 7. Temas ya usados (no repetir)
Videos: peso (operar para recuperar), riesgo por operación, piensa en R, pérdida diaria, checklist, mismo riesgo, disciplina (pesa/correr/stop), escalera (proceso), boxeo (guardia tras pérdida), básquet (proceso vs resultado), planta (paciencia), cuerda floja (noticias/tamaño), FOMO (tren), tamaño (globo), racha (malabares), sobreoperar (pesca), journal (hoyo), venganza (dominó), cortar ganancias (cosecha), comparar con otros (carril/vallas), fuera de horario (surf sin olas), consistencia (vaso a gotas vs. cubetazo), operar cansado (manejar dormido), saber parar con objetivo diario (tragamonedas).
Remasters v5 (2026-12-12): los 12 videos v4 rehechos con voz; los ya publicados se republicaron como versión v5 entre el 16 y el 25 de dic.
Conceptos v5: FVG.
Lecciones v6 (2026-12-17): 01 qué es el trading · 02 apalancamiento y cómo se controla · 03 futuros vs CFDs · 04 cómo funcionan las divisas · 05 mismo riesgo, distinto instrumento · 06 cómo leer una vela · 07 spread, comisión y swap · 08 tipos de órdenes · 09 dónde poner stop loss y take profit (2026-12-22) · 10 soporte y resistencia · 11 tendencia y estructura (BOS/CHoCH) · 12 liquidez y barridos (2026-12-27) · 13 sesiones del mercado · 14 noticias y volatilidad · 15 qué es R y el R:B (2026-12-29) · 16 win rate vs R:B · 17 drawdown · 18 cuentas fondeadas (2026-12-31) · 19 Order Block · 20 Fair Value Gap · 21 gestión de la posición (2027-01-02) · 22 correlación entre instrumentos · 23 temporalidades (de arriba hacia abajo) · 24 sesgos que te hacen perder (2027-01-04).
Carruseles v6: cuánto vale 1 punto (oro, índices, divisas) · apalancamiento sin humo · futuros vs CFDs · tabla de recuperación de drawdown · win rate mínimo según R:B · sesiones en hora de México · spread/comisión/swap · tipos de órdenes en 1 imagen · glosario de 12 términos (2026-12-23) · checklist antes de entrar (12 preguntas) · micro vs mini (especificaciones CME) · soporte y resistencia (2026-12-28) · noticias de alto impacto · mover a breakeven · rutina post-mercado (2026-12-30) · tu R:B real · parciales · errores al pasar a fondeada (2027-01-01) · tamaño de posición · plan de trading en 1 página · liquidez en 4 slides (2027-01-03) · rutina pre-mercado · cuándo NO operar (12 momentos) · temporalidades de arriba hacia abajo (2027-01-05).
Carruseles: consistencia, colchón real, 5 señales de tilt, elegir horario, qué anotar tras una pérdida, FVG básico, tilt, fórmula de tamaño, win rate/expectativa, trailing drawdown, 5 campos del journal, regla de 2 pérdidas, cuándo NO operar, cómo leer un R:B, errores al pasar a fondeada, plan de trading en 1 página, checklist pre-mercado, revisar tu semana en 10 min.
Instagram previos de Gerardo: riesgo por operación, piensa en R, $250 por trade/$1,000 límite, mismo riesgo, operar para recuperar, checklist, reglas de fondeo.

## 8. Banco de ideas
**Lecciones v6 en orden (siguiente = la primera que no esté en §7):** 07 spread, comisión y swap · 08 tipos de órdenes (mercado, límite, stop) · 09 dónde poner stop loss y take profit · 10 soporte y resistencia · 11 tendencia y estructura (máximos/mínimos, BOS) · 12 liquidez y barridos · 13 sesiones del mercado (Asia, Londres, Nueva York) · 14 noticias y volatilidad (NFP, CPI, tasas) · 15 qué es R y el R:B · 16 win rate vs R:B (esperanza matemática) · 17 drawdown y por qué cuesta recuperarlo (-50% pide +100%) · 18 cómo funcionan las cuentas fondeadas · 19 Order Block · 20 Fair Value Gap · 21 gestión de la posición (breakeven, parciales) · 22 correlación entre instrumentos · 23 temporalidades (de arriba hacia abajo) · 24 sesgos que te hacen perder · 25 qué anotar en tu diario · 26 expectativa y profit factor · 27 rachas y varianza (por qué 5 pérdidas seguidas son normales) · 28 cómo hacer backtest.
**Carruseles v6:** horarios de sesiones en hora de México · spread vs comisión vs swap · tipos de órdenes en 1 imagen · tabla de recuperación de drawdown · win rate mínimo según tu R:B · glosario de 12 términos · checklist antes de entrar · especificaciones de contratos (micro vs mini) · order block básico · correlación oro/dólar · sesgos que te hacen perder · qué anotar en tu diario · cómo leer un calendario económico · expectativa en 1 imagen · rachas normales según tu win rate · backtest en 5 pasos.
Ideas anteriores (formato viejo, solo referencia):
Videos: mover a breakeven demasiado pronto (paracaídas que abres antes de saltar) · plan de trading (GPS vs. manejar sin mapa) · overconfidence tras pasar la fase (portero que celebra antes) · respetar tu stop (cinturón de seguridad) · promediar pérdidas (bote que hace agua y le subes más carga) · operar con noticias sin plan (paraguas en tormenta).
Conceptos (en orden): Order Block · liquidez y barrido · BOS vs CHoCH · premium/discount · killzones · stop hunt · breaker · R:B con números · mitigación. Psicotrading: breakeven demasiado pronto (ya hecho: videos/v5_ejemplos) · promediar pérdidas · sobreconfianza tras pasar la fase.
Carruseles: mover a breakeven · order block básico · liquidez en 4 slides · tu R:B real · rutina post-mercado.
