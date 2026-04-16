from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import Any

import psycopg2
from psycopg2.extras import Json

from .schemas import PerevalIn
from .settings import settings


class DatabaseConnectionError(RuntimeError):
    pass


class DatabaseInsertError(RuntimeError):
    pass


@dataclass
class Database:
    host: str = settings.db_host
    port: int = settings.db_port
    user: str = settings.db_login
    password: str = settings.db_pass
    dbname: str = settings.db_name

    def get_connection(self):
        try:
            return psycopg2.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                dbname=self.dbname,
            )
        except psycopg2.Error as exc:
            raise DatabaseConnectionError("Ошибка подключения к базе данных") from exc


class PerevalRepository:
    def __init__(self, database: Database):
        self.database = database

    def add_pereval(self, payload: PerevalIn) -> int:
        data = payload.model_dump(mode="json")

        with self.database.get_connection() as connection:
            with connection.cursor() as cursor:
                try:
                    user_id = self._upsert_user(cursor, data["user"])
                    coords_id = self._insert_coords(cursor, data["coords"])
                    pereval_id = self._insert_pereval(cursor, data, user_id, coords_id)
                    self._insert_level(cursor, pereval_id, data["level"])
                    self._insert_images(cursor, pereval_id, data["images"])
                    return pereval_id
                except psycopg2.Error as exc:
                    connection.rollback()
                    raise DatabaseInsertError("Ошибка при сохранении данных") from exc

    @staticmethod
    def _upsert_user(cursor, user: dict[str, Any]) -> int:
        cursor.execute(
            """
            INSERT INTO users (email, fam, name, otc, phone)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (email)
            DO UPDATE SET
                fam = EXCLUDED.fam,
                name = EXCLUDED.name,
                otc = EXCLUDED.otc,
                phone = EXCLUDED.phone
            RETURNING id;
            """,
            (user["email"], user["fam"], user["name"], user["otc"], user["phone"]),
        )
        return cursor.fetchone()[0]

    @staticmethod
    def _insert_coords(cursor, coords: dict[str, Any]) -> int:
        cursor.execute(
            """
            INSERT INTO coords (latitude, longitude, height)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (coords["latitude"], coords["longitude"], coords["height"]),
        )
        return cursor.fetchone()[0]

    @staticmethod
    def _insert_pereval(
        cursor,
        payload: dict[str, Any],
        user_id: int,
        coords_id: int,
    ) -> int:
        raw_payload = json.loads(json.dumps(payload, ensure_ascii=False))
        cursor.execute(
            """
            INSERT INTO pereval_added (
                beauty_title,
                title,
                other_titles,
                connect,
                add_time,
                user_id,
                coords_id,
                status,
                raw_data
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'new', %s)
            RETURNING id;
            """,
            (
                payload["beauty_title"],
                payload["title"],
                payload["other_titles"],
                payload["connect"],
                payload["add_time"],
                user_id,
                coords_id,
                Json(raw_payload),
            ),
        )
        return cursor.fetchone()[0]

    @staticmethod
    def _insert_level(cursor, pereval_id: int, level: dict[str, Any]) -> None:
        cursor.execute(
            """
            INSERT INTO pereval_levels (pereval_id, winter, summer, autumn, spring)
            VALUES (%s, %s, %s, %s, %s);
            """,
            (
                pereval_id,
                level["winter"],
                level["summer"],
                level["autumn"],
                level["spring"],
            ),
        )

    def _insert_images(self, cursor, pereval_id: int, images: list[dict[str, Any]]) -> None:
        for image in images:
            binary_data = self._decode_image(image["data"])
            cursor.execute(
                """
                INSERT INTO pereval_images (pereval_id, title, img)
                VALUES (%s, %s, %s);
                """,
                (pereval_id, image["title"], psycopg2.Binary(binary_data)),
            )

    @staticmethod
    def _decode_image(data: str) -> bytes:
        prepared = data
        if "," in data and data.startswith("data:"):
            prepared = data.split(",", 1)[1]

        try:
            return base64.b64decode(prepared)
        except Exception as exc:
            raise DatabaseInsertError("Некорректные данные изображения") from exc
