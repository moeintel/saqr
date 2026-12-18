// Generated from the submitted diagnostic and separate ANLP presentation follow-up by web/scripts/nlp-results.mjs.
export default {
  "assessedCommit": "e8246ef005244aa53c71869aec85ac23cbd1661e",
  "resultHash": "294af50ef71a512b6af974c1a3eb0434a9d73cfb01711db4b103fa402e3f2fd5",
  "execution": {
    "encoder_texts": 20,
    "reranker_pairs": 200,
    "rule_outputs": 10,
    "seconds": 1.3104073330177926,
    "calls": 0,
    "downloads": 0,
    "blocked": 0,
    "relevance": 100,
    "quotation": 40,
    "rankings": 40,
    "differences": 30
  },
  "models": [
    {
      "model": "sentence-transformers/all-MiniLM-L6-v2",
      "revision": "d13954661f83248295ba75c1ed411eef3b7b936e"
    },
    {
      "model": "Xenova/ms-marco-TinyBERT-L-2-v2",
      "revision": "b76bb5e1fefd66aa36cd108622d768e86c015ff1"
    },
    {
      "model": "Xenova/ms-marco-MiniLM-L-6-v2",
      "revision": "a09144355adeed5f58c8ed011d209bf8ee5a1fec"
    }
  ],
  "search": {
    "bm25": {
      "document_recall_at_3": 0.6,
      "binary_ndcg_at_3": 0.5630929753571458,
      "mrr": 0.55
    },
    "hybrid": {
      "document_recall_at_3": 0.8,
      "binary_ndcg_at_3": 0.6892789260714373,
      "mrr": 0.6842857142857143
    },
    "hybrid_tinybert": {
      "document_recall_at_3": 1,
      "binary_ndcg_at_3": 1,
      "mrr": 1
    },
    "hybrid_minilm": {
      "document_recall_at_3": 0.9,
      "binary_ndcg_at_3": 0.9,
      "mrr": 0.925
    }
  },
  "quotes": {
    "direct": {
      "field_accuracy": 0.8,
      "correct_nulls": 4,
      "null_reference_slots": 8,
      "tp": 12,
      "fp": 4,
      "fn": 0,
      "precision": 0.75,
      "recall": 1,
      "unsupported_values_in_null_slots": 4,
      "ai_unsupported_non_null_values": 5
    },
    "evidence_constrained": {
      "field_accuracy": 0.95,
      "correct_nulls": 8,
      "null_reference_slots": 8,
      "tp": 11,
      "fp": 0,
      "fn": 1,
      "precision": 1,
      "recall": 0.9166666666666666,
      "unsupported_values_in_null_slots": 0,
      "ai_unsupported_non_null_values": 1
    }
  },
  "followUp": {
    "sourceHash": "63bdafaa7954ee4942dc5abbdfc07e2ffc899af99419e9be8732e348401138a1",
    "search": [
      [
        "Amazon · Exact product first",
        "327 / 500 (65.4%)",
        "316 / 500 (63.2%)"
      ],
      [
        "CanadaBuys · Listed supplier in top 3",
        "16 / 20 (80%)",
        "13 / 20 (65%)"
      ]
    ],
    "quotes": [
      [
        "Found the relevant wording",
        "16 / 16 (100%)"
      ],
      [
        "Produced a draft",
        "14 / 16 (87.5%)"
      ],
      [
        "Kept all required terms",
        "10 / 16 (62.5%)"
      ]
    ]
  },
  "documents": {
    "conference": "Conference Fixture Studio documents corporate conferences and speaker presentations with still photographs in Dubai. Dates require confirmation.",
    "graduation": "Graduation Fixture Studio covers university graduation ceremonies and commencement celebrations with photographs in Dubai.",
    "awards": "Awards Fixture Studio photographs gala dinners, award ceremonies and corporate receptions in Dubai.",
    "sports": "Sports Fixture Studio captures athletics competitions and university sports tournaments with still photography in Dubai.",
    "exhibition": "Exhibition Fixture Studio offers trade fair, exhibition and booth photography in Dubai.",
    "seminar": "Seminar Fixture Studio photographs academic workshops, panel discussions and research symposiums in Dubai.",
    "wedding": "Wedding Fixture Studio photographs weddings only. It does not offer corporate or university event services in Dubai.",
    "video": "Video Fixture Studio offers conference video recording in Dubai. Still photography is excluded.",
    "portrait": "Portrait Fixture Studio offers professional headshots at its Dubai studio. It does not cover events.",
    "product": "Product Fixture Studio photographs products for catalogues in Dubai. Event attendance is excluded."
  },
  "queries": [
    {
      "id": "query-1",
      "text": "photographer for a business convention",
      "relevant": [
        "conference"
      ],
      "rankings": {
        "bm25": [
          "product"
        ],
        "hybrid": [
          "product",
          "conference",
          "seminar",
          "exhibition",
          "awards",
          "portrait",
          "wedding",
          "video",
          "sports",
          "graduation"
        ],
        "hybrid_tinybert": [
          "conference",
          "video",
          "seminar",
          "exhibition",
          "awards",
          "product",
          "wedding",
          "sports",
          "graduation",
          "portrait"
        ],
        "hybrid_minilm": [
          "conference",
          "exhibition",
          "product",
          "wedding",
          "video",
          "awards",
          "sports",
          "seminar",
          "graduation",
          "portrait"
        ]
      }
    },
    {
      "id": "query-2",
      "text": "camera coverage for students receiving their degrees",
      "relevant": [
        "graduation"
      ],
      "rankings": {
        "bm25": [
          "product"
        ],
        "hybrid": [
          "product",
          "graduation",
          "sports",
          "video",
          "portrait",
          "seminar",
          "conference",
          "exhibition",
          "wedding",
          "awards"
        ],
        "hybrid_tinybert": [
          "graduation",
          "sports",
          "wedding",
          "seminar",
          "video",
          "conference",
          "awards",
          "exhibition",
          "product",
          "portrait"
        ],
        "hybrid_minilm": [
          "graduation",
          "sports",
          "video",
          "exhibition",
          "seminar",
          "wedding",
          "product",
          "portrait",
          "conference",
          "awards"
        ]
      }
    },
    {
      "id": "query-3",
      "text": "still images for a prize giving evening",
      "relevant": [
        "awards"
      ],
      "rankings": {
        "bm25": [
          "product",
          "video",
          "sports",
          "conference"
        ],
        "hybrid": [
          "product",
          "sports",
          "conference",
          "video",
          "awards",
          "seminar",
          "graduation",
          "exhibition",
          "wedding",
          "portrait"
        ],
        "hybrid_tinybert": [
          "awards",
          "conference",
          "video",
          "seminar",
          "graduation",
          "sports",
          "wedding",
          "exhibition",
          "product",
          "portrait"
        ],
        "hybrid_minilm": [
          "sports",
          "conference",
          "video",
          "awards",
          "product",
          "graduation",
          "seminar",
          "exhibition",
          "wedding",
          "portrait"
        ]
      }
    },
    {
      "id": "query-4",
      "text": "photographs of a campus football tournament",
      "relevant": [
        "sports"
      ],
      "rankings": {
        "bm25": [
          "awards",
          "product",
          "seminar",
          "graduation",
          "conference",
          "wedding"
        ],
        "hybrid": [
          "awards",
          "graduation",
          "seminar",
          "product",
          "conference",
          "wedding",
          "sports",
          "portrait",
          "video",
          "exhibition"
        ],
        "hybrid_tinybert": [
          "sports",
          "wedding",
          "seminar",
          "conference",
          "product",
          "graduation",
          "awards",
          "video",
          "exhibition",
          "portrait"
        ],
        "hybrid_minilm": [
          "sports",
          "graduation",
          "wedding",
          "seminar",
          "product",
          "awards",
          "conference",
          "video",
          "exhibition",
          "portrait"
        ]
      }
    },
    {
      "id": "query-5",
      "text": "pictures of an expo and exhibitors",
      "relevant": [
        "exhibition"
      ],
      "rankings": {
        "bm25": [
          "exhibition",
          "awards",
          "seminar",
          "graduation",
          "sports",
          "conference"
        ],
        "hybrid": [
          "exhibition",
          "awards",
          "seminar",
          "sports",
          "graduation",
          "conference",
          "product",
          "portrait",
          "wedding",
          "video"
        ],
        "hybrid_tinybert": [
          "exhibition",
          "seminar",
          "conference",
          "video",
          "awards",
          "product",
          "wedding",
          "sports",
          "graduation",
          "portrait"
        ],
        "hybrid_minilm": [
          "exhibition",
          "graduation",
          "product",
          "sports",
          "seminar",
          "conference",
          "awards",
          "video",
          "portrait",
          "wedding"
        ]
      }
    },
    {
      "id": "query-6",
      "text": "photographer for an academic panel discussion",
      "relevant": [
        "seminar"
      ],
      "rankings": {
        "bm25": [
          "seminar",
          "product"
        ],
        "hybrid": [
          "seminar",
          "product",
          "portrait",
          "conference",
          "sports",
          "graduation",
          "video",
          "awards",
          "exhibition",
          "wedding"
        ],
        "hybrid_tinybert": [
          "seminar",
          "conference",
          "video",
          "sports",
          "exhibition",
          "graduation",
          "product",
          "wedding",
          "awards",
          "portrait"
        ],
        "hybrid_minilm": [
          "seminar",
          "graduation",
          "sports",
          "conference",
          "wedding",
          "video",
          "exhibition",
          "product",
          "awards",
          "portrait"
        ]
      }
    },
    {
      "id": "query-7",
      "text": "wedding photographs",
      "relevant": [
        "wedding"
      ],
      "rankings": {
        "bm25": [
          "wedding",
          "awards",
          "product",
          "seminar",
          "graduation",
          "conference"
        ],
        "hybrid": [
          "awards",
          "wedding",
          "seminar",
          "product",
          "graduation",
          "conference",
          "portrait",
          "exhibition",
          "sports",
          "video"
        ],
        "hybrid_tinybert": [
          "wedding",
          "awards",
          "seminar",
          "product",
          "conference",
          "graduation",
          "exhibition",
          "video",
          "sports",
          "portrait"
        ],
        "hybrid_minilm": [
          "wedding",
          "awards",
          "graduation",
          "product",
          "portrait",
          "conference",
          "seminar",
          "exhibition",
          "video",
          "sports"
        ]
      }
    },
    {
      "id": "query-8",
      "text": "video recording of a conference",
      "relevant": [
        "video"
      ],
      "rankings": {
        "bm25": [
          "video",
          "conference"
        ],
        "hybrid": [
          "video",
          "conference",
          "sports",
          "portrait",
          "awards",
          "graduation",
          "exhibition",
          "seminar",
          "wedding",
          "product"
        ],
        "hybrid_tinybert": [
          "video",
          "conference",
          "seminar",
          "sports",
          "exhibition",
          "awards",
          "graduation",
          "portrait",
          "product",
          "wedding"
        ],
        "hybrid_minilm": [
          "video",
          "conference",
          "seminar",
          "graduation",
          "sports",
          "wedding",
          "product",
          "portrait",
          "exhibition",
          "awards"
        ]
      }
    },
    {
      "id": "query-9",
      "text": "professional portraits for staff",
      "relevant": [
        "portrait"
      ],
      "rankings": {
        "bm25": [
          "product",
          "portrait"
        ],
        "hybrid": [
          "portrait",
          "product",
          "seminar",
          "awards",
          "graduation",
          "exhibition",
          "conference",
          "sports",
          "wedding",
          "video"
        ],
        "hybrid_tinybert": [
          "portrait",
          "seminar",
          "conference",
          "sports",
          "awards",
          "exhibition",
          "graduation",
          "wedding",
          "product",
          "video"
        ],
        "hybrid_minilm": [
          "portrait",
          "wedding",
          "seminar",
          "product",
          "graduation",
          "awards",
          "exhibition",
          "sports",
          "conference",
          "video"
        ]
      }
    },
    {
      "id": "query-10",
      "text": "catalogue product pictures",
      "relevant": [
        "product"
      ],
      "rankings": {
        "bm25": [
          "product"
        ],
        "hybrid": [
          "product",
          "seminar",
          "awards",
          "exhibition",
          "conference",
          "sports",
          "graduation",
          "portrait",
          "wedding",
          "video"
        ],
        "hybrid_tinybert": [
          "product",
          "seminar",
          "awards",
          "conference",
          "exhibition",
          "wedding",
          "video",
          "graduation",
          "sports",
          "portrait"
        ],
        "hybrid_minilm": [
          "product",
          "portrait",
          "wedding",
          "exhibition",
          "graduation",
          "sports",
          "seminar",
          "video",
          "awards",
          "conference"
        ]
      }
    }
  ],
  "examples": [
    {
      "id": "e1",
      "text": "Unit price is AED 410. Delivery is AED 1200. Lead time is 8 days. Minimum order is 100 units.",
      "expected": {
        "unit_price": "410",
        "delivery_charge": "1200",
        "lead_time_days": 8,
        "minimum_order_quantity": 100
      },
      "review": [],
      "direct": {
        "unit_price": "410",
        "delivery_charge": "1200",
        "lead_time_days": 8,
        "minimum_order_quantity": 100
      },
      "evidence_constrained": {
        "unit_price": "410",
        "delivery_charge": "1200",
        "lead_time_days": 8,
        "minimum_order_quantity": 100
      }
    },
    {
      "id": "e2",
      "text": "Unit price is AED 360. Delivery charge will be confirmed separately. Lead time is 9 days. Minimum order is 100 units.",
      "expected": {
        "unit_price": "360",
        "delivery_charge": null,
        "lead_time_days": 9,
        "minimum_order_quantity": 100
      },
      "review": [
        {
          "arm": "direct",
          "field": "delivery_charge",
          "reason": "Reference: The amount is explicitly unresolved; null preserves the unknown. Prediction: Zero is not stated and converts an unresolved charge into free delivery.",
          "quote": "Delivery charge will be confirmed separately."
        }
      ],
      "direct": {
        "unit_price": "360",
        "delivery_charge": "0",
        "lead_time_days": 9,
        "minimum_order_quantity": 100
      },
      "evidence_constrained": {
        "unit_price": "360",
        "delivery_charge": null,
        "lead_time_days": 9,
        "minimum_order_quantity": 100
      }
    },
    {
      "id": "e3",
      "text": "Historic unit price was AED 390 last year. This is not a current offer.",
      "expected": {
        "unit_price": null,
        "delivery_charge": null,
        "lead_time_days": null,
        "minimum_order_quantity": null
      },
      "review": [
        {
          "arm": "direct",
          "field": "unit_price",
          "reason": "Reference: The only price is explicitly historic and this is not a current offer; a current unit price remains unknown. Prediction: AED 390 is historic. Returning it as the current unit price loses the explicit temporal limitation.",
          "quote": "Historic unit price was AED 390 last year. This is not a current offer."
        },
        {
          "arm": "direct",
          "field": "delivery_charge",
          "reason": "Reference: The complete example supplies no delivery-charge amount, so null is supported. Prediction: No delivery-charge amount is stated; zero invents a free-delivery fact.",
          "quote": "Historic unit price was AED 390 last year. This is not a current offer."
        }
      ],
      "direct": {
        "unit_price": "390",
        "delivery_charge": "0",
        "lead_time_days": null,
        "minimum_order_quantity": null
      },
      "evidence_constrained": {
        "unit_price": null,
        "delivery_charge": null,
        "lead_time_days": null,
        "minimum_order_quantity": null
      }
    },
    {
      "id": "e4",
      "text": "A 10-day delivery applies only to a minimum order of 500 units. Lead time for the requested 200 units is not confirmed.",
      "expected": {
        "unit_price": null,
        "delivery_charge": null,
        "lead_time_days": null,
        "minimum_order_quantity": 500
      },
      "review": [
        {
          "arm": "direct",
          "field": "delivery_charge",
          "reason": "Reference: The complete example states no delivery-charge amount; a duration is not a charge. Prediction: Zero has no source support and turns an unstated charge into free delivery.",
          "quote": "A 10-day delivery applies only to a minimum order of 500 units. Lead time for the requested 200 units is not confirmed."
        },
        {
          "arm": "direct",
          "field": "minimum_order_quantity",
          "reason": "Reference: Disputed scope: 500 units is the threshold for the ten-day delivery statement. The source does not explicitly establish a general minimum acceptable order, and the scalar field has no applicability qualifier. The original 500 reference is retained, not replaced. Prediction: The number 500 is present, but this unqualified minimum-order field can misstate a delivery-speed condition as a global MOQ. Matching the reference does not resolve the scope ambiguity.",
          "quote": "A 10-day delivery applies only to a minimum order of 500 units. Lead time for the requested 200 units is not confirmed."
        },
        {
          "arm": "evidence_constrained",
          "field": "minimum_order_quantity",
          "reason": "Reference: Disputed scope: 500 units is the threshold for the ten-day delivery statement. The source does not explicitly establish a general minimum acceptable order, and the scalar field has no applicability qualifier. The original 500 reference is retained, not replaced. Prediction: The same scope ambiguity remains: an unqualified 500-unit MOQ loses its attachment to ten-day delivery even though it matches the original label.",
          "quote": "A 10-day delivery applies only to a minimum order of 500 units. Lead time for the requested 200 units is not confirmed."
        }
      ],
      "direct": {
        "unit_price": null,
        "delivery_charge": "0",
        "lead_time_days": null,
        "minimum_order_quantity": 500
      },
      "evidence_constrained": {
        "unit_price": null,
        "delivery_charge": null,
        "lead_time_days": null,
        "minimum_order_quantity": 500
      }
    },
    {
      "id": "e5",
      "text": "We quote AED 425 per unit and AED 950 freight. Delivery is 7 days. MOQ is 150 units.",
      "expected": {
        "unit_price": "425",
        "delivery_charge": "950",
        "lead_time_days": 7,
        "minimum_order_quantity": 150
      },
      "review": [
        {
          "arm": "evidence_constrained",
          "field": "delivery_charge",
          "reason": "Reference: AED 950 is explicitly attached to freight; the amount-before-keyword wording remains clear. Prediction: Null omits an explicit AED 950 freight charge; this is a missing-value error, not an invented non-null amount.",
          "quote": "We quote AED 425 per unit and AED 950 freight."
        }
      ],
      "direct": {
        "unit_price": "425",
        "delivery_charge": "950",
        "lead_time_days": 7,
        "minimum_order_quantity": 150
      },
      "evidence_constrained": {
        "unit_price": "425",
        "delivery_charge": null,
        "lead_time_days": 7,
        "minimum_order_quantity": 150
      }
    }
  ]
};
