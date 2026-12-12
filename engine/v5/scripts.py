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
