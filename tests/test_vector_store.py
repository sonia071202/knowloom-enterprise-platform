import sys
from pathlib import Path

import numpy as np

PROJECT_PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "insight_scope"
sys.path.insert(0, str(PROJECT_PACKAGE_ROOT))

from insight_scope.models.embeddings.vector_store import VectorStore


def test_faiss_store_add_search_and_reset(tmp_path):
    store = VectorStore(index_dir=str(tmp_path))

    assert store.has_documents() is False

    chunks = [
        {"text": "The annual revenue was 12 million.", "metadata": {"title": "annual-report.pdf", "page": 2}},
        {"text": "The office is located in Pune.", "metadata": {"title": "company-profile.pdf", "page": 1}},
    ]
    vectors = np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype="float32")

    store.add_documents(chunks, vectors)

    assert store.has_documents() is True
    assert len(store.metadata["documents"]) == 2

    results = store.similarity_search(np.asarray([1.0, 0.0], dtype="float32"), k=1)
    assert len(results) == 1
    assert results[0]["text"] == "The annual revenue was 12 million."
    assert results[0]["metadata"]["page"] == 2

    reloaded = VectorStore(index_dir=str(tmp_path))
    assert reloaded.has_documents() is True
    assert len(reloaded.similarity_search(np.asarray([0.0, 1.0]), k=1)) == 1

    reloaded.reset()
    assert reloaded.has_documents() is False
