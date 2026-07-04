"""
database.py — SQLite veritabanı yönetimi
AI Destekli Akıllı Tarif Öneri Sistemi
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "tarifler.db"


def get_connection() -> sqlite3.Connection:
    """Veritabanı bağlantısını döndürür."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Veritabanı tablolarını oluşturur (yoksa)."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tarifler (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                kullanici       TEXT    NOT NULL,
                malzemeler      TEXT    NOT NULL,
                olusturulan_tarif TEXT  NOT NULL,
                tarih           TEXT    NOT NULL,
                favori          INTEGER DEFAULT 0
            )
        """)
        conn.commit()


def tarif_kaydet(kullanici: str, malzemeler: str, tarif_dict: dict) -> int:
    """Yeni bir tarifi veritabanına kaydeder; eklenen satırın id'sini döndürür."""
    tarif_json = json.dumps(tarif_dict, ensure_ascii=False)
    tarih = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO tarifler (kullanici, malzemeler, olusturulan_tarif, tarih, favori)
            VALUES (?, ?, ?, ?, 0)
            """,
            (kullanici, malzemeler, tarif_json, tarih),
        )
        conn.commit()
        return cur.lastrowid


def favori_guncelle(row_id: int, durum: int) -> None:
    """Favori durumunu günceller (0=normal, 1=favori)."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE tarifler SET favori = ? WHERE id = ?",
            (durum, row_id),
        )
        conn.commit()


def gecmisi_getir(kullanici: str) -> list[dict]:
    """Kullanıcının tüm tarif geçmişini tarih sırasıyla döndürür."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, kullanici, malzemeler, olusturulan_tarif, tarih, favori
            FROM tarifler
            WHERE kullanici = ?
            ORDER BY id DESC
            """,
            (kullanici,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def favorileri_getir(kullanici: str) -> list[dict]:
    """Kullanıcının favori tariflerini döndürür."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, kullanici, malzemeler, olusturulan_tarif, tarih, favori
            FROM tarifler
            WHERE kullanici = ? AND favori = 1
            ORDER BY id DESC
            """,
            (kullanici,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def tarif_sil(row_id: int) -> None:
    """Belirli bir tarifi veritabanından siler."""
    with get_connection() as conn:
        conn.execute("DELETE FROM tarifler WHERE id = ?", (row_id,))
        conn.commit()


def _row_to_dict(row: sqlite3.Row) -> dict:
    """sqlite3.Row nesnesini düz dict'e çevirir; JSON alanını ayrıştırır."""
    d = dict(row)
    try:
        d["tarif"] = json.loads(d["olusturulan_tarif"])
    except (json.JSONDecodeError, KeyError):
        d["tarif"] = {}
    return d
