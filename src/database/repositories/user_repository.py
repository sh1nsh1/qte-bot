from asyncpg import Record
from asyncpg import exceptions as pgex
from asyncpg.pool import Pool

import exceptions as exs
from models import User


class UserRepostory:
    def __init__(self, pool: Pool):
        self.pool = pool

    async def create(self, user_id: int, username: str, phone_number: int) -> None:
        async with self.pool.acquire() as conn:
            try:
                await conn.execute(f"INSERT INTO users VALUES({user_id}, {username}, {phone_number})")
            except pgex.DuplicateColumnError as ex:
                raise exs.DatabaseException("Пользователь уже существует", ex)

    async def get(self, user_id: int) -> User | None:
        async with self.pool.acquire() as conn:
            row: Record = await conn.fetchrow(
                f"SELECT user_id, username, phone_number FROM users WHERE user_id = {user_id}"
            )
            if not row:
                return None

            return User(row["user_kd"], row["username"], row["phone_number"])

    async def delete(self, user_id: int) -> bool:
        async with self.pool.acquire() as conn:
            try:
                user_id = await conn.fetch(f"DELETE FROM users WHERE user_id = {user_id}returning user_id")
                if not user_id:
                    return False
                return True
            except pgex.DuplicateColumnError as ex:
                raise exs.DatabaseException("Пользователь уже существует", ex)
