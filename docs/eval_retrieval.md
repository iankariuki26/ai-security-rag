# Retrieval evaluation

- corpus: ATLAS 2026.10; chunk config `struct-v1`
- questions: 26 own, 10 partner
- recall@k: share of a question's labeled documents found in the top-k chunks; hit@k: at least one found; MRR@10: mean of 1/rank of the first chunk from a labeled document (0 if none in the top 10). Several chunks from one document count once.
- produced by `python -m rag.evaluate retrieval`; do not edit by hand

## Own questions (n=26)

| configuration | recall@1 | recall@3 | recall@5 | recall@10 | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 |
|---|---|---|---|---|---|---|---|---|---|
| minilm / hnsw | 0.686 | 0.724 | 0.776 | 0.885 | 0.731 | 0.769 | 0.808 | 0.885 | 0.772 |
| minilm / exact | 0.686 | 0.724 | 0.776 | 0.885 | 0.731 | 0.769 | 0.808 | 0.885 | 0.772 |
| bge / hnsw | 0.788 | 0.840 | 0.853 | 0.962 | 0.808 | 0.885 | 0.885 | 0.962 | 0.858 |
| bge / exact | 0.788 | 0.840 | 0.853 | 0.962 | 0.808 | 0.885 | 0.885 | 0.962 | 0.858 |

## Partner questions (held out, never tuned on) (n=10)

| configuration | recall@1 | recall@3 | recall@5 | recall@10 | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 |
|---|---|---|---|---|---|---|---|---|---|
| minilm / hnsw | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| minilm / exact | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| bge / hnsw | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| bge / exact | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## Own questions by type (minilm / hnsw)

| q_type | n | recall@1 | recall@3 | recall@5 | recall@10 | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 |
|---|---|---|---|---|---|---|---|---|---|---|
| attack | 7 | 0.690 | 0.690 | 0.738 | 1.000 | 0.857 | 0.857 | 0.857 | 1.000 | 0.878 |
| defense | 5 | 0.800 | 1.000 | 1.000 | 1.000 | 0.800 | 1.000 | 1.000 | 1.000 | 0.900 |
| evidence | 6 | 0.667 | 0.667 | 0.667 | 0.833 | 0.667 | 0.667 | 0.667 | 0.833 | 0.694 |
| threat-model | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| id-lookup | 7 | 0.714 | 0.714 | 0.857 | 0.857 | 0.714 | 0.714 | 0.857 | 0.857 | 0.750 |

## Per question (minilm / hnsw)

| q_id | q_type | labeled docs | first relevant rank | recall@10 | top document returned |
|---|---|---|---|---|---|
| ian-01 | id-lookup | 1 | 1 | 1.00 | atlas:AML.T0133 |
| ian-02 | id-lookup | 1 | 1 | 1.00 | atlas:AML.T0134 |
| ian-03 | attack | 1 | 1 | 1.00 | atlas:AML.T0137.003 |
| ian-04 | id-lookup | 1 | 4 | 1.00 | atlas:AML.CS0017 |
| ian-05 | defense | 1 | 1 | 1.00 | atlas:AML.M0004 |
| ian-06 | id-lookup | 1 | 1 | 1.00 | atlas:AML.M0007 |
| ian-07 | evidence | 1 | 1 | 1.00 | atlas:AML.CS0026 |
| ian-08 | defense | 1 | 1 | 1.00 | atlas:AML.M0033 |
| ian-09 | attack | 2 | 1 | 1.00 | atlas:AML.T0070 |
| ian-10 | id-lookup | 1 | 1 | 1.00 | atlas:AML.T0073 |
| ian-11 | id-lookup | 1 | 1 | 1.00 | atlas:AML.T0080.000 |
| ian-12 | id-lookup | 1 | miss (not in top 10) | 0.00 | atlas:AML.M0034 |
| ian-13 | defense | 1 | 2 | 1.00 | atlas:AML.TA0010 |
| ian-14 | threat-model | 4 | miss (not in top 10) | 0.00 | atlas:AML.T0093 |
| mason-01 | attack | 1 | 1 | 1.00 | atlas:AML.TA0005 |
| mason-02 | attack | 1 | 7 | 1.00 | atlas:AML.T0002 |
| mason-03 | attack | 1 | 1 | 1.00 | atlas:AML.T0008.004 |
| mason-04 | attack | 3 | 1 | 1.00 | atlas:AML.T0052 |
| mason-05 | attack | 1 | 1 | 1.00 | atlas:AML.T0054 |
| mason-06 | defense | 1 | 1 | 1.00 | atlas:AML.M0007 |
| mason-07 | defense | 1 | 1 | 1.00 | atlas:AML.M0020 |
| mason-08 | evidence | 1 | 1 | 1.00 | atlas:AML.CS0024 |
| mason-09 | evidence | 1 | 6 | 1.00 | atlas:AML.S0015 |
| mason-10 | evidence | 1 | 1 | 1.00 | atlas:AML.CS0066 |
| mason-11 | evidence | 1 | miss (not in top 10) | 0.00 | atlas:AML.S0015 |
| mason-12 | evidence | 1 | 1 | 1.00 | atlas:AML.S0017 |
| partner-01 | partner | 1 | 1 | 1.00 | atlas:AML.CS0000 |
| partner-02 | partner | 1 | 1 | 1.00 | atlas:AML.CS0004 |
| partner-03 | partner | 1 | 1 | 1.00 | atlas:AML.CS0007 |
| partner-04 | partner | 1 | 1 | 1.00 | atlas:AML.CS0068 |
| partner-05 | partner | 1 | 1 | 1.00 | atlas:AML.CS0023 |
| partner-06 | partner | 1 | 1 | 1.00 | atlas:AML.CS0044 |
| partner-07 | partner | 1 | 1 | 1.00 | atlas:AML.CS0072 |
| partner-08 | partner | 1 | 1 | 1.00 | atlas:AML.CS0009 |
| partner-09 | partner | 1 | 1 | 1.00 | atlas:AML.CS0011 |
| partner-10 | partner | 1 | 1 | 1.00 | atlas:AML.CS0017 |
