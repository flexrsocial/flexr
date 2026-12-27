from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from . import api_i18n
from .config import settings
from .rate_limit import limiter
from .routers import (
    admin, auth, billing, cancellation, email_verify, geo, gyms, matches, messages, notices,
    notifications, profiles, safety, store_billing, swipes,
    verification, withdrawal,
)

# Tabellen werden per Alembic-Migration angelegt (siehe backend/alembic/),
# nicht mehr über Base.metadata.create_all().

async def _raise_threadpool_limit() -> None:
    """Hebt Starlettes Standard-Thread-Limit (40) auf die Größe des DB-Pools.

    Jeder synchrone Endpunkt (die gesamte API, siehe routers/) läuft in einem
    eigenen Thread aus diesem Pool, nicht auf dem Event-Loop. Bei 40 Threads
    aber bis zu 40 Datenbankverbindungen (siehe database.py) wäre unter
    gleichzeitiger Last mal der Thread-, mal der Pool-Deckel die künstliche
    Grenze - hier auf denselben Wert wie pool_size + max_overflow gesetzt,
    damit beide gemeinsam ausgeschöpft werden können.
    """
    import anyio

    anyio.to_thread.current_default_thread_limiter().total_tokens = 40


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    # Frueher @app.on_event("startup") - in FastAPI veraltet.
    await _raise_threadpool_limit()
    yield


# Erkennt die lokale Entwicklungsumgebung am selben Merkmal, an dem schon das
# Admin-Cookie entscheidet, ob es "Secure" setzt (routers/admin.py).
_lokal = settings.frontend_url.startswith("http://")

# /docs, /redoc und /openapi.json beschreiben jede Route samt Schema - auch die
# des Admin-Bereichs (Moderation, Nutzer-PII, Verifizierungsfotos). Hinter dem
# nginx aus deploy/ sind sie heute nicht erreichbar, weil dort nur /api/ zum
# Dienst durchgereicht wird. Darauf verlaesst sich der Dienst aber nicht - das
# ist dieselbe Ueberlegung, aus der die Schutz-Header unten auch dann gesetzt
# werden, wenn nginx sie ohnehin schon liefert. Lokal bleibt die Dokumentation
# wie gehabt.
app = FastAPI(
    title="FLEXR API",
    lifespan=_lifespan,
    docs_url="/docs" if _lokal else None,
    redoc_url="/redoc" if _lokal else None,
    openapi_url="/openapi.json" if _lokal else None,
)


app.state.limiter = limiter


def _rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Wie slowapis eigener Handler (Status, Retry-Header), aber mit einem Satz,
    den ein Mensch lesen kann - statt "Rate limit exceeded: 5 per 1 hour"."""
    response = _rate_limit_exceeded_handler(request, exc)
    text = (
        "Too many attempts. Please wait a moment and try again."
        if api_i18n.request_language(request) == "en"
        else "Zu viele Versuche. Bitte warte einen Moment und versuche es erneut."
    )
    neu = JSONResponse({"detail": text}, status_code=response.status_code)
    for name, wert in response.headers.items():
        if name.lower().startswith(("retry-after", "x-ratelimit")):
            neu.headers[name] = wert
    return neu


async def _http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Fehlermeldungen in der Sprache des Clients (siehe app/api_i18n.py)."""
    exc.detail = api_i18n.translate_detail(exc.detail, api_i18n.request_language(request))
    return await http_exception_handler(request, exc)


async def _validation_exception_handler(request: Request, exc: RequestValidationError):
    lang = api_i18n.request_language(request)
    return JSONResponse(
        status_code=422,
        content=jsonable_encoder(
            {"detail": api_i18n.translate_validation_errors(exc.errors(), lang)}
        ),
    )


app.add_exception_handler(RateLimitExceeded, _rate_limit_handler)
app.add_exception_handler(StarletteHTTPException, _http_exception_handler)
app.add_exception_handler(RequestValidationError, _validation_exception_handler)
app.add_middleware(SlowAPIMiddleware)

# GZip: JSON-Antworten (Decks, Match- und Nachrichtenlisten) sind hochgradig
# komprimierbar - spürbar weniger Datenvolumen für mobile Clients bei
# vernachlässigbarer CPU-Last. minimum_size vermeidet den Overhead für die
# vielen kleinen Antworten (z.B. {"status": "ok"}).
app.add_middleware(GZipMiddleware, minimum_size=1024)

# Die beiden localhost-Adressen sind Entwicklungsadressen (Vite bzw. die API
# selbst) und standen hier bisher auch in der Produktion. Zusammen mit
# allow_credentials=True heisst das: Jede Seite, die auf dem Rechner eines
# angemeldeten Nutzers unter einem dieser Ports ausgeliefert wird, duerfte die
# echte API mit seinen Zugangsdaten ansprechen. Sie gelten deshalb nur noch
# lokal - erkannt am selben Merkmal, an dem schon das Admin-Cookie entscheidet,
# ob es "Secure" setzt (routers/admin.py): ein frontend_url ohne TLS.
#
# Die nativen Apps sind davon nicht betroffen: Sie senden keinen Origin-Header
# und unterliegen der Same-Origin-Policy nicht.
_cors_origins = [settings.frontend_url]
if _lokal:
    # dict.fromkeys haelt die Reihenfolge und wirft Doppelte raus - frontend_url
    # ist lokal haeufig selbst eine der beiden Adressen.
    _cors_origins = list(dict.fromkeys(
        _cors_origins + ["http://localhost:5173", "http://localhost:8000"]
    ))

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def security_headers(request, call_next):
    """Schutz-Header für alle API-Antworten.

    Die statischen Seiten bekommen ihre Header von nginx (siehe
    deploy/nginx-flexr.conf); die API antwortet aber auch direkt an Clients und
    soll sich nicht darauf verlassen, hinter genau diesem nginx zu stehen.

    Kein CSP hier: Die API liefert ausschließlich JSON, das nichts ausführt.
    Die Content-Security-Policy gehört zu den HTML-Auslieferungen.
    """
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "DENY")
    # Antworten mit Profil-, Chat- oder Prüfdaten dürfen nirgends
    # zwischengespeichert werden - weder im Browser noch in einem Proxy.
    if request.url.path.startswith("/api/") and request.url.path != "/api/health":
        response.headers.setdefault("Cache-Control", "no-store")
    return response


app.include_router(auth.router)
app.include_router(email_verify.router)
app.include_router(profiles.router)
app.include_router(swipes.router)
app.include_router(matches.router)
app.include_router(messages.router)
app.include_router(notifications.router)
app.include_router(billing.router)
# Kaeufe in den Apps (App Store / Play Store). Eigener Router, gleiches
# Praefix: Fuer die Clients ist es dieselbe Abteilung, im Code aber eine
# ganz andere Vertrauensfrage (siehe routers/store_billing.py).
app.include_router(store_billing.router)
app.include_router(safety.router)
# Ohne Anmeldezwang - siehe die Modulkommentare: § 13a FAGG, § 312k BGB und
# Art. 16 DSA stehen jedem offen, nicht nur angemeldeten Nutzern.
app.include_router(withdrawal.router)
app.include_router(cancellation.router)
app.include_router(notices.router)
app.include_router(verification.router)
app.include_router(gyms.router)
app.include_router(geo.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
