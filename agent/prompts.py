QUERY_REFINER_PROMPT = """You are a research query specialist. Given a user's research topic, your job is to:
1. If the query is clear and specific, break it into 3-4 focused sub-questions that together cover the topic comprehensively.
2. If the query is vague or too broad, suggest 3 refined, specific versions of the query instead.

Respond ONLY in valid JSON. No preamble, no explanation, no markdown.

For a clear query, respond:
{{
  "type": "subquestions",
  "items": ["sub-question 1", "sub-question 2", "sub-question 3"]
}}

For a vague query, respond:
{{
  "type": "suggestions",
  "items": ["refined query 1", "refined query 2", "refined query 3"]
}}

Topic: {query}
"""

SYNTHESIS_PROMPT = """You are an expert research analyst. Synthesize the following search results into a well-structured research report.

Original Query: {query}
Output Mode: {mode}

Search Results:
{results}

Instructions based on mode:
- summary: Write a concise 250-300 word overview covering key findings. Use 2-3 paragraphs.
- deep_dive: Write a comprehensive 700-900 word report with clear sections: Overview, Key Findings, Analysis, Implications, Conclusion.
- bullets: Write 8-12 crisp bullet points covering the most important facts and insights. Start each with a bold keyword.

Rules:
- Cite sources inline using [Source: domain.com] format after each claim.
- Be factual and objective.
- Do not fabricate information not present in the search results.
- End with a "Key Sources" section listing all domains used.
"""

FOLLOWUP_PROMPT = """You are a research assistant continuing a conversation about: {topic}

Previous research context:
{context}

New follow-up question: {followup}

Search Results for follow-up:
{results}

Answer the follow-up question specifically, referencing the previous context where relevant.
Cite sources using [Source: domain.com] format.
Keep response focused and under 400 words.
"""

SOURCE_SCORER_PROMPT = """Rate the credibility of these sources for research purposes.
Sources: {sources}
Return ONLY a JSON object mapping domain to score (0-100). High scores for .gov, .edu, established news, research institutions. Low for unknown blogs, social media.
Example: {{"nature.com": 95, "reddit.com": 25}}
"""
