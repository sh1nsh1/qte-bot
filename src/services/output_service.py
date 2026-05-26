import csv
import io
from logging import Logger

import asyncpg
from aiogram.utils.formatting import Pre, Text
from tabulate import tabulate


class OutputService:
    def __init__(self, logger: Logger):
        self.logger = logger

    def as_text(self, records: list[asyncpg.Record]):
        if not records:
            return "No records found."

        data = [dict(record) for record in records]

        # Just pass the headers as a list without the headers parameter
        # or explicitly pass them as the second argument
        table = tabulate(
            data,
            headers="keys",  # This tells tabulate to use dict keys as headers
            tablefmt="github",
            numalign="right",
            stralign="left",
        )
        return Text(Pre(table))

    def as_csv(self, records: list[asyncpg.Record]) -> bytes:
        data = [dict(record) for record in records]

        output = io.StringIO()

        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

        return output.getvalue().encode("utf-8")
