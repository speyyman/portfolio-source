"""A rebuild, written in December 2026, of the idea behind time-limited download links.
It is not the code of the original service."""
import hashlib
import hmac
import time

def _signature(secret, track, quality, user, expires):
    message = "\n".join((track, str(quality), user, str(expires))).encode()
    return hmac.new(secret, message, hashlib.sha256).hexdigest()

def sign(secret, track, quality, user, lifetime=900, now=None):
    """The parts of a link that lets one user fetch one version of one track until it expires."""
    expires = int(time.time() if now is None else now) + lifetime
    return {"track": track, "quality": quality, "user": user, "expires": expires,
            "signature": _signature(secret, track, quality, user, expires)}

def verify(secret, link, now=None):
    """True only if nothing in the link was changed and it has not expired."""
    want = _signature(secret, link["track"], link["quality"], link["user"], link["expires"])
    if not hmac.compare_digest(want, link["signature"]):
        return False
    return (time.time() if now is None else now) < link["expires"]
