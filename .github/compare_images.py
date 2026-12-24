"""Compare the responses of the old (:8101) and new (:8102) image.

One search, one live listing, one removed listing per image, one attempt each.
Prints structure and types only: listings contain personal data and CI logs are public.
"""

import json
import sys
import time
import urllib.error
import urllib.request

PORTS = {"old": 8101, "new": 8102}
REMOVED_ID = "2500000000"


def fetch(port, path, timeout):
    start = time.time()
    try:
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}{path}", timeout=timeout
        ) as r:
            status, body = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        status, body = e.code, None
    except OSError as e:
        status, body = type(e).__name__, None
    return status, body, round(time.time() - start, 1)


def shape(v):
    if isinstance(v, dict):
        return {k: shape(x) for k, x in sorted(v.items())}
    if isinstance(v, list):
        return sorted({json.dumps(shape(x), sort_keys=True) for x in v})
    return type(v).__name__


def facts(body):
    """The fields that decide whether a listing counts as active or removed."""
    d = (body or {}).get("data")
    if not isinstance(d, dict):
        return None
    return {
        "id_is_error": "[ERROR]" in str(d.get("id")),
        "title_is_error": "[ERROR]" in str(d.get("title")),
        "status": d.get("status"),
        "removal_reason": d.get("removal_reason", "<absent>"),
        "price_is_zero": (d.get("price") or {}).get("amount") in ("0", 0),
        "images": len(d.get("images") or []),
        "seller_name_set": bool((d.get("seller") or {}).get("name")),
        "zip_set": bool((d.get("location") or {}).get("zip")),
    }


def compare(label, path, timeout):
    res = {n: fetch(p, path, timeout) for n, p in PORTS.items()}
    for n, (status, body, secs) in res.items():
        print(f"{label} {n}: status={status} {secs}s", flush=True)
        if isinstance(body, dict) and "results" in body:
            print(f"  results={len(body['results'])}")
        print("  shape", json.dumps(shape(body), sort_keys=True))
        print("  facts", facts(body))
    (so, bo, _), (sn, bn, _) = res["old"], res["new"]
    same = so == sn and shape(bo) == shape(bn) and facts(bo) == facts(bn)
    print(f"{label}: {'SAME' if same else 'DIFFERENT'}\n", flush=True)
    return same, bo, bn


def main():
    same, old, new = compare("search", "/inserate?query=lego&page_count=1", 120)
    hits = (old or {}).get("results") or (new or {}).get("results") or []
    if not hits:
        sys.exit("INCONCLUSIVE: no search results from either image, stopping here")
    ok = [same]
    ok.append(compare("live listing", f"/inserat/{hits[0]['adid']}", 30)[0])
    ok.append(compare("removed listing", f"/inserat/{REMOVED_ID}", 30)[0])
    sys.exit(0 if all(ok) else "responses differ, see above")


if __name__ == "__main__":
    main()
