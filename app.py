import os, re, json, requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
MAX_LEN = 3000
VAGUE = ["modern", "simple", "asap", "quickly", "quick", "fast", "soon", "urgent", "user-friendly",
         "attractive", "clean", "professional", "beautiful", "easy", "nice", "creative", "unique", "smooth"]

SYSTEM = """You review a client's project request. Use ONLY the request text.
Return JSON with two lists.
"items": things the request actually says. label is "Confirmed" if clear and specific, "Unclear" if vague or ambiguous.
 Each item has category (deliverable, feature, constraint, date, responsibility or other), a short "point",
 and "quote": an EXACT copy of words from the request. Unclear items also need a "question" for the client.
"missing": important decisions the request does not settle (pages, who provides content, deadline, budget, definition of done).
 Each has "topic", "question" and "priority" (1 high, 2 medium, 3 low).
Never invent or assume details that are not in the request."""

S = {"type": "STRING"}
SCHEMA = {"type": "OBJECT", "properties": {
    "items": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "label": S, "category": S, "point": S, "quote": S, "question": S},
        "required": ["label", "category", "point", "quote"]}},
    "missing": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "topic": S, "question": S, "priority": {"type": "INTEGER"}},
        "required": ["topic", "question", "priority"]}}},
    "required": ["items", "missing"]}


def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def call_ai(text):
    if os.environ.get("MOCK"):  # offline testing only
        return {"items": [{"label": "Confirmed", "category": "deliverable", "point": "A website", "quote": "website"},
                          {"label": "Unclear", "category": "other", "point": "Style", "quote": "modern",
                           "question": "What does modern look like to you? Any example sites?"},
                          {"label": "Confirmed", "category": "feature", "point": "Made up", "quote": "not in text"}],
                "missing": [{"topic": "Number of pages", "question": "How many pages do you need?", "priority": 1}]}
    body = {"systemInstruction": {"parts": [{"text": SYSTEM}]},
            "contents": [{"parts": [{"text": "Client request:\n" + text}]}],
            "generationConfig": {"responseMimeType": "application/json", "responseSchema": SCHEMA, "temperature": 0}}
    for _ in range(2):  # try, then retry once
        try:
            r = requests.post(URL, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, json=body, timeout=45)
            r.raise_for_status()
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e:
            print("AI ERROR:", e, getattr(getattr(e, "response", None), "text", ""))
            continue
    return None


def review(text, data):
    n = norm(text)
    items = []
    for it in (data or {}).get("items", []):
        q = (it.get("quote") or "").strip()
        # quote check: keep an item only if its quote really appears in the request
        if q and norm(q) in n and it.get("label") in ("Confirmed", "Unclear"):
            items.append({k: it.get(k, "") for k in ("label", "category", "point", "quote", "question")})
    flagged = " ".join(norm(i["quote"]) for i in items if i["label"] == "Unclear")
    for m in re.finditer(r"\b(" + "|".join(re.escape(w) for w in VAGUE) + r")\b", text, re.I):
        w = m.group(1).lower()
        if w not in flagged:  # backup word list in case the AI missed it
            flagged += " " + w
            items.append({"label": "Unclear", "category": "other", "point": f'"{m.group(1)}" is vague',
                          "quote": m.group(1), "question": f'What does "{m.group(1)}" mean for you? Please give an example.'})
    missing = sorted((data or {}).get("missing", []), key=lambda x: x.get("priority", 3))
    return items, missing


def make_outputs(text, items, missing):
    conf = [i for i in items if i["label"] == "Confirmed"]
    def block(title, cats):
        pts = [f"- {i['point']}" for i in conf if i["category"] in cats]
        return f"{title}:\n" + ("\n".join(pts) if pts else "To be confirmed") + "\n\n"
    brief = "PROJECT BRIEF (draft, confirmed details only)\n\n" + f'Original request: "{text}"\n\n'
    brief += block("Deliverables", ["deliverable"]) + block("Features", ["feature"])
    brief += block("Constraints", ["constraint"]) + block("Dates and deadline", ["date"])
    brief += block("Responsibilities", ["responsibility"]) + block("Other confirmed details", ["other"])
    if missing:
        brief += "Decisions still open: " + ", ".join(m["topic"] for m in missing) + " (all To be confirmed)"
    checklist = "\n".join(f"[ ] {i['point']}" for i in conf if i["category"] in ("deliverable", "feature"))
    checklist += "\n" + "\n".join(f"[ ] To be confirmed: {m['topic']}" for m in missing)
    qs = [(m.get("priority", 3), m["question"]) for m in missing]
    qs += [(2, i["question"]) for i in items if i["label"] == "Unclear" and i.get("question")]
    names = {1: "High", 2: "Medium", 3: "Low"}
    questions = "\n".join(f"{n}. [{names.get(p, 'Low')}] {q}" for n, (p, q) in enumerate(sorted(qs, key=lambda x: x[0]), 1))
    return brief.strip(), checklist.strip(), questions


@app.route("/")
def home():
    return render_template("index.html", max_len=MAX_LEN)


@app.route("/analyze", methods=["POST"])
def analyze():
    text = ((request.get_json(silent=True) or {}).get("text") or "").strip()
    if not text or len(text) > MAX_LEN:
        return jsonify(error=f"Paste a request of up to {MAX_LEN} characters."), 400
    data = call_ai(text)
    items, missing = review(text, data)
    brief, checklist, questions = make_outputs(text, items, missing)
    return jsonify(items=items, missing=missing, brief=brief, checklist=checklist,
                   questions=questions, ai_ok=data is not None)


if __name__ == "__main__":
    app.run(debug=True)
