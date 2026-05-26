from dataclasses import dataclass


@dataclass
class User:
    user_id: int
    username: str
    phone_number: int


@dataclass
class ConnectionInfo:
    drivername: str
    user: str
    password: str
    host: str
    port: int
    dbname: str
