# Failure Cluster Analysis

## Bottom 10 Questions

| # | Question | Type | F | AR | CP | CR | Avg | Cluster |
|---|---|---|---:|---:|---:|---:|---:|---|
| 1 | Tai lieu BCTC.md noi gi ve  ----- ----------------------------------------------- -------- | simple | 1.00 | 0.25 | 0.50 | 0.00 | 0.44 | C1 |
| 2 | Tai lieu BCTC.md noi gi ve chính hoạt động xuất kinh? | simple | 1.00 | 0.56 | 0.80 | 0.19 | 0.64 | C1 |
| 3 | Tai lieu BCTC.md noi gi ve điều chỉnh tăng? | simple | 1.00 | 0.43 | 0.80 | 0.33 | 0.64 | C1 |
| 4 | Tai lieu BCTC.md noi gi ve chính thực hiện trên danh? | simple | 1.00 | 0.56 | 0.80 | 0.26 | 0.65 | C1 |
| 5 | Tai lieu BCTC.md noi gi ve kinh doanh dụng chức thực? | simple | 1.00 | 0.56 | 0.80 | 0.29 | 0.66 | C1 |
| 6 | Hay suy luan y chinh cua doan lien quan den luật ngày tháng 2015 chức trong Nghi_dinh_so_1 | reasoning | 1.00 | 0.29 | 1.00 | 0.41 | 0.68 | C1 |
| 7 | Tai lieu BCTC.md noi gi ve hàng dịch? | simple | 1.00 | 0.50 | 0.80 | 0.43 | 0.68 | C1 |
| 8 | Tai lieu BCTC.md noi gi ve điều chỉnh giảm? | simple | 1.00 | 0.43 | 0.80 | 0.50 | 0.68 | C1 |
| 9 | So sanh thong tin ve hiện đánh thực phạm theo va hàng dịch không trong cac tai lieu lien q | multi_context | 1.00 | 0.53 | 1.00 | 0.51 | 0.76 | C1 |
| 10 | So sanh thong tin ve hàng chức dụng thống ngân va liệu nhân việc trong cac tai lieu lien q | multi_context | 1.00 | 0.67 | 1.00 | 0.44 | 0.78 | C1 |

## Clusters Identified

### Cluster C1: Missing supporting context

**Pattern:** Questions require facts that are not in the top retrieved snippets.

**Examples:**
- Tai lieu BCTC.md noi gi ve |-----|-----------------------------------------------|-------------------------?
- Tai lieu BCTC.md noi gi ve chính hoạt động xuất kinh?

**Root cause:** Lexical retrieval misses semantically related legal/financial terms.

**Proposed fix:** Increase production `top_k` to 5, add hybrid BM25 + dense retrieval, and keep reranking enabled.

### Cluster C2: Low precision retrieval

**Pattern:** Retrieved contexts contain related document sections but too much unrelated text.

**Examples:**
- Tai lieu BCTC.md noi gi ve điều chỉnh tăng?
- Tai lieu BCTC.md noi gi ve chính thực hiện trên danh?

**Root cause:** Long chunks mix headings, tables, and unrelated policy clauses.

**Proposed fix:** Use structure-aware markdown chunking and metadata filters by source document.

### Cluster C3: Answer format mismatch

**Pattern:** The answer is grounded but too extractive or too broad for the exact question.

**Proposed fix:** Add answer-format instructions and cite the selected source chunk.