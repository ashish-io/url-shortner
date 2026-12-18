from redis.exceptions import RedisError
from ..core.redis import r

def get_cache_url(short_code):
  cache_key = f"url:{short_code}"
  try:
    long_url = r.get(cache_key)
  except RedisError:
    return None
  return long_url

def set_cache(short_code, long_url):
  cache_key = f"url:{short_code}"

  try:
    r.set(cache_key, long_url, ex=3600)
  except RedisError:
    pass


def delete_cache(short_code):
  cache_key = f"url:{short_code}"
  try:
    r.delete(cache_key)
  except RedisError:
    pass
