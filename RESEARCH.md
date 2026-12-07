# Research Note – HR Policy Assistant

## 1. Chunking: How I split the handbook

| Option | How it works | Good for | Problem I found |
|---|---|---|---|
| By section heading | Divides the handbook according to its numbered headings. | Keeps related policy information together and makes it easy to identify the source section. | Some sections contain more than one piece of information. |
| Fixed size (N) words with overlap | Splits the handbook into chunks of a fixed number of words, with some repeated text between chunks. | Useful when working with large documents. | A policy or table could get split between two chunks. |
| Sentence and table-row extraction | Picks relevant sentences or rows after finding a section. | Helps retrieve specific details such as leave days, amounts and notice periods. | Sometimes a sentence alone may not provide the complete context. |

**I chose:** Section-based chunking, followed by sentence and table-row extraction.

**Because:** The handbook was already organised into numbered sections, so I used that structure instead of splitting it into arbitrary chunks. This also makes it easier to identify which policy section supports an answer.

## 2. Retrieval: How I find the right section

| Option | How it works | Good for | Problem I found |
|---|---|---|---|
| Keyword matching | Finds common words between the employee's question and handbook content. | Questions containing specific policy-related words. | It may struggle when a question uses very different wording. |
| Vector search (embeddings) | Converts questions and document sections into numerical representations and compares their meaning. | Questions with different wording but similar meanings. | Needs an embedding model and additional setup. |
| Hybrid retrieval | Combines keyword matching with vector search. | Handling both exact keywords and differences in wording. | More complicated to build and maintain. |

**I chose:** Weighted keyword matching with rule-based scoring.

**Because:** I wanted to keep the implementation simple and avoid installing additional models or depending on an external API. My implementation gives more weight to matching words in section titles than words in the section content. It then selects the most relevant section based on the score.

I have not implemented BM25, vector search or RAG. I used a basic keyword-based retrieval approach that was sufficient for my initial test set.

## 3. Stopping made-up answers

I did not want the assistant to give an answer just because it found a vaguely related section.

My implementation first searches for a relevant section and then looks for supporting sentences or table rows within it. If it cannot find enough relevant evidence, it returns:

"The handbook does not cover this. Please ask HR."

I also made sure that the extraction stops before the appendices because Appendix A contains older policies that should not be treated as current rules.

Since I am not using an LLM, the employee's question is treated as a search query rather than an instruction to the system. This also avoids the possibility of a question changing the program's rules.

One limitation I noticed is that keyword matching can sometimes select an unrelated section when questions contain common words. I handled some specific cases with additional matching rules, but improving the relevance scoring would be a useful next step.

## 4. My test set and my accuracy

My test set is in `tests/test_custom.py`. It contains 20 questions, including questions based on the handbook, differently phrased questions and questions about topics that are not covered.

I also checked the actual answers manually against the handbook rather than relying only on whether the tests passed.

| Measure | Result |
|---|---|
| Questions in my test set | 20 |
| Right fact (supported questions, manually reviewed) | 16/16 |
| Right section | 20/20 |
| Not covered: said "ask HR" | 4/4 |
| Covered, but said "ask HR" by mistake | 0/16 |

All 20 custom tests passed, and the complete test suite passed with 28 tests.

**The questions it gets wrong, and why:**

During testing, a question about working remotely from another country initially returned the domestic work-from-another-city policy. Both topics belonged to the same section, but the answer did not include the actual restriction. I fixed this by adding a specific evidence extraction rule for the handbook's wording, "outside India". After the change, the answer correctly stated that working from outside India is not allowed.

I also noticed that table-based answers can include column headings along with the relevant values. The information is correct, but the formatting could be improved.

**What I would try next:**

If I had more time, I would improve the keyword matching by adding more synonyms and refining the relevance threshold. I would also experiment with BM25 and vector search to compare their performance with my current approach. Another improvement would be to format extracted table information more clearly and add more questions that require combining information from multiple sections.

## References

1. Python Documentation – Regular Expressions: https://docs.python.org/3/library/re.html
2. Sentence Transformers – Semantic Search: https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html (read for understanding alternative retrieval methods)
3. Retrieval-Augmented Generation (RAG), Lewis et al. (2020): https://arxiv.org/abs/2005.11401 (background reading)
4. BM25 Information Retrieval: https://github.com/dorianbrown/rank_bm25 (reference for a retrieval method considered for future improvement)