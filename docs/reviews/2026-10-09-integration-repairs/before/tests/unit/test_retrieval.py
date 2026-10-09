from saqr.language.retrieval.baselines import rank


def test_hybrid_retrieval_connects_freight_with_delivery_fee() -> None:
    documents = [
        {"id": "freight", "text": "Freight is AED 1,200."},
        {"id": "other", "text": "The chair fabric is blue."},
    ]
    assert rank("delivery fee", documents, "hybrid")[0]["id"] == "freight"
