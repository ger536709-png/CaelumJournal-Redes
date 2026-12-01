# Autopublicación gratis (GitHub Actions + APIs oficiales)

`.github/workflows/publicar.yml` corre todos los días a las 18:05 America/Mazatlan, lee `calendario.json`
y publica la entrada de hoy con `engine/publicar.py`. Costo: $0 (repo público = minutos ilimitados;
las APIs de YouTube e Instagram son gratuitas). `publicado.json` guarda lo ya publicado para no duplicar.
Si faltan los secretos de una red, esa red se salta sin error.

Secretos: GitHub → repo → Settings → Secrets and variables → Actions → New repository secret.

## YouTube (una sola vez, ~15 min)
1. https://console.cloud.google.com → proyecto nuevo "caelum-redes".
2. APIs y servicios → Biblioteca → activar **YouTube Data API v3**.
3. Pantalla de consentimiento OAuth → Externo → agrega tu correo como usuario de prueba →
   **Publicar app (En producción)**. Si se queda en "Prueba", el token caduca cada 7 días.
4. Credenciales → Crear ID de cliente OAuth → **Aplicación web** → URI de redirección:
   `https://developers.google.com/oauthplayground`
5. Entra a https://developers.google.com/oauthplayground → engrane ⚙ → "Use your own OAuth credentials" →
   pega ID y secreto → en el paso 1 escribe `https://www.googleapis.com/auth/youtube.upload` →
   Authorize (elige el canal **Caelum**; acepta la advertencia "app no verificada") →
   Exchange authorization code for tokens → copia el **Refresh token**.
6. Secretos: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

Importante: Google sube como **privados** los videos de proyectos de API no auditados. Para que salgan públicos,
llena el formulario gratuito de auditoría de la API de YouTube (YouTube API Services – Audit and Quota Extension).
Mientras tanto, los videos quedan privados y hay que pasarlos a públicos en YouTube Studio.
Cuota gratis: 10 000 unidades/día ≈ 6 subidas/día (usamos 1).

## Instagram (opcional: hoy lo publica Windsor.ai)
1. https://developers.facebook.com → Crear app → caso de uso "Administrar mensajes y contenido en Instagram".
2. API de Instagram con inicio de sesión de Instagram → agrega la cuenta @caelumjournal (profesional) →
   **Generar token** (permisos `instagram_business_basic`, `instagram_business_content_publish`,
   `instagram_business_manage_comments`). Ahí mismo aparece el ID de la cuenta.
3. Secretos: `IG_USER_ID`, `IG_ACCESS_TOKEN`. El token dura 60 días; el script lo renueva en cada corrida.

## Probar / publicar a mano
GitHub → Actions → "Publicar redes" → Run workflow → fecha (p. ej. 2026-11-30) y redes (`youtube`).
