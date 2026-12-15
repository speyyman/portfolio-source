---
title: "Streaming backend"
summary: "The backend of a music streaming service: 128 and 320 kbps audio, time-limited download tokens and an artist-portal backend. It never went live."
group: "Things I built"
kind: "Backend"
status: "done"
see: ["second-brain-os"]
state: "Not deployed"
date: "2026-10-22"
period: {"label": "Built", "value": "March to May 2025", "short": "2025"}
updated: "December 2026"
order: 4
code: ["streaming-rebuild"]
---

From March to May 2025 I built the backend for a music streaming service. It never went live, and I worked on the backend only.

## What I built

- A 128 kbps and a 320 kbps version of each track.
- Time-limited tokens for offline downloads.
- The backend of an artist portal, for uploads and analytics.

## Why two bit rates

Speed was not the limit. In early 2025 the median mobile download in Afghanistan was 8.13 Mbps<sup><a href="#s1">1</a></sup>, and a 320 kbps stream needs 0.32 Mbps. Cost was. In January 2025 the authorities set the price of 1 GB of mobile data at 95 afghanis, about $1.20<sup><a href="#s3">2</a></sup>. The ITU puts a 5 GB data plan at 18.3% of average monthly income<sup><a href="#s4">3</a></sup>.

| Rate | 4 min song | 1 hour | Hours per GB | Month |
|---|---|---|---|---|
| 128 kbps | 3.8 MB | 58 MB | 17 | 164 AFN |
| 320 kbps | 9.6 MB | 144 MB | 7 | 410 AFN |

<p class="source">My arithmetic from the bit rates, rounded and counting audio only. The month column is one hour a day for 30 days, with 1 GB as 1,000 MB at 95 AFN. Code: analysis/streaming-rebuild/</p>

The lower rate cuts the data a listener pays for to 40%. A downloaded track also plays again without using more data.

## The code shown here

The original code is not on this site. What follows is a small rewrite I made for the site in December 2026 to show the idea of an expiring link. The server signs the track, quality, user and expiry time with a secret, so changing any of them makes the check fail.

```python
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
```

Seven small tests cover it: a fresh link works, an expired one does not, and an edited one is refused.

## Sources

<span id="s2"></span><span id="s5"></span><span id="s6"></span><span id="s7"></span><span id="s8"></span>

1. <span id="s1"></span>DataReportal, [Digital 2025: Afghanistan](https://datareportal.com/reports/digital-2025-afghanistan), 3 March 2025. Speed figures are from Ookla.
2. <span id="s3"></span>Amu TV, [Citizens say internet costs remain high despite price cuts](https://amu.tv/148044/), 2 January 2025.
3. <span id="s4"></span>ITU, [DataHub: Afghanistan](https://datahub.itu.int/data/?e=AFG), accessed 2026-12-14.
