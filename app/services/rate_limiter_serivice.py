from fastapi import Request, HTTPException
from ..core.redis import r
from redis.exceptions import RedisError



def is_allowed(client_id: str, limit: int, window_seconds: int) -> bool:
    key = f"ratelimit:{client_id}"

    try:
        current_count = r.incr(key)

        if current_count == 1:
            r.expire(key, window_seconds)

    except RedisError:
        print("Rate limiting failed due to Redis failure")
        return True

    return current_count <= limit


def rate_limiter(limit: int, window_seconds: int):
    def dependency(request: Request):
        client_ip = request.client.host
        access = is_allowed(client_ip, limit, window_seconds)
        if not access:
            raise HTTPException(status_code=429, detail="Too many requests")
    return dependency


  