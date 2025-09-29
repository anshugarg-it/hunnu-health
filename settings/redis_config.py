from redis.cluster import RedisCluster
from random import choice
from config import conf
import redis
import json


class RedisCache:

    def __init__(self) -> None:
        super().__init__()
        self.connections = []

        for host in conf.REDIS_HOSTS:
            redis_connector = redis.Redis.from_url(host)

            if redis_connector.ping():
                self.connections.append(redis_connector)

    def __call__(self):
        return choice(self.connections)

    def __str__(self) -> str:
        return f"""CONNECTED WITH {self.connections}"""

    def __getitem__(self, index):
        return self.connections[index]

    def __iter__(self):
        return iter(self.connections)

    def __del__(self):
        for conn in self:
            try:
                conn.close()
            except Exception as e:
                pass


def get_redis_client():
    redis_nodes = [
        {
            'host': conf.REDIS_CACHE_HOST, 'port': conf.REDIS_CACHE_PORT
        }
    ]

    redis_client = RedisCluster(
        startup_nodes = redis_nodes,
        password = conf.REDIS_CACHE_PASSWORD
    )

    yield redis_client
    redis_client.close()


def get_cache(key,redis_cache):
    try:
        redis_result = redis_cache.get(key)
        json_result  = json.loads(redis_result)

    except Exception:
        return None

    else:
        return json_result


def set_cache(key,value,redis_cache,expiry=conf.REDIS_CACHE_AGE_SEC):
    try:
        redis_cache.set(key,json.dumps(value),expiry)

    except Exception:
        return False

    else:
        return True
