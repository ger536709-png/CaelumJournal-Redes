# Guiones: (id_escena, texto hablado, texto en pantalla, {palabra: color})
G, R, B, A = 'green', 'red', 'blue', 'amber'
BE = [
 ('hook',   "Mueves tu stop a breikíven... y el precio se va sin ti.", "Mueves tu stop a breakeven… y el precio se va sin ti.", {'breakeven…': B, 'sin': R, 'ti.': R}),
 ('pasa',   "Te ha pasado, ¿verdad?", "¿Te ha pasado, verdad?", {}),
 ('entra',  "Entras. El precio avanza un poquito... y por miedo, subes el stop a la entrada.", "Entras. El precio avanza un poquito… y por miedo, subes el stop a la entrada.", {'miedo,': A, 'entrada.': B}),
 ('saca',   "El precio regresa, toca tu stop... cero. Y luego sí se va directo a tu objetivo.", "El precio regresa, toca tu stop… 0R. Y luego sí se va directo a tu objetivo.", {'0R.': R, 'objetivo.': G}),
 ('suerte', "No fue mala suerte. Le diste al mercado una salida gratis.", "No fue mala suerte. Le diste al mercado una salida gratis.", {'gratis.': R}),
 ('cuenta', "Haz la cuenta. Diez tréids, con riesgo uno a tres.", "Haz la cuenta. 10 trades con R:B 1 a 3.", {'10': B, '1': B, 'a': B, '3.': B}),
 ('cuatro', "Por mover el stop antes de tiempo, cuatro terminan en cero... y después llegan a su objetivo.", "Por mover el stop antes de tiempo, 4 terminan en 0R… y después llegan a su objetivo.", {'4': R, '0R…': R}),
 ('mesa',   "Son doce erres que dejaste en la mesa.", "Son 12R que dejaste en la mesa.", {'12R': R}),
 ('regla',  "La solución: define en tu plan cuándo se mueve el stop. Por ejemplo, hasta que el precio llegue a uno erre a tu favor.", "La solución: define en tu plan cuándo se mueve el stop. Por ejemplo, hasta que el precio llegue a +1R a tu favor.", {'plan': B, '+1R': G}),
 ('journal',"Y anota en tu journal cada vez que el breikíven te sacó. Esa lista no miente.", "Y anota en tu journal cada vez que el breakeven te sacó. Esa lista no miente.", {'journal': B}),
 ('cta',    "Comenta stop si te ha pasado. Y síguenos para más.", "Comenta \"STOP\" si te ha pasado. Y síguenos para más.", {'"STOP"': B}),
]
FVG = [
 ('hook',   "Este hueco en el gráfico... es una de las zonas que más miran los tréiders.", "Este hueco en el gráfico… es una de las zonas que más miran los traders.", {'hueco': B}),
 ('nombre', "Se llama, fer váliu gap. Efe, ve, ge.", "Se llama Fair Value Gap. FVG.", {'Fair': B, 'Value': B, 'Gap.': B, 'FVG.': B}),
 ('sesenta',"Y en un minuto vas a saber encontrarlo.", "Y en 1 minuto vas a saber encontrarlo.", {'1': B, 'minuto': B}),
 ('tres',   "Se forma con tres velas.", "Se forma con 3 velas.", {'3': B}),
 ('velas',  "Vela uno. Vela dos: un impulso fuerte. Vela tres.", "Vela 1. Vela 2: un impulso fuerte. Vela 3.", {'impulso': G, 'fuerte.': G}),
 ('mechas', "Ahora mira la mecha de arriba de la vela uno... y la mecha de abajo de la vela tres.", "Ahora mira la mecha de arriba de la vela 1… y la mecha de abajo de la vela 3.", {'arriba': B, 'abajo': B}),
 ('espacio',"Si no se tocan, ese espacio entre las dos es el efe ve ge.", "Si no se tocan, ese espacio entre las dos es el FVG.", {'FVG.': B}),
 ('porque', "¿Por qué pasa? El precio se movió tan rápido, que casi no hubo operaciones en esa zona. Quedó un desequilibrio.", "¿Por qué pasa? El precio se movió tan rápido que casi no hubo operaciones en esa zona. Quedó un desequilibrio.", {'rápido': A, 'desequilibrio.': A}),
 ('regresa',"Por eso, muchas veces el precio regresa a esa zona antes de seguir su camino.", "Por eso, muchas veces el precio regresa a esa zona antes de seguir su camino.", {'regresa': B}),
 ('tipos',  "Si el hueco queda debajo del precio, es alcista. Si queda arriba, es bajista.", "Si el hueco queda debajo del precio, es alcista. Si queda arriba, es bajista.", {'alcista.': G, 'bajista.': R}),
 ('ojo',    "Pero ojo: no es una señal para entrar. Es una zona. Hay efe ve gés que el precio atraviesa como si nada.", "Pero ojo: no es una señal para entrar. Es una zona. Hay FVG que el precio atraviesa como si nada.", {'señal': R, 'zona.': B}),
 ('filtro', "Los que más sentido tienen van a favor de la tendencia, y aparecen después de un barrido de liquidez.", "Los que más sentido tienen van a favor de la tendencia y aparecen después de un barrido de liquidez.", {'tendencia': G, 'barrido': B, 'liquidez.': B}),
 ('journal',"Márcalos. Anota en tu journal cuáles se respetaron... y en dos semanas vas a saber si te funcionan.", "Márcalos. Anota en tu journal cuáles se respetaron… y en 2 semanas vas a saber si te funcionan.", {'journal': B, '2': B, 'semanas': B}),
 ('cta',    "Mañana: el órder blok. Síguenos para no perdértelo.", "Mañana: el Order Block. Síguenos para no perdértelo.", {'Order': B, 'Block.': B}),
]
# Remaster FOMO (p1): (id, hablado, pantalla, colores, tramo original a-b en s)
FOMO = [
 ('hook',   "Ese tren era tuyo... y lo dejaste ir.", "Ese tren era tuyo… y lo dejaste ir.", {'tuyo…': G, 'ir.': R}, (0.0, 3.0)),
 ('llega',  "Tu setup llega a tiempo. Stop de diez puntos, objetivo de treinta. Erre be, tres. Pero estás en el celular.", "Tu setup llega a tiempo. Stop 10 pts, objetivo 30. R:B 3. Pero estás en el celular.", {'R:B': G, '3.': G, 'celular.': A}, (3.0, 6.2)),
 ('corre',  "Se va... y corres detrás de él.", "Se va… y corres detrás de él.", {'corres': R}, (6.2, 8.6)),
 ('tarde',  "Entras tarde: el stop queda a cuarenta puntos, y el objetivo a cuatro. Erre be: cero punto uno.", "Entras tarde: stop a 40 pts y objetivo a 4. R:B 0.1", {'tarde:': R, '40': R, 'R:B': R, '0.1': R}, (8.6, 11.6)),
 ('caro',   "No ganas el movimiento. Pagas el final.", "No ganas el movimiento. Pagas el final.", {'Pagas': R, 'final.': R}, (11.6, 12.3)),
 ('respira',"La otra opción: respira. En el mercado, siempre llega otro tren.", "La otra opción: respira. En el mercado siempre llega otro tren.", {'respira.': B, 'otro': G, 'tren.': G}, (12.3, 16.2)),
 ('sube',   "Esperas tu precio, subes a tiempo... y vuelves a erre be tres.", "Esperas tu precio, subes a tiempo… y vuelves a R:B 3.", {'tiempo…': G, 'R:B': G, '3.': G}, (16.2, 19.4)),
 ('regla',  "Si el precio ya se fue, no lo persigas.", "Si el precio ya se fue, no lo persigas.", {'persigas.': R}, (19.4, 20.4)),
 ('cta',    "Comenta tren si te ha pasado. Y síguenos para más.", "Comenta \"TREN\" si te ha pasado. Y síguenos para más.", {'"TREN"': B}, (20.4, 21.2)),
]
GOTAS = [
 ('hook', "Ganó tres mil dólares... y aun así, no cobró.", "Ganó $3,000… y aun así no cobró.", {'$3,000…': G, 'cobró.': R}, (0.0, 3.0)),
 ('s1', "Hoy me la juego toda.", "\"Hoy me la juego toda.\"", {'toda."': R}, (3.0, 5.8)),
 ('s2', "Un día de más dos mil cuatrocientos.", "Un día de +$2,400.", {'+$2,400.': G}, (5.8, 7.0)),
 ('s3', "Luego, cuatro días de ciento cincuenta.", "Luego 4 días de +$150.", {'+$150.': G}, (7.0, 9.6)),
 ('s4', "Pero la regla de consistencia es de cuarenta por ciento.", "Pero la regla de consistencia es de 40%.", {'consistencia': B, '40%.': R}, (9.6, 10.95)),
 ('s5', "Y su mejor día es el ochenta por ciento del total. No cobra.", "Y su mejor día es el 80% del total. No cobra.", {'80%': R, 'cobra.': R}, (10.95, 12.3)),
 ('s6', "Otra vez. Los mismos tres mil.", "Otra vez. Los mismos $3,000.", {'$3,000.': B}, (12.3, 14.5)),
 ('s7', "Pero ahora: un vaso a la vez.", "Pero ahora: \"un vaso a la vez\".", {'vaso': G}, (14.5, 16.7)),
 ('s8', "Seis días de quinientos. Cumple la regla.", "6 días de $500. Cumple la regla.", {'Cumple': G}, (16.7, 18.3)),
 ('regla', "La cuenta no premia un gran día. Premia muchos días normales.", "La cuenta no premia un gran día. Premia muchos días normales.", {'normales.': G}, (18.3, 18.9)),
 ('cta', "Comenta gota si te ha pasado. Y síguenos para más.", "Comenta \"GOTA\" si te ha pasado. Y síguenos para más.", {'"GOTA"': B}, (18.9, 19.6)),
]
SUENO = [
 ('hook', "Operar cansado... es como manejar dormido. Y casi nadie lo toma en serio.", "Operar cansado… es como manejar dormido. Y casi nadie lo toma en serio.", {'cansado…': A, 'dormido.': R}, (0.0, 3.0)),
 ('s1', "Dormí cuatro horas... pero hoy sí.", "\"Dormí 4 horas… pero hoy sí.\"", {'4': R}, (3.0, 6.0)),
 ('s2', "Entra tarde, sin revisar su checklist.", "Entra tarde, sin revisar su checklist.", {'checklist.': R}, (6.0, 8.0)),
 ('s3', "Mueve el stop. Y otra más.", "Mueve el stop. Y otra más.", {'stop.': R}, (8.0, 9.8)),
 ('s4', "Tres trades fuera del plan.", "3 trades fuera del plan.", {'3': R, 'plan.': R}, (9.8, 10.95)),
 ('s5', "Cierra el día en menos tres erre. Y todo por no descansar.", "Cierra el día en -3R. Y todo por no descansar.", {'-3R.': R}, (10.95, 12.3)),
 ('s6', "Otro día: durmió ocho horas y revisó su plan.", "Otro día: durmió 8 horas y revisó su plan.", {'8': B}, (12.3, 14.5)),
 ('s7', "Solo mi setup.", "\"Solo mi setup.\"", {'setup."': G}, (14.5, 16.7)),
 ('s8', "Un solo trade. Más dos erre... y a descansar.", "1 solo trade. +2R… y a descansar.", {'+2R…': G}, (16.7, 18.3)),
 ('regla', "Si no manejarías así... no operes así.", "Si no manejarías así… no operes así.", {'operes': R}, (18.3, 18.9)),
 ('cta', "Comenta dormir si te ha pasado. Y síguenos para más.", "Comenta \"DORMIR\" si te ha pasado. Y síguenos para más.", {'"DORMIR"': B}, (18.9, 19.6)),
]
TRAGA = [
 ('hook', "Iba más dos erre... y terminó en menos uno. Así funciona la trampa.", "Iba +2R… y terminó en -1R. Así funciona la trampa.", {'+2R…': G, '-1R.': R}, (0.0, 3.0)),
 ('s1', "Hoy saco dos erre y me voy.", "\"Hoy saco +2R y me voy.\"", {'+2R': G}, (3.0, 5.85)),
 ('s2', "Más dos erre. Objetivo cumplido.", "+2R. Objetivo cumplido.", {'+2R.': G, 'cumplido.': G}, (5.85, 7.1)),
 ('s3', "Pero... una más. Voy en racha.", "Pero… \"una más, voy en racha\".", {'racha".': R}, (7.1, 8.7)),
 ('s4', "Una más... y otra... y otra.", "Una más… y otra… y otra.", {'otra.': R}, (8.7, 10.2)),
 ('s5', "De más dos erre, a menos uno en el día. Le regresó todo al mercado.", "De +2R a -1R en el día. Le regresó todo al mercado.", {'+2R': G, '-1R': R}, (10.2, 12.3)),
 ('s6', "Otro día. Mismo plan, mismo objetivo.", "Otro día. Mismo plan, mismo objetivo.", {'plan.': B}, (12.3, 14.6)),
 ('s7', "Más dos erre: cierra la plataforma.", "+2R: cierra la plataforma.", {'+2R:': G, 'cierra': B}, (14.6, 16.5)),
 ('s8', "Y se levanta de la silla con más dos erre.", "Y se levanta de la silla con +2R.", {'+2R.': G}, (16.5, 18.3)),
 ('regla', "Llegaste a tu objetivo: cierra, y levántate.", "Llegaste a tu objetivo: cierra y levántate.", {'cierra': B, 'levántate.': B}, (18.3, 18.9)),
 ('cta', "Comenta cierro si te ha pasado. Y síguenos para más.", "Comenta \"CIERRO\" si te ha pasado. Y síguenos para más.", {'"CIERRO"': B}, (18.9, 19.6)),
]
# ---- remasters del resto (ids s1..sN; regla y cta se agregan solos) ----
def _mk(lines, end, regla, kw):
    out = []
    for i, (sp, cap, cols, a, b) in enumerate(lines):
        out.append(('hook' if i == 0 else f's{i}', sp, cap, cols, (a, b)))
    out.append(('regla', regla[0], regla[1], regla[2], (end, end + .6)))
    out.append(('cta', f"Comenta {kw.lower()} si te ha pasado. Y síguenos para más.", f"Comenta \"{kw}\" si te ha pasado. Y síguenos para más.", {f'"{kw}"': B}, (end + .6, end + 1.3)))
    return out
