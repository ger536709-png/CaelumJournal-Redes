#!/usr/bin/env python3
"""Publica la entrada de hoy de calendario.json en YouTube e Instagram (APIs oficiales, gratis).

Uso: python3 engine/publicar.py [--fecha AAAA-MM-DD] [--redes youtube,instagram]
Secretos (variables de entorno). Si faltan los de una red, esa red se salta sin error:
  YouTube:   YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
  Instagram: IG_USER_ID, IG_ACCESS_TOKEN   (API de Instagram con inicio de sesión de Instagram)
Evita duplicados con publicado.json (raíz del repo). Nunca borra nada.
"""
import argparse, datetime, json, os, sys, time
from zoneinfo import ZoneInfo
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/ger536709-png/caelumjournal-redes/main/"
STATE = os.path.join(ROOT, "publicado.json")
IG = "https://graph.instagram.com/v21.0"
TAGS = ["trading", "psicotrading", "psicologia del trading", "cuenta fondeada", "prop firm",
        "fundednext", "gestion de riesgo", "day trading", "trading para principiantes",
        "futuros", "forex", "caelumjournal"]
errores = []


def log(*a):
    print(*a, flush=True)


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {}


def save_state(s):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def yt_description(caption):
    lines = [l for l in caption.split("\n") if not l.lstrip().startswith(("📌", "📤"))]
    return "\n".join(lines).replace("@caelumjournal", "CaelumJournal")


# ---------------- YouTube ----------------
def yt_token():
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def yt_upload(entry):
    tok = yt_token()
    video = requests.get(RAW + entry["file"], timeout=300)
    video.raise_for_status()
    meta = {"snippet": {"title": entry["yt_title"], "description": yt_description(entry["caption"]),
                        "tags": TAGS, "categoryId": "27", "defaultLanguage": "es"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    init = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(video.content))},
        data=json.dumps(meta), timeout=60)
    if init.status_code != 200:
        raise RuntimeError(f"YouTube init {init.status_code}: {init.text[:400]}")
    up = requests.put(init.headers["Location"], data=video.content,
                      headers={"Content-Type": "video/mp4"}, timeout=900)
    if up.status_code not in (200, 201):
        raise RuntimeError(f"YouTube upload {up.status_code}: {up.text[:400]}")
    j = up.json()
    log("YouTube OK:", j["id"], "privacidad:", j.get("status", {}).get("privacyStatus"))
    return j["id"]


# ---------------- Instagram ----------------
def ig(method, path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    r = requests.request(method, f"{IG}/{path}", params=params, timeout=120)
    if r.status_code >= 400:
        raise RuntimeError(f"Instagram {path} {r.status_code}: {r.text[:400]}")
    return r.json()


def ig_wait(container, limit=600):
    t0 = time.time()
    while time.time() - t0 < limit:
        st = ig("GET", container, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram contenedor {container}: {st}")
        time.sleep(10)
    raise RuntimeError("Instagram: el contenedor no terminó de procesarse a tiempo")


def ig_publish(container, caption, comment):
    uid = os.environ["IG_USER_ID"]
    ig_wait(container)
    media = ig("POST", f"{uid}/media_publish", creation_id=container)["id"]
    log("Instagram OK:", media, "|", caption.split("\n")[0])
    if comment:
        try:
            ig("POST", f"{media}/comments", message=comment)
        except Exception as e:  # el post ya quedó; solo se anota
            errores.append(f"Instagram comentario {media}: {e}")
    return media


def ig_video(entry):
    uid = os.environ["IG_USER_ID"]
    c = ig("POST", f"{uid}/media", media_type="REELS", video_url=RAW + entry["file"],
           caption=entry["caption"], share_to_feed="true", thumb_offset="1600")["id"]
    return ig_publish(c, entry["caption"], entry.get("first_comment"))


def ig_carousel(item):
    uid = os.environ["IG_USER_ID"]
    kids = [ig("POST", f"{uid}/media", image_url=RAW + p, is_carousel_item="true")["id"] for p in item["images"]]
    for k in kids:
        ig_wait(k)
    c = ig("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), caption=item["caption"])["id"]
    return ig_publish(c, item["caption"], item.get("first_comment"))


def ig_refresh_token():
    """Extiende la vigencia del token largo (60 días) en cada corrida."""
    try:
        r = requests.get(f"https://graph.instagram.com/refresh_access_token",
                         params={"grant_type": "ig_refresh_token", "access_token": os.environ["IG_ACCESS_TOKEN"]},
                         timeout=30)
        if r.ok and r.json().get("access_token") != os.environ["IG_ACCESS_TOKEN"]:
            errores.append("Instagram devolvió un token nuevo: actualiza el secreto IG_ACCESS_TOKEN.")
    except Exception:
        pass


# ---------------- main ----------------
def retry(fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        log("Error, reintento en 60 s:", e)
        time.sleep(60)
        return fn(*a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha")
    ap.add_argument("--redes", default="youtube,instagram")
    a = ap.parse_args()
    hoy = a.fecha or datetime.datetime.now(ZoneInfo("America/Mazatlan")).date().isoformat()
    redes = {r.strip() for r in a.redes.split(",") if r.strip()}
    cal = json.load(open(os.path.join(ROOT, "calendario.json"), encoding="utf-8"))
    entry = next((e for e in cal["entries"] if e["date"] == hoy), None)
    if not entry:
        log("Sin entrada para", hoy)
        return 0
    yt_ok = all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    ig_ok = all(os.environ.get(k) for k in ("IG_USER_ID", "IG_ACCESS_TOKEN"))
    state = load_state()
    day = state.setdefault(hoy, {})
    if ig_ok and "instagram" in redes:
        ig_refresh_token()

    if entry["type"] == "video":
        key_yt, key_ig = f"youtube:{entry['id']}", f"instagram:{entry['id']}"
        if "youtube" in redes:
            if not yt_ok:
                log("YouTube: sin secretos, se salta")
            elif key_yt in day:
                log("YouTube: ya publicado", day[key_yt])
            else:
                try:
                    day[key_yt] = retry(yt_upload, entry); save_state(state)
                except Exception as e:
                    errores.append(f"YouTube {entry['id']}: {e}")
        if "instagram" in redes:
            if not ig_ok:
                log("Instagram: sin secretos, se salta")
            elif key_ig in day:
                log("Instagram: ya publicado", day[key_ig])
            else:
                try:
                    day[key_ig] = retry(ig_video, entry); save_state(state)
                except Exception as e:
                    errores.append(f"Instagram {entry['id']}: {e}")
    elif entry["type"] == "posts" and "instagram" in redes:
        if not ig_ok:
            log("Instagram: sin secretos, se salta")
        for i, item in enumerate(entry["items"]):
            if not ig_ok:
                break
            k = f"instagram:{item['id']}"
            if k in day:
                log("Instagram: ya publicado", k); continue
            if i:
                time.sleep(120)
            try:
                day[k] = retry(ig_carousel, item); save_state(state)
            except Exception as e:
                errores.append(f"Instagram {item['id']}: {e}")

    if not day:
        del state[hoy]
    save_state(state)
    for e in errores:
        log("::error::" + e)
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
