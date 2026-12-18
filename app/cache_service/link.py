from ..core.redis import r

def get_cache_url(short_code):
  cache_key = f"url:{short_code}"
  long_url = r.get(cache_key)
  return long_url

def set_cache(short_code, long_url):
  cache_key = f"url:{short_code}"

  r.set(cache_key, long_url, ex=3600)


def delete_cache(short_code):
  cache_key = f"url:{short_code}"
  r.delete(cache_key)