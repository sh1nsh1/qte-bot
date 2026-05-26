import asyncio
import os
from logging import Logger

import asyncpg
from dependency_injector.providers import Factory
from dependency_injector.wiring import Provider, inject

from containers import Container
from environment import env
from exceptions import AppException
from models import ConnectionInfo

dsn_template = "{drivername}://{user}:{password}@{host}:{port}/{db}"
qte_dsn = dsn_template.format(**env.postgres.model_dump())
demo_dsn = dsn_template.format(
    drivername=env.postgres.drivername,
    user=env.postgres.user,
    password=env.postgres.password,
    host=env.postgres.host,
    port=env.postgres.port,
    db="demo",
)


@inject
async def connection_pool(
    dsn: str,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Создать пул соединений к базе данных по указанному dsn.
    """
    logger = logger_provider(name=f"[{__name__}] connection_pool")
    if not dsn:
        dsn = qte_dsn
    async with asyncpg.create_pool(dsn) as pool:
        logger.info("create_pool")
        yield pool
        logger.info("destroy pool")


@inject
async def check_databases(logger_provider: Factory[Logger] = Provider[Container.logger]):
    """
    Проверить доступность баз данных и вывести их список.
    """
    logger = logger_provider(name=f"[{__name__}] check_databases", level=10)
    print(logger.level)
    try:
        conn = await asyncpg.connect(qte_dsn)
        records = await conn.fetch("SELECT datname FROM pg_database WHERE datistemplate = false;")
        databases = [record["datname"] for record in records]
        logger.debug(", ".join(databases))
        # logger.info(await get_ddl(qte_dsn))
    except asyncpg.PostgresError as e:
        logger.exception(e)
    finally:
        await conn.close()


@inject
def parse_dsn(dsn: str, logger_provider: Factory[Logger] = Provider[Container.logger]) -> ConnectionInfo:
    logger = logger_provider(name=f"[{__name__}] parse_dsn", level=10)
    # "drivername://user:password@host:port/db"
    try:
        drivername, rest = dsn.split("://")  # drivername   user:password@host:port/db"
        rest, dbname = rest.split("/")  # user:password@host:port   db
        user, rest, port = rest.split(":")  # user   password@host   port
        password, host = rest.split("@")  # password host
        return ConnectionInfo(
            drivername=drivername, user=user, password=password, host=host, port=int(port), dbname=dbname
        )
    except Exception:
        logger.warning(f"Can't parse dsn {dsn}")
        raise AppException(f"Can't parse dsn {dsn}")


@inject
async def get_ddl(dsn_string: str, logger_provider: Factory[Logger] = Provider[Container.logger]) -> str:
    logger = logger_provider(name=f"[{__name__}] get_ddl")
    pg = parse_dsn(dsn_string)
    command = [
        "pg_dump",
        "--host",
        pg.host,
        "--port",
        str(pg.port),
        "--username",
        pg.user,
        "--dbname",
        pg.dbname,
        "--format",
        "plain",
        "--schema-only",
        "--no-comments",
        "--no-owner",
        "--no-privileges",
        "--no-tablespaces",
    ]

    env = os.environ.copy()
    env["PGPASSWORD"] = pg.password

    # Создаем процесс асинхронно
    process = await asyncio.create_subprocess_exec(
        *command, env=env, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )

    # Ждем завершения, но не блокируем event loop
    stdout, stderr = await process.communicate()
    data = stdout.decode()
    logger.debug(data)
    if process.returncode == 0:
        return data
    else:
        raise Exception(f"pg_dump failed: {stderr.decode()}")