TAMANO = _mk([
 ("Un contrato de más... y la cuenta revienta.", "Un contrato de más… y la cuenta revienta.", {'más…': R, 'revienta.': R}, 0, 3.0),
 ("Uno más. No pasa nada.", "\"Uno más. No pasa nada.\"", {}, 3.0, 6.5),
 ("Bueno... otro más.", "\"Bueno… otro más.\"", {'más."': A}, 6.5, 8.7),
 ("Esta sí es la buena.", "\"Esta sí es la buena.\"", {'buena."': R}, 8.7, 10.95),
 ("Un movimiento normal del mercado... y pum. Se fue el límite del día.", "Un movimiento normal del mercado… y pum. Se fue el límite del día.", {'pum.': R, 'límite': R}, 10.95, 13.6),
 ("Otra vez. Pero ahora, con un tamaño que aguanta un día normal.", "Otra vez. Pero ahora con un tamaño que aguanta un día normal.", {'aguanta': G}, 13.6, 16.4),
 ("El mismo movimiento ya no te saca. Sigues en el juego.", "El mismo movimiento ya no te saca. Sigues en el juego.", {'juego.': G}, 16.4, 19.2),
], 19.2, ("Elige el tamaño que tu cuenta aguanta... no el que sueñas. Calcula tu tamaño con el stop, antes de entrar. Y anótalo en tu journal.", "Elige el tamaño que tu cuenta aguanta… no el que sueñas. Calcula tu tamaño con el stop antes de entrar. Y anótalo en tu journal.", {'aguanta…': G}), 'TAMAÑO')
RACHA = _mk([
 ("Cinco ganadas seguidas... no te hacen invencible.", "5 ganadas seguidas… no te hacen invencible.", {'5': G, 'invencible.': R}, 0, 3.0),
 ("Opera con el mismo tamaño. Una tras otra, va ganando.", "Opera con el mismo tamaño. Una tras otra, va ganando.", {'ganando.': G}, 3.0, 7.55),
 ("Cinco seguidas. Soy imparable.", "5 seguidas. \"Soy imparable.\"", {'imparable."': A}, 7.55, 9.4),
 ("Ahora voy con todo.", "\"Ahora voy con todo.\"", {'todo."': R}, 9.4, 11.3),
 ("Una sola pérdida... le borra cuatro ganancias.", "Una sola pérdida… le borra 4 ganancias.", {'4': R, 'ganancias.': R}, 11.3, 13.9),
 ("Otra vez. En racha o en caída, el mismo riesgo.", "Otra vez. En racha o en caída, el mismo riesgo.", {'mismo': B, 'riesgo.': B}, 13.9, 16.6),
 ("Así, una pérdida es solo eso: una pérdida.", "Así, una pérdida es solo eso: una pérdida.", {}, 16.6, 19.3),
], 19.3, ("La racha no sube tu riesgo. Tu ego, sí. Define tu riesgo por trade en tu plan, y no lo toques cuando vas ganando.", "La racha no sube tu riesgo. Tu ego sí. Define tu riesgo por trade en tu plan, y no lo toques cuando vas ganando.", {'ego': R}), 'EGO')
SOBREOP = _mk([
 ("Más lances... menos peces. Así se ve sobreoperar.", "Más lances… menos peces. Así se ve sobreoperar.", {'peces.': R, 'sobreoperar.': R}, 0, 3.0),
 ("¿No pica? Lanzo otra.", "\"¿No pica? Lanzo otra.\"", {'otra."': A}, 3.0, 6.75),
 ("Pero cada lance espanta al pez.", "Pero cada lance espanta al pez.", {'espanta': R}, 6.75, 9.5),
 ("Ocho trades. Cansado... y en negativo.", "8 trades. Cansado… y en negativo.", {'8': R, 'negativo.': R}, 9.5, 12.4),
 ("Otra vez. Un solo lance... y esperas.", "Otra vez. Un solo lance… y esperas.", {'esperas.': B}, 12.4, 17.2),
 ("Un buen trade vale por ocho malos.", "Un buen trade vale por 8 malos.", {'buen': G, 'trade': G}, 17.2, 19.4),
], 19.4, ("No ganas por operar más. Ganas por esperar el bueno. Ponte un máximo de trades por día. Y cuando llegues, cierra.", "No ganas por operar más. Ganas por esperar el bueno. Ponte un máximo de trades por día. Y cuando llegues, cierra.", {'esperar': G}), 'PEZ')
JOURNAL = _mk([
 ("Sin registro... repites el mismo error.", "Sin registro… repites el mismo error.", {'mismo': R, 'error.': R}, 0, 3.4),
 ("Lunes: cae en el mismo hoyo. Mala suerte.", "Lunes: cae en el mismo hoyo. \"Mala suerte.\"", {'hoyo.': R}, 3.4, 6.5),
 ("Martes: otra vez. Mala suerte... otra vez.", "Martes: otra vez. \"Mala suerte… otra vez.\"", {}, 6.5, 9.5),
 ("Miércoles: ya no es suerte. Es un patrón.", "Miércoles: ya no es suerte. Es un patrón.", {'patrón.': R}, 9.5, 12.6),
 ("Ahora lo anotas en tu journal... y lo ves.", "Ahora lo anotas en tu journal… y lo ves.", {'journal…': B}, 12.6, 16.3),
 ("Tu journal te avisa antes de caer. Y lo esquivas.", "Tu journal te avisa antes de caer. Y lo esquivas.", {'esquivas.': G}, 16.3, 20.0),
], 20.0, ("Lo que no anotas... lo vuelves a repetir. Cinco minutos al día en tu journal te ahorran semanas de errores.", "Lo que no anotas… lo vuelves a repetir. 5 minutos al día en tu journal te ahorran semanas de errores.", {'repetir.': R}), 'JOURNAL')
VENGANZA = _mk([
 ("Una pérdida no tumba tu cuenta. Lo que haces después, sí.", "Una pérdida no tumba tu cuenta. Lo que haces después, sí.", {'después,': R, 'sí.': R}, 0, 4.0),
 ("Pierde uno erre. Me la tiene que devolver.", "Pierde -1R. \"Me la tiene que devolver.\"", {'-1R.': R, 'devolver."': R}, 4.0, 7.0),
 ("Y entra otra vez... y otra... y otra.", "Y entra otra vez… y otra… y otra.", {'otra.': R}, 7.0, 8.9),
 ("No te tumbó la pérdida...", "No te tumbó la pérdida…", {}, 8.9, 10.35),
 ("te tumbó la venganza.", "te tumbó la venganza.", {'venganza.': R}, 10.35, 12.3),
 ("Otra vez. El mismo menos uno erre.", "Otra vez. El mismo -1R.", {'-1R.': B}, 12.3, 14.3),
 ("Pero ahora: aceptas, respiras... y cierras la plataforma.", "Pero ahora: aceptas, respiras… y cierras la plataforma.", {'aceptas,': G, 'respiras…': G, 'cierras': G}, 14.3, 18.0),
], 18.0, ("Una pérdida es un trade. La venganza es tu cuenta. Después de una pérdida, levántate cinco minutos antes de volver a ver el gráfico.", "Una pérdida es un trade. La venganza es tu cuenta. Después de una pérdida, levántate 5 minutos antes de volver a ver el gráfico.", {'venganza': R}), 'CALMA')
COSECHA = _mk([
 ("Ganó cinco de diez trades... y aun así, perdió.", "Ganó 5 de 10 trades… y aun así perdió.", {'5': G, 'perdió.': R}, 0, 3.0),
 ("Ciérralo antes de que regrese.", "\"Ciérralo antes de que regrese.\"", {'regrese."': A}, 3.0, 6.7),
 ("Cinco aciertos chiquitos.", "5 aciertos chiquitos.", {'chiquitos.': A}, 6.7, 9.5),
 ("Y cinco pérdidas de menos uno erre completo.", "Y 5 pérdidas de -1R completo.", {'-1R': R}, 9.5, 10.95),
 ("Acertó la mitad... y perdió.", "Acertó la mitad… y perdió.", {'perdió.': R}, 10.95, 12.3),
 ("Otra vez. Los mismos cinco aciertos.", "Otra vez. Los mismos 5 aciertos.", {}, 12.3, 14.5),
 ("Pero ahora: mi objetivo es más dos erre.", "Pero ahora: \"mi objetivo es +2R\".", {'+2R".': G}, 14.5, 16.7),
 ("Mismas pérdidas... y termina en más cinco erre.", "Mismas pérdidas… y termina en +5R.", {'+5R.': G}, 16.7, 18.3),
], 18.3, ("Si tu pérdida es completa... deja que tu ganancia también lo sea. Revisa tu erre be promedio en tu journal. Ahí está la respuesta.", "Si tu pérdida es completa… deja que tu ganancia también lo sea. Revisa tu R:B promedio en tu journal. Ahí está la respuesta.", {'ganancia': G}), 'COSECHA')
CARRIL = _mk([
 ("Vio a otro ganar tres mil dólares... y el que cayó fue él.", "Vio a otro ganar $3,000… y el que cayó fue él.", {'$3,000…': G, 'cayó': R}, 0, 3.0),
 ("Va en su carril, a su ritmo.", "Va en su carril, a su ritmo.", {'carril,': B}, 3.0, 4.7),
 ("Yo también debería...", "\"Yo también debería…\"", {}, 4.7, 6.4),
 ("Y triplica su riesgo.", "Y triplica su riesgo.", {'triplica': R}, 6.4, 8.6),
 ("Corrió la carrera de otro... y se cayó.", "Corrió la carrera de otro… y se cayó.", {'otro…': R, 'cayó.': R}, 8.6, 12.3),
 ("Otra vez. Ojos al frente.", "Otra vez. Ojos al frente.", {'frente.': B}, 12.3, 14.5),
 ("Mi carrera, mi riesgo.", "\"Mi carrera, mi riesgo.\"", {'riesgo."': G}, 14.5, 16.7),
 ("Su único rival: su yo de ayer.", "Su único rival: su yo de ayer.", {'ayer.': G}, 16.7, 18.3),
], 18.3, ("Tu cuenta no compite con nadie. Corre en tu carril. Lo que gana otro no cambia tu plan, ni tu riesgo.", "Tu cuenta no compite con nadie. Corre en tu carril. Lo que gana otro no cambia tu plan, ni tu riesgo.", {'carril.': B}), 'CARRIL')
OLAS = _mk([
 ("Cuatro trades... y ni una sola ola.", "4 trades… y ni una sola ola.", {'4': R, 'ola.': R}, 0, 3.0),
 ("Opera fuera de su horario. Algo se tiene que mover.", "Opera fuera de su horario. \"Algo se tiene que mover.\"", {'horario.': A}, 3.0, 6.9),
 ("Pero sin volumen, no hay ola.", "Pero sin volumen no hay ola.", {'volumen': A}, 6.9, 9.9),
 ("Cuatro trades. Menos dos erre. Cero olas.", "4 trades. -2R. Cero olas.", {'-2R.': R}, 9.9, 12.3),
 ("Otra vez. Ahora espera su sesión.", "Otra vez. Ahora espera su sesión.", {'sesión.': B}, 12.3, 14.5),
 ("Esta sí es mi ola.", "\"Esta sí es mi ola.\"", {'ola."': G}, 14.5, 16.5),
 ("Un trade. Más dos erre.", "1 trade. +2R.", {'+2R.': G}, 16.5, 18.3),
], 18.3, ("Fuera de tu horario, solo hay agua plana. Espera tu ola. Elige tu sesión, anótala en tu plan, y respétala.", "Fuera de tu horario solo hay agua plana. Espera tu ola. Elige tu sesión, anótala en tu plan, y respétala.", {'ola.': B}), 'OLA')
