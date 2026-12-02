
VARIANTS = {
    "A": {
        "name": "Small Chunk + Vector Only",
        "chunk_size": 256,
        "chunk_overlap": 40,
        "retrieval_type": "vector",
        "top_k": 5,
        "reranker": False
    },
    "B": {
        "name": "Large Chunk + Hybrid Search",
        "chunk_size": 512,
        "chunk_overlap": 80,
        "retrieval_type": "hybrid",
        "top_k": 5,
        "reranker": False
    },
    "C": {
        "name": "Large Chunk + Hybrid + Reranker",
        "chunk_size": 512,
        "chunk_overlap": 80,
        "retrieval_type": "hybrid",
        "top_k": 5,
        "reranker": True
    }
}