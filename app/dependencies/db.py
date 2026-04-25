from app.database import get_db as _get_db
from app.redis_client import get_redis as _get_redis

get_db = _get_db
get_redis = _get_redis