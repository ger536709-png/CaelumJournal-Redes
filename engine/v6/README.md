# Motor v6 · Lecciones de trading (CaelumJournal)

Videos explicativos 1080x1920 con gráfico realista tipo plataforma, tema oscuro, voz en off y subtítulos. Depende del motor v5 (`lib5.py`, `audio5.py`), así que trabaja en la misma carpeta (`/home/claude/v5`).

- `lib6.py`: `Series` (precio a 1 minuto con volatilidad agrupada que pasa por puntos clave → velas), `Platform` (panel con cabecera OHLC, retícula, eje, volumen, autoescala; herramientas `hline`, `zone`, `position`, `marker`, `measure`, `cursor`; `compact=True` para paneles chicos), tarjetas (`glass`, `pill`, `eq_card`, `stat_card`, `rows_card`, `two_col`, `app_card` = promo de la app), subtítulos oscuros, `render`, `mux` (-14 LUFS), `TL` (tiempos por frase).
- `scripts6.py`: guiones (id, hablado, en pantalla, {palabra: color}).
- `tts6.py NOMBRE`: voz Kokoro em_alex → `voice_NOMBRE.wav` + `tl_NOMBRE.json` (usa `SPD=1.08`).
- `v6_<tema>.py frames|audio|render`: una escena por lección. Las velas de cada tramo se definen con `K = [(etiqueta, n_velas, precio_objetivo, vol)]` y `P.tau_k` liga cuántas velas se ven con cada frase.
- `posts6.py <carpeta>`: carruseles oscuros de 7 diapositivas (funciones `car_*`).

Reglas: leyenda "EJEMPLO ILUSTRATIVO" en el gráfico, datos con fuente, números que cuadren, promo ligera al final, "Información general, no asesoría financiera.".
