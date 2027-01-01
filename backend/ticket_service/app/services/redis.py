from uuid import UUID

import redis.asyncio as redis


class RedisService:
    def __init__(self, url: str):
        self.redisClient = redis.from_url(url, decode_responses=True)
        self._redis_limit_script = self.redisClient.register_script(
            """
            local count = redis.call('INCR', KEYS[1])
            if count == 1 then
                redis.call('EXPIRE', KEYS[1], ARGV[1])
            end
            if count > tonumber(ARGV[2]) then
                return 0
            end
            return count
            """
        )

    async def get(self, key: str) -> str | None:
        return await self.redisClient.get(key)  # type: ignore

    async def set(self, key: str, value: str | float | bytes, ex: int | None = None):
        return await self.redisClient.set(key, value, ex=ex)

    async def delete(self, key: str):
        return await self.redisClient.delete(key)

    async def allow_request(self, user_id: UUID, limit: int = 100, window: int = 60):
        key = f"rate_limit:{user_id}"

        result = await self._redis_limit_script(keys=[key], args=[window, limit])

        return {
            "allowed": bool(result),
            "retry_after": await self.redisClient.ttl(key),
        }
