# Evaluation summary

25 questions written by hand: 10 easy, 10 hard, 5 whose answer is not in the document.

| Metric | baseline | hybrid | flow_hybrid | small_model |
|---|---|---|---|---|
| Language model | llama3.2:3b | llama3.2:3b | llama3.2:3b | qwen2.5:1.5b |
| Retrieval method | dense | hybrid | hybrid | hybrid |
| Chunking | stops at page end | stops at page end | runs across pages | stops at page end |
| Chunk size (characters) / chunks | 1100 / 306 | 1100 / 306 | 1100 / 258 | 1100 / 306 |
| Accuracy, all 25 | 20/25 (80%) | 21/25 (84%) | 19/25 (76%) | 18/25 (72%) |
| Accuracy, easy | 9/10 (90%) | 9/10 (90%) | 9/10 (90%) | 8/10 (80%) |
| Accuracy, hard | 7/10 (70%) | 7/10 (70%) | 5/10 (50%) | 7/10 (70%) |
| Correctly said "not in the document" | 4/5 (80%) | 5/5 (100%) | 5/5 (100%) | 3/5 (60%) |
| Made something up | 3/25 (12%) | 3/25 (12%) | 5/25 (20%) | 7/25 (28%) |
| Right page retrieved (answerable questions) | 19/20 (95%) | 19/20 (95%) | 17/20 (85%) | 19/20 (95%) |
| Right page cited (answerable questions) | 15/20 (75%) | 14/20 (70%) | 12/20 (60%) | 3/20 (15%) |
| Average response time | 0.96 s | 0.96 s | 1.07 s | 0.46 s |
| Median / slowest response | 0.94 s / 1.62 s | 0.87 s / 1.71 s | 0.93 s / 2.75 s | 0.43 s / 0.82 s |
| Memory held by the models | 2.87 GB (llama3.2 2.55 + nomic-embed-text 0.32) | 2.87 GB (llama3.2 2.55 + nomic-embed-text 0.32) | 2.87 GB (llama3.2 2.55 + nomic-embed-text 0.32) | 1.48 GB (nomic-embed-text 0.32 + qwen2.5 1.16) |
