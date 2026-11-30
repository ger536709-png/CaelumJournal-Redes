import json, re
txt = open('/home/claude/caelumjournal-redes/publicaciones.md').read()
caps = {m.group(1): (m.group(2).strip(), m.group(3).strip()) for m in re.finditer(r'### \d+ (\w+)\n(?:IG:\n)?(.*?)\nPrimer comentario: (.*?)\n', txt, re.S)}
titles = {'fomo': 'Por esto pierdes cuando entras tarde (FOMO) #Shorts', 'tamano': 'El error de tamaño que quema cuentas fondeadas #Shorts',
          'racha': 'Ganó 5 seguidas… y perdió la semana #Shorts', 'sobreoperar': '8 trades, -2.6R. 1 trade, +3R #Shorts',
          'journal': 'Cayó en el mismo error 3 veces (¿tú también?) #Shorts', 'venganza': 'El -1R no te quemó la cuenta. Esto sí. #Shorts'}
def vid(date, k):
    return {"date": date, "type": "video", "id": k, "file": f"videos/CaelumJournal_{k}.mp4", "yt_title": titles[k], "caption": caps[k][0], "first_comment": caps[k][1]}
D = 'Información general, no asesoría financiera.'
P = {
 'tilt': ("¿Estás en tilt? 3 señales para cerrar la plataforma 🧠\n\n1️⃣ Subes el tamaño después de perder\n2️⃣ Entras sin tu checklist\n3️⃣ Mueves o quitas el stop\n\nSi detectas 2 de las 3, el día ya terminó. Mañana el mercado sigue ahí.\n\nComenta \"TILT\" si te ha pasado 👇\n📌 Guárdalo para tu peor día.\n\n@caelumjournal · " + D + "\n\n#trading #psicotrading #tilt #cuentafondeada #daytrading", "¿Cuál de las 3 señales te pasa más? 👇"),
 'tamano_formula': ("El stop decide tu tamaño. No al revés 📐\n\nContratos = Riesgo $ ÷ (Stop en puntos × $ por punto)\n\nEjemplo MNQ: riesgo $200, stop 20 pts → 5 micros.\nStop de 40 pts → 2 micros. El riesgo se queda fijo.\n\nComenta \"FÓRMULA\" y dime qué instrumento operas 👇\n📌 Guárdalo y úsalo en tu próximo trade.\n\n@caelumjournal · " + D + "\n\n#trading #gestionderiesgo #futuros #cuentafondeada #propfirm", "¿Calculas tus contratos antes de entrar o a ojo? 👇"),
 'winrate': ("70% de aciertos… y casi no gana 📊\n\nTrader A: 70% win, gana 0.5R → +0.05R por trade\nTrader B: 40% win, gana 2.5R → +0.40R por trade\n\nNo midas cuánto aciertas. Mide cuánto ganas por trade.\n\nComenta \"R\" si quieres más sobre expectativa 👇\n📌 Guárdalo para revisar tus números.\n\n@caelumjournal · " + D + "\n\n#trading #estadistica #psicotrading #cuentafondeada #daytrading", "¿Cuál es tu win rate y tu R promedio? 👇"),
 'drawdown': ("El drawdown que sube contigo 📈\n\nEn un trailing drawdown, tu piso sigue a tu máximo de cierre.\nGanaste $600 → tu piso también subió $600.\n\nTu colchón real no es el drawdown completo: es tu balance menos el piso de hoy.\nCada firma lo calcula distinto (intradía o EOD): revisa tus reglas.\n\nComenta \"PISO\" si te ha sorprendido 👇\n📌 Guárdalo si operas fondeado.\n\n@caelumjournal · " + D + "\n\n#cuentafondeada #propfirm #trading #futuros #gestionderiesgo", "¿Tu firma usa drawdown intradía o al cierre? 👇"),
 'journal5': ("5 cosas que anotar en cada trade (menos de 1 minuto) 📓\n\n1. Setup\n2. Riesgo en R\n3. Resultado en R\n4. Emoción antes de entrar\n5. ¿Seguiste tu plan? Sí / No\n\nLas últimas dos son las que más te enseñan.\nLo que no anotas, lo vuelves a repetir.\n\nComenta \"JOURNAL\" y dime qué anotas tú 👇\n📌 Guárdalo y empieza hoy.\n\n📓 CaelumJournal · " + D + "\n\n#diariodetrading #tradingjournal #trading #psicotrading #cuentafondeada", "¿Qué campo agregarías a la lista? 👇"),
 'dos_perdidas': ("2 pérdidas y cierras. La regla más simple que protege tu cuenta ✋\n\nLímite $1,000, riesgo $250:\nSin regla → 4 pérdidas, -$1,000, sin colchón mañana\nCon regla → 2 pérdidas, -$500, mañana operas\n\nLa tercera pérdida casi nunca es la última.\n\nComenta \"DOS\" si vas a aplicarla 👇\n📌 Guárdalo y úsalo mañana.\n\n@caelumjournal · " + D + "\n\n#trading #disciplina #gestionderiesgo #cuentafondeada #daytrading", "¿Cuál es tu regla para dejar de operar en el día? 👇"),
}
def posts(date, ids):
    return {"date": date, "type": "posts", "items": [{"id": i, "images": [f"posts/{i}_{s}.jpg" for s in range(1, 5)], "caption": P[i][0], "first_comment": P[i][1]} for i in ids]}
cal = {"start": "2026-11-30", "time": "18:00 America/Mazatlan", "pattern": "3 días de video (1 por día) y luego 1 día con 3 carruseles; se repite",
 "entries": [vid('2026-11-30', 'fomo'), vid('2026-12-01', 'tamano'), vid('2026-12-02', 'racha'), posts('2026-12-03', ['tilt', 'tamano_formula', 'winrate']),
             vid('2026-12-04', 'sobreoperar'), vid('2026-12-05', 'journal'), vid('2026-12-06', 'venganza'), posts('2026-12-07', ['drawdown', 'journal5', 'dos_perdidas'])]}
json.dump(cal, open('/home/claude/caelumjournal-redes/calendario.json', 'w'), ensure_ascii=False, indent=1)
print(len(cal['entries']), [e.get('id') for e in cal['entries']])
