import json
import os
import re
from groq import Groq
from agent.tools import search_web, score_sources, format_results_for_llm
from agent.prompts import (
    QUERY_REFINER_PROMPT,
    SYNTHESIS_PROMPT,
    FOLLOWUP_PROMPT
)


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables.")
    return Groq(api_key=api_key)


def call_llm(client: Groq, prompt: str, temperature: float = 0.3) -> str:
    """Single LLM call using Groq."""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        max_tokens=2048
    )
    return response.choices[0].message.content.strip()


def node_refine_query(state: dict) -> dict:
    """Node 1: Refine or decompose the user query."""
    client = get_groq_client()
    query = state["query"]

    prompt = QUERY_REFINER_PROMPT.format(query=query)
    raw = call_llm(client, prompt, temperature=0.2)

    try:
        clean = raw.strip()
        if clean.startswith("```"):
            clean = re.sub(r"```[a-z]*\n?", "", clean).strip("` \n")
        parsed = json.loads(clean)
        state["refined"] = parsed
    except Exception:
        state["refined"] = {
            "type": "subquestions",
            "items": [query, f"{query} latest developments", f"{query} analysis"]
        }

    state["steps_log"] = state.get("steps_log", [])
    state["steps_log"].append(f"🔍 Query decomposed into {len(state['refined']['items'])} sub-questions")
    return state


def node_search(state: dict) -> dict:
    """Node 2: Search the web for each sub-question."""
    all_results = []
    subquestions = state["refined"]["items"]

    state["steps_log"] = state.get("steps_log", [])

    for q in subquestions:
        state["steps_log"].append(f"🌐 Searching: {q[:60]}...")
        results = search_web(q, max_results=4)
        all_results.extend(results)

    scored = score_sources(all_results)
    seen_urls = set()
    deduped = []
    for r in scored:
        if r["url"] not in seen_urls:
            deduped.append(r)
            seen_urls.add(r["url"])

    state["search_results"] = deduped[:12]
    state["steps_log"].append(f"📄 Retrieved {len(deduped)} unique sources, scored by credibility")
    return state


def node_synthesize(state: dict) -> dict:
    """Node 3: Synthesize all results into a structured report."""
    client = get_groq_client()
    results_text = format_results_for_llm(state["search_results"])
    mode = state.get("output_mode", "summary")

    prompt = SYNTHESIS_PROMPT.format(
        query=state["query"],
        mode=mode,
        results=results_text
    )

    report = call_llm(client, prompt, temperature=0.4)
    state["report"] = report
    state["steps_log"].append(f"✍️ Report synthesized in '{mode}' mode")
    return state


def node_followup(state: dict) -> dict:
    """Node for handling follow-up questions in conversational mode."""
    client = get_groq_client()
    followup = state["followup_query"]
    topic = state["query"]
    context = state.get("conversation_context", "")

    search_results = search_web(followup, max_results=4)
    scored = score_sources(search_results)
    results_text = format_results_for_llm(scored)

    prompt = FOLLOWUP_PROMPT.format(
        topic=topic,
        context=context,
        followup=followup,
        results=results_text
    )

    answer = call_llm(client, prompt, temperature=0.4)
    state["followup_answer"] = answer
    state["search_results"] = state.get("search_results", []) + scored
    state["steps_log"] = state.get("steps_log", [])
    state["steps_log"].append(f"💬 Follow-up answered with {len(scored)} new sources")
    return state
