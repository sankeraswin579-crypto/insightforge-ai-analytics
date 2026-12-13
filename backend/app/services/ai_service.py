import json
import httpx
from app.core.config import settings

def local_answer(question: str, profile: dict) -> str:
    q = question.lower()
    rows = profile["row_count"]
    cols = profile["column_count"]
    numeric = profile["numeric_stats"]
    cats = profile["categorical_stats"]
    if any(w in q for w in ["missing", "null", "empty"]):
        missing = [(k, v) for k, v in profile["missing_values"].items() if v]
        if not missing:
            return f"The dataset has {rows:,} rows and {cols} columns. No missing values were detected."
        return "Missing-value review:\n" + "\n".join(f"• {k}: {v:,} missing ({v/ max(rows,1):.1%} of rows)" for k,v in missing)
    if any(w in q for w in ["average", "mean", "highest", "lowest", "maximum", "minimum", "sum", "total"]):
        lines = []
        for col, stats in numeric.items():
            if stats["mean"] is not None:
                lines.append(f"• {col}: mean {stats['mean']:,}, median {stats['median']:,}, min {stats['min']:,}, max {stats['max']:,}, total {stats['sum']:,}")
        return "Numeric metric summary:\n" + ("\n".join(lines) if lines else "No numeric columns were found.")
    if any(w in q for w in ["category", "segment", "top", "most common"]):
        lines = []
        for col, values in cats.items():
            lines.append(f"{col}: " + ", ".join(f"{x['value']} ({x['count']})" for x in values[:5]))
        return "Top categorical values:\n" + ("\n".join(lines) if lines else "No categorical columns were found.")
    highlights = []
    for col, stats in numeric.items():
        if stats["mean"] is not None:
            highlights.append(f"{col} averages {stats['mean']:,} (range {stats['min']:,} to {stats['max']:,})")
    return (f"I analysed a dataset with {rows:,} rows and {cols} columns. "
            + ("Key numeric signals: " + "; ".join(highlights[:4]) + ". " if highlights else "")
            + "Ask me about averages, totals, ranges, category leaders, or missing values. "
            + "For natural-language reasoning beyond these built-in summaries, configure an AI provider.")

async def answer_question(question: str, profile: dict) -> tuple[str, str]:
    provider = settings.ai_provider.lower()
    if provider == "gemini" and settings.ai_api_key:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.ai_model or 'gemini-2.0-flash'}:generateContent?key={settings.ai_api_key}"
        prompt = ("You are an analytical business data assistant. Use only the supplied dataset profile. "
                  "State uncertainty and never invent values.\nPROFILE:\n" + json.dumps(profile, default=str) +
                  "\nQUESTION:\n" + question)
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(url, json={"contents":[{"parts":[{"text":prompt}]}]})
            response.raise_for_status()
            data = response.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return text, "Gemini"
    if provider == "openai" and settings.ai_api_key:
        url = settings.ai_base_url.rstrip("/") + "/chat/completions"
        payload = {"model": settings.ai_model or "gpt-4o-mini",
                   "messages":[
                       {"role":"system","content":"You are an analytical business data assistant. Use only the supplied dataset profile. State uncertainty and never invent values."},
                       {"role":"user","content":"Dataset profile:\n"+json.dumps(profile, default=str)+"\n\nQuestion:\n"+question}],
                   "temperature":0.2}
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(url, json=payload, headers={"Authorization":f"Bearer {settings.ai_api_key}"})
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"], "OpenAI-compatible"
    return local_answer(question, profile), "Local analyst"
