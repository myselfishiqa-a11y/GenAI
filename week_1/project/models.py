import json, time, requests
from pathlib import Path

CACHE_FILE = Path(__file__).resolve().parent / "models_cache.json"
CACHE_HOURS=24
SAFE_DEFAULT=["openrouter/free"]

def _fetch_free_models(limit:int=8)-> list:
    r = requests.get("https://openrouter.ai/api/v1/models", timeout=10)
    r.raise_for_status()
    free = [m for m in r.json()["data"] if m["id"].endswith(":free") and "toolcall" not in m["id"].lower()]
    free.sort(key=lambda m: m.get("created", 0), reverse=True)  # newest first
    return [m["id"] for m in free[:limit]]

def get_models()->dict:
    #1. using cache if it is recent
    try:
        with open(CACHE_FILE) as f:
            cache=json.load(f)
        if (time.time()-cache["time"] < CACHE_HOURS*3600):
            return _to_dict(cache["models"])
        
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        pass

    #2. otherwise fetch fresh and save
    try:
        ids=_fetch_free_models()
        if ids:
            with open(CACHE_FILE,"w") as f:
                json.dump({"time":time.time(),"models":ids},f)
            return _to_dict(ids)
        
    except (requests.RequestException, KeyError, ValueError) as e:
        print(f"Couldn't fetch fresh models ({e}).")

    #3. fetch failed: try an old cache, else the safe default
    try:
        with open(CACHE_FILE) as f:
            return _to_dict(json.load(f)["models"])
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        return _to_dict(SAFE_DEFAULT)

def _to_dict(ids:list)->dict:
    ids=ids+[m for m in SAFE_DEFAULT if m not in ids] # safe default always last
    return {(i+1) : m for i,m in enumerate(ids)}

MODELS=get_models()