from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)


def konto_schluessel(request: Request) -> str:
    """Zaehlt je Konto statt je IP-Adresse - fuer Routen hinter dem Login.

    Mobilfunkanbieter und Gym-WLANs haengen viele Leute hinter eine Adresse.
    Sechs Fotos hochzuladen braucht schon ein Dutzend Anfragen; je IP gezaehlt
    nahm einer dem naechsten das Kontingent weg.

    Der Import steht in der Funktion, weil security.py die Datenbank laedt.
    Ohne gueltiges Token zaehlt die Adresse - die Route selbst antwortet dann
    ohnehin mit 401.
    """
    from .security import user_id_from_token

    kopf = request.headers.get("authorization", "")
    art, _, token = kopf.partition(" ")
    user_id = user_id_from_token(token) if art.lower() == "bearer" else None
    return f"konto:{user_id}" if user_id else get_remote_address(request)
