import json
import os
import numpy as np

os.environ["HF_HUB_TIMEOUT"] = "60"   # set timeout for hugging face
os.environ["HF_HUB_OFFLINE"] = "1"   # Hard offline mode -> never go online, use cache only

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SemanticMemory:
    def __init__(
        self,
        memory_file="memory_store.json",
        model_name="all-MiniLM-L6-v2",
        similarity_threshold=0.99
    ):
        self.memory_file = memory_file
        self.similarity_threshold = similarity_threshold
        self.model = SentenceTransformer(
            model_name,
            device="cpu"
        )

        if not os.path.exists(self.memory_file):
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump([], f)

    # -------------------------
    # Internal helpers
    # -------------------------
    def _load_memory(self):
        if not os.path.exists(self.memory_file):
            return []

        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return []
                return json.loads(content)
        except json.JSONDecodeError:
            print("Corrupted memory file detected. Resetting memory.")
            return []

    def _save_memory(self, memory):
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=2)

    def _embed(self, text: str):
        return self.model.encode(text)

    def _is_duplicate(self, embedding, memory):
        for item in memory:
            sim = cosine_similarity(
                [embedding],
                [np.array(item["embedding"])]
            )[0][0]

            if sim >= self.similarity_threshold:
                return True
        return False

    # -------------------------
    # Public API
    # -------------------------
    def store(self, text: str):
        memory = self._load_memory()
        embedding = self._embed(text)

        if self._is_duplicate(embedding, memory):
            print("Duplicate memory detected. Skipping...")
            return

        memory.append({
            "text": text,
            "embedding": embedding.tolist()
        })

        self._save_memory(memory)
        print("Memory stored successfully.")

    def retrieve(self, query: str, top_k: int = 1):
        memory = self._load_memory()
        if not memory:
            return []

        query_embedding = self._embed(query)
        scored = []

        for item in memory:
            sim = cosine_similarity(
                [query_embedding],
                [np.array(item["embedding"])]
            )[0][0]
            scored.append((sim, item["text"]))

        scored.sort(reverse=True, key=lambda x: x[0])
        return scored[:top_k]
