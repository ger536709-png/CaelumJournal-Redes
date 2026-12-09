# Producción de contenido · CaelumJournal

Gerardo delegó las redes (@caelumjournal en Instagram y el canal Caelum en YouTube).
Ritmo: **3 días con 1 video por día → 1 día con 3 carruseles (los 3 el mismo día) → se repite.** Publicación diaria a las 18:00 America/Mazatlan.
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
Las rutas están fijas a /home/claude/work y /home/claude/fonts. Fuentes Inter Display y Anonymous Pro vienen del sistema.

## 2. Estilo (no negociable)
- Vertical 1080x1920, 30 fps, 23-27 s. Fondo claro, tarjetas blancas de cristal, blob cromado, pie con **logo oficial** (`logo_official.png`) + "CaelumJournal". Nunca recrear el logo.
- Color solo para datos: verde ganancia, rojo pérdida/alerta, azul acento, ámbar advertencia.
- Muñeco con cara (`face`), emociones (`emote`: '!', '?', 'sweat', 'steam', 'spark', 'calm'). Camina HACIA ADELANTE (usa `walker`, `runner`, `stander`, `pose` de lib4; rodillas al frente).
- Estructura: `hook2(t, 'TEMA · NN', [...])` 0-3.7 s → escena 1 (el error) → giro → escena 2 (el proceso correcto) → `closing2(..., 'LA REGLA')` con aviso "Información general, no asesoría financiera." (ya incluido).
- Siempre una tarjeta de dato en vivo arriba (`stat_card` o `stat2`) que traduzca la metáfora a trading (R, R:B, $ de riesgo, % del límite, trades).
- Textos con personalidad: la voz interna del trader entre comillas ("Esta sí es la buena").
- Sin asesoría financiera, sin señales, sin prometer resultados. No copiar LiquidJournal ni otras cuentas.

## 3. Hacer un video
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
JSON como `engine/data/posts_batch1.json` (4 slides: cover → 2 de contenido [list | formula | compare] → rule). `python3 posts.py data/posts_batchN.json` genera `posts/<id>_1..4.jpg` (1080x1350 JPEG). Revisa la hoja de contacto: que nada se salga ni se encime y que los números cuadren (haz la cuenta).
Copia los JPG a `posts/` del repo.

## 5. Textos
- Instagram (caption): gancho con palabra clave en la 1.ª línea + emoji · 3-6 líneas con el dato/lección · "Comenta "PALABRA"…" · 📌 guardar / 📤 compartir · "@caelumjournal · Información general, no asesoría financiera." · 5 hashtags de nicho. Más `first_comment` con otra pregunta.
- YouTube: título de curiosidad ≤ 60 caracteres + " #Shorts".

## 6. Calendario
Agrega entradas a `calendario.json → entries` siguiendo el patrón (3 video + 1 posts). Formato:
- video: `{"date","type":"video","id","file":"videos/CaelumJournal_<id>.mp4","yt_title","caption","first_comment"}`
- posts: `{"date","type":"posts","items":[{"id","images":["posts/<id>_1.jpg",…],"caption","first_comment"} ×3]}`
Commit y push a `main`. Verifica con curl que los raw URLs respondan 200.

## 7. Temas ya usados (no repetir)
Videos: peso (operar para recuperar), riesgo por operación, piensa en R, pérdida diaria, checklist, mismo riesgo, disciplina (pesa/correr/stop), escalera (proceso), boxeo (guardia tras pérdida), básquet (proceso vs resultado), planta (paciencia), cuerda floja (noticias/tamaño), FOMO (tren), tamaño (globo), racha (malabares), sobreoperar (pesca), journal (hoyo), venganza (dominó), cortar ganancias (cosecha), comparar con otros (carril/vallas), fuera de horario (surf sin olas), consistencia (vaso a gotas vs. cubetazo), operar cansado (manejar dormido), saber parar con objetivo diario (tragamonedas).
Carruseles: tilt, fórmula de tamaño, win rate/expectativa, trailing drawdown, 5 campos del journal, regla de 2 pérdidas, cuándo NO operar, cómo leer un R:B, errores al pasar a fondeada, plan de trading en 1 página, checklist pre-mercado, revisar tu semana en 10 min.
Instagram previos de Gerardo: riesgo por operación, piensa en R, $250 por trade/$1,000 límite, mismo riesgo, operar para recuperar, checklist, reglas de fondeo.

## 8. Banco de ideas
Videos: mover a breakeven demasiado pronto (paracaídas que abres antes de saltar) · plan de trading (GPS vs. manejar sin mapa) · overconfidence tras pasar la fase (portero que celebra antes) · respetar tu stop (cinturón de seguridad) · promediar pérdidas (bote que hace agua y le subes más carga) · operar con noticias sin plan (paraguas en tormenta).
Carruseles: regla de consistencia explicada · cómo calcular tu colchón real · 5 señales de tilt · cómo elegir tu horario de operación · qué anotar después de una pérdida.
