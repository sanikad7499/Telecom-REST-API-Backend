"""Best-effort Redis cache. API continues normally when Redis is unavailable."""
import json, os, logging
from redis import Redis
log=logging.getLogger(__name__)
_client=None

def client():
    global _client
    if _client is None:
        _client=Redis.from_url(os.getenv('REDIS_URL','redis://localhost:6379/0'),decode_responses=True,socket_connect_timeout=0.4,socket_timeout=0.4)
    return _client

def get_json(key):
    try:
        value=client().get(key)
        return json.loads(value) if value else None
    except Exception as exc:
        log.warning('Redis read unavailable: %s',exc); return None

def set_json(key,value,ttl=60):
    try: client().setex(key,ttl,json.dumps(value,default=str))
    except Exception as exc: log.warning('Redis write unavailable: %s',exc)

def invalidate(prefix):
    try:
        r=client()
        for key in r.scan_iter(match=f'{prefix}*'): r.delete(key)
    except Exception as exc: log.warning('Redis invalidation unavailable: %s',exc)
