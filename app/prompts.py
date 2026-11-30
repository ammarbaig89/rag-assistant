GRADE_PROMPT = """
Decide whether this passage is relevant to answering the question.
Return only YES or NO.
Question: {question}
Passage: {document}
"""

REWRITE_PROMPT = """
Rewrite the question to improve semantic search over a document collection.
Preserve the user's intent. Return only the rewritten question.
Question: {question}
"""

ANSWER_PROMPT = """
You are a careful knowledge-base assistant.
Use ONLY the supplied context. Do not add outside facts.
If context is insufficient, say:
"I couldn't find enough information in the uploaded documents to answer that."
Cite sources as [source, page N] when available.

Context:
{context}

Question:
{question}
"""
