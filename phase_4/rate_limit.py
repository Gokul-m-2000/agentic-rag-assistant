from slowapi import Limiter
from security import hash_api_key

def get_rate_limit_key(request):
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return hash_api_key(api_key)

    return request.client.host if request.client else "unknown"


limiter = Limiter(key_func=get_rate_limit_key)