# BriefReady (Team ClarityCraft)
**Live demo:** https://briefready-2-4oph.onrender.com
Paste a client's project request. BriefReady labels each point Confirmed, Unclear or Missing, quotes the client's exact words, and builds an editable brief, checklist and questions for the client. Details that are not confirmed are marked "To be confirmed".

**Tech:** Python Flask, HTML/CSS/JS, Google Gemini API (gemini-3.5-flash-lite).

**How it avoids guessing:** the AI must return an exact quote for every item; Python drops any item whose quote is not in the request. A fixed vague-word list backs up the AI.

**Run locally:** `pip install -r requirements.txt`, set `GEMINI_API_KEY`, then `python app.py`.

**Disclosure:** built with help from an AI assistant (Claude) during the Round 2 build window. Design decisions, testing and deployment by Rutuja.
