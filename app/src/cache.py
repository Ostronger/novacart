import json
import redis
from config import Config


CACHE_KEY = "products"
CACHE_TTL = 60


redis_client = redis.Redis(
    host=Config.REDIS_HOST,
    port=Config.REDIS_PORT,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1
)


def check_cache():
    try:
        return redis_client.ping()

    except redis.RedisError:
        return False


def get_cached_products():
    data = redis_client.get(CACHE_KEY)

    if data is None:
        return None

    return json.loads(data)


def set_cached_products(products):
    redis_client.setex(
        CACHE_KEY,
        CACHE_TTL,
        json.dumps(products, default=str)
    )


def invalidate_cache():
    redis_client.delete(CACHE_KEY)