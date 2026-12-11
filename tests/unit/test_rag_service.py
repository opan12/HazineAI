from backend.app.application.services.rag_service import RagService


class FakeEmbeddingService:
    def embed_query(self, text: str) -> list[float]:
        return [1.0]


class FakeVectorStore:
    def search(self, query_embedding, *, top_k, where):
        return [
            {
                "content": "TXN-1",
                "metadata": {
                    "transaction_id": "TXN-1",
                    "subcategory": "Customer Collections",
                    "cash_inflow": "100",
                    "cash_outflow": "10",
                },
                "distance": 0.1,
            },
            {
                "content": "TXN-1 duplicate",
                "metadata": {
                    "transaction_id": "TXN-1",
                    "subcategory": "Customer Collections",
                    "cash_inflow": "100",
                    "cash_outflow": "10",
                },
                "distance": 0.2,
            },
            {
                "content": "TXN-2",
                "metadata": {
                    "transaction_id": "TXN-2",
                    "subcategory": "Customer Collections",
                    "cash_inflow": "50",
                    "cash_outflow": "0",
                },
                "distance": 0.3,
            },
        ]


def test_rag_deduplicates_transactions_and_calculates_summary():
    service = RagService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(),
    )

    results = service.retrieve("müşteri tahsilat", top_k=5)
    answer = service.answer_for("müşteri tahsilat", results)

    assert len(results) == 2
    assert answer is not None
    assert "2 benzersiz" in answer
    assert "150.00" in answer
    assert "140.00" in answer
