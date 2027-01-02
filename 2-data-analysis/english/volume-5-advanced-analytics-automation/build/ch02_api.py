"""LOCAL demonstration API for Chapter 2 (Section 2.6): a fake "parcel tracking service" of a fictional carrier.

Started by `tools_ch02.api_server()` (uvicorn, 127.0.0.1, port > 20000). Nothing is exposed outside the machine.
BUILT-IN behavior (so that the demonstrations are reproducible):
  - the header `Authorization: Bearer <key>` is required; the expected key is in the environment variable PARCEL_API_KEY;
  - GET /parcels?cursor=&size=: 200 parcels per page by default (maximum 500), pagination by opaque cursor ("c200"...);
  - simulated failure: the 7th request gets an error 500 (only once); every request whose number is a multiple of 10 gets 429 "too many requests"
    with the Retry-After header (in seconds; 0 here so as not to slow the examples down);
  - GET /health: answers 200 without a key (used to know whether the server is ready, not counted among the requests);
  - POST /_reset: sets the counter back to zero.
The data are the 2025 deliveries of Volume III (`deliveries.csv`), without any customer identifier.
"""
import os

import pandas as pd
from fastapi import FastAPI, Header, HTTPException, Response

app = FastAPI(title="Parcel tracking (demonstration)")
_state = {"n": 0}
_data = {}


def _parcels():
    if "df" not in _data:
        d = pd.read_csv(os.path.join(os.environ["DATA"], "deliveries.csv"))
        d = d[d["order_date"].str[:4] == "2025"].reset_index(drop=True)
        _data["df"] = d[["order_id", "order_date", "carrier", "ship_date", "delivery_date", "promised_days", "damaged", "late"]]
    return _data["df"]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/_reset")
def reset():
    _state["n"] = 0
    return {"n": 0}


@app.get("/parcels")
def parcels(response: Response, cursor: str = "c0", size: int = 200, authorization: str = Header(default="")):
    if authorization != f"Bearer {os.environ.get('PARCEL_API_KEY', '')}":
        raise HTTPException(status_code=401, detail="missing or invalid key")
    _state["n"] += 1
    n = _state["n"]
    if n == 7:
        raise HTTPException(status_code=500, detail="simulated internal error")
    if n % 10 == 0:
        raise HTTPException(status_code=429, detail="too many requests", headers={"Retry-After": "0"})
    size = max(1, min(size, 500))
    start = int(cursor[1:])
    d = _parcels()
    page = d.iloc[start:start + size]
    following = f"c{start + size}" if start + size < len(d) else None
    return {"data": page.to_dict(orient="records"), "next": following, "total": len(d)}
