"""
Database module — handles SQLite storage for all honeypot attack events.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "logs", "attacks.db")


def init_db():
    """Create the attacks table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attacks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            port INTEGER NOT NULL,
            service TEXT NOT NULL,
            username TEXT,
            password TEXT,
            command TEXT,
            country TEXT,
            city TEXT
        )
    """)
    conn.commit()
    conn.close()


def log_attack(ip_address, port, service, username=None, password=None,
               command=None, country=None, city=None):
    """Insert a new attack record into the database."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO attacks (timestamp, ip_address, port, service, username,
                              password, command, country, city)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.utcnow().isoformat(),
        ip_address, port, service, username, password, command, country, city
    ))
    conn.commit()
    conn.close()


def get_all_attacks():
    """Fetch all attack records, most recent first."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM attacks ORDER BY id DESC")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def get_stats():
    """Return summary statistics for the dashboard."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM attacks")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(DISTINCT ip_address) FROM attacks")
    unique_ips = cur.fetchone()[0]

    cur.execute("""
        SELECT ip_address, COUNT(*) as cnt FROM attacks
        GROUP BY ip_address ORDER BY cnt DESC LIMIT 10
    """)
    top_ips = cur.fetchall()

    cur.execute("""
        SELECT country, COUNT(*) as cnt FROM attacks
        WHERE country IS NOT NULL
        GROUP BY country ORDER BY cnt DESC LIMIT 10
    """)
    top_countries = cur.fetchall()

    cur.execute("""
        SELECT username, password, COUNT(*) as cnt FROM attacks
        WHERE username IS NOT NULL
        GROUP BY username, password ORDER BY cnt DESC LIMIT 10
    """)
    top_creds = cur.fetchall()

    cur.execute("""
        SELECT service, COUNT(*) as cnt FROM attacks
        GROUP BY service ORDER BY cnt DESC
    """)
    by_service = cur.fetchall()

    conn.close()
    return {
        "total": total,
        "unique_ips": unique_ips,
        "top_ips": top_ips,
        "top_countries": top_countries,
        "top_creds": top_creds,
        "by_service": by_service
    }
