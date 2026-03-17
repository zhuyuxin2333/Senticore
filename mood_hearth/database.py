import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any

class DatabaseManager:
    def __init__(self, db_path: str = "mood_hearth.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize the SQLite database and create tables if they don't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    score REAL NOT NULL,
                    keywords TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    date_str TEXT NOT NULL
                )
            ''')
            conn.commit()

    def add_entry(self, content: str, score: float, keywords: List[str]) -> int:
        """Add a new diary entry with its emotion score and keywords."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            date_str = datetime.now().strftime("%Y-%m-%d")
            keywords_str = ",".join(keywords)
            cursor.execute('''
                INSERT INTO entries (content, score, keywords, date_str)
                VALUES (?, ?, ?, ?)
            ''', (content, score, keywords_str, date_str))
            conn.commit()
            return cursor.lastrowid

    def get_entries_by_date(self, date_str: str) -> List[Dict[str, Any]]:
        """Retrieve all entries for a specific date (YYYY-MM-DD)."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, content, score, keywords, created_at
                FROM entries
                WHERE date_str = ?
                ORDER BY created_at DESC
            ''', (date_str,))
            rows = cursor.fetchall()
            
            result = []
            for row in rows:
                result.append({
                    "id": row[0],
                    "content": row[1],
                    "score": row[2],
                    "keywords": row[3].split(",") if row[3] else [],
                    "created_at": row[4]
                })
            return result
    
    def get_all_dates_with_entries(self) -> List[str]:
        """Get a list of dates that have entries."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT date_str
                FROM entries
                ORDER BY date_str DESC
            ''')
            return [row[0] for row in cursor.fetchall()]

    def get_daily_average_scores(self) -> Dict[str, float]:
        """Get the average emotion score for each day."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT date_str, AVG(score)
                FROM entries
                GROUP BY date_str
            ''')
            return {row[0]: row[1] for row in cursor.fetchall()}
