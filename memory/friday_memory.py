import os
import sqlite3
import sys
from datetime import datetime

try:
    import chromadb
except Exception:
    chromadb = None

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from friday_paths import MEMORY_DIR, VECTOR_DB_PATH

VECTOR = str(VECTOR_DB_PATH)
EPISODIC = str(MEMORY_DIR / "episodic" / "friday.db")


class FridayMemory:
    def __init__(self):
        print("Loading memory system...")
        self.chroma = None
        self.collection = None
        self.embedder = None

        try:
            if chromadb is None or SentenceTransformer is None:
                raise ImportError("vector memory dependencies unavailable")
            self.chroma = chromadb.PersistentClient(path=VECTOR)
            self.collection = self.chroma.get_or_create_collection(
                name="friday_memory",
                metadata={"hnsw:space": "cosine"},
            )
            self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as error:
            print(f"Vector memory offline: {error}")

        self._init_sqlite()

        print("Memory system ready.")

    def _init_sqlite(self):
        conn = sqlite3.connect(EPISODIC)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS episodes (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                role      TEXT,
                message   TEXT,
                summary   TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS facts (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                fact      TEXT,
                category  TEXT
            )
            """
        )
        conn.commit()
        conn.close()

    def save_conversation(self, user_msg, friday_msg):
        timestamp = datetime.now().isoformat()
        turn_id = f"turn_{timestamp}"
        combined = f"User: {user_msg}\nFriday: {friday_msg}"

        if self.collection is not None and self.embedder is not None:
            embedding = self.embedder.encode(combined).tolist()
            self.collection.add(
                ids=[turn_id],
                embeddings=[embedding],
                documents=[combined],
                metadatas=[{"timestamp": timestamp, "type": "conversation"}],
            )

        conn = sqlite3.connect(EPISODIC)
        conn.execute(
            "INSERT INTO episodes (timestamp, role, message, summary) VALUES (?,?,?,?)",
            (timestamp, "user", user_msg, ""),
        )
        conn.execute(
            "INSERT INTO episodes (timestamp, role, message, summary) VALUES (?,?,?,?)",
            (timestamp, "friday", friday_msg, ""),
        )
        conn.commit()
        conn.close()

    def save_fact(self, fact, category="general"):
        timestamp = datetime.now().isoformat()
        if self.collection is not None and self.embedder is not None:
            embedding = self.embedder.encode(fact).tolist()
            fact_id = f"fact_{timestamp}"
            self.collection.add(
                ids=[fact_id],
                embeddings=[embedding],
                documents=[fact],
                metadatas=[{"timestamp": timestamp, "type": "fact", "category": category}],
            )

        conn = sqlite3.connect(EPISODIC)
        conn.execute(
            "INSERT INTO facts (timestamp, fact, category) VALUES (?,?,?)",
            (timestamp, fact, category),
        )
        conn.commit()
        conn.close()

    def recall(self, query, n=5):
        if self.collection is None or self.embedder is None or self.collection.count() == 0:
            return ""

        embedding = self.embedder.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=min(n, self.collection.count()),
        )

        if not results["documents"][0]:
            return ""

        return "\n---\n".join(results["documents"][0])

    def get_recent(self, limit=10):
        conn = sqlite3.connect(EPISODIC)
        rows = conn.execute(
            "SELECT timestamp, role, message FROM episodes ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        conn.close()

        if not rows:
            return "No previous conversations."

        rows.reverse()
        history = ""
        for ts, role, msg in rows:
            time_str = ts[:16].replace("T", " ")
            label = "You" if role == "user" else "Friday"
            history += f"[{time_str}] {label}: {msg[:100]}\n"
        return history

    def get_all_facts(self):
        conn = sqlite3.connect(EPISODIC)
        rows = conn.execute("SELECT fact, category FROM facts").fetchall()
        conn.close()
        return rows

    def memory_stats(self):
        total_vectors = self.collection.count() if self.collection is not None else 0
        conn = sqlite3.connect(EPISODIC)
        turns = conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
        facts = conn.execute("SELECT COUNT(*) FROM facts").fetchone()[0]
        conn.close()
        return {
            "total_vectors": total_vectors,
            "conversation_turns": turns,
            "saved_facts": facts,
        }
