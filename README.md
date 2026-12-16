# BriefReady (Team ClarityCraft)

Paste a client's project request. BriefReady shows what is **Confirmed**, **Unclear** and **Missing**, quotes the client's exact words for each point, and builds an editable brief, checklist and questions to send back. Details that are not confirmed are marked "To be confirmed". It never guesses.

- **Live app:** https://briefready-2-4oph.onrender.com  (the first load can take 30 to 50 seconds because the free server sleeps)
- **Source code:** https://github.com/Rutuja759/briefready

## What it does

1. Paste a client request (or press **Use an example**) and press **Review request**.
2. Read the review in three sections: Confirmed (clearly said), Unclear (vague, needs a question), Missing (not mentioned).
3. Edit the draft brief, checklist and questions, then copy the questions and send them to the client.
4. When the client answers, paste the reply into **Client's reply** and press **Update with reply**: answered points move to Confirmed, each with a quote from the reply.
5. Download the brief as Markdown, or print it / save it as PDF.

Nothing is sent to the client automatically.

## Features

**Core product (from Round 2)**

- Paste a client's project request (up to 3000 characters) or load a built-in example
- Original request shown next to the review
- AI review labels each point Confirmed, Unclear or Missing
- Exact client quote shown for every Confirmed and Unclear point
- Python check drops any point whose quote is not in the original text
- Fixed vague-word detection as a backup (modern, quickly, ASAP and similar)
- Missing details shown as "Not stated in the request", never guessed
- Draft brief built only from Confirmed points, with "To be confirmed" for unknowns
- Editable deliverables checklist
- Editable, prioritised questions for the client
- Copy buttons for the brief, the checklist and the questions
- If the AI fails: retry once, then a clear message and the vague-word check still runs
- Input length limit, privacy warning, and all user text shown as plain text

**Improvement 1: clearer review screen with built-in help**

- Review split into three separate sections (Confirmed, Unclear, Missing), each with a count, plus a one-line summary
- Collapsible "How does BriefReady work?" help panel, open on first visit and closed after the first review

**Improvement 2: reply updater**

- "Client's reply" box: paste the client's answers and press Update with reply
- Answered Unclear and Missing points move to Confirmed, each with a quote from the reply
- Python checks that every new quote really appears in the reply; unanswered points stay open
- Brief, checklist and questions are rebuilt after each update; several updates in a row work

**Improvement 3: export**

- Download the brief as a Markdown (.md) file with the request, the three sections, brief, checklist and questions
- Print or Save as PDF layout that shows only the brief

**Other**

- Works on phones (checked on a mobile browser)

## Round 3 improvements (all done)

| Improvement | Status |
|---|---|
| 1. Three separate sections with counts and a "How does BriefReady work?" help panel | Done |
| 2. Reply updater (client's answers move points to Confirmed, with quote check) | Done |
| 3. Export the brief as Markdown and a print / Save as PDF layout | Done |

## How it works

- **Frontend:** one HTML, CSS and JavaScript page (`templates/index.html`).
- **Backend:** Python Flask (`app.py`) with routes `GET /`, `POST /analyze` and `POST /update`.
- **AI:** Google Gemini API, model `gemini-3.5-flash-lite`, JSON response schema, temperature 0.
- **No guessing:** every point needs an exact quote. Python keeps a point only if the quote appears in the request (or, for replies, in the reply). A fixed vague-word list backs up the AI.
- **No database.** Requests are not stored by this site. The text is sent to the Gemini API, so do not paste confidential or personal data.

## Run it locally

You need Python 3.9 or newer and a free Gemini API key from https://aistudio.google.com/apikey.

```
git clone https://github.com/Rutuja759/briefready.git
cd briefready
pip install -r requirements.txt
```

Set your key (never commit it), then start the app.

Windows PowerShell:

```
$env:GEMINI_API_KEY="your-key-here"
python app.py
```

macOS / Linux:

```
export GEMINI_API_KEY="your-key-here"
python app.py
```

Open http://127.0.0.1:5000 in your browser.

**Offline demo without a key:** set `MOCK=1` (PowerShell: `$env:MOCK="1"`) before `python app.py`. This returns fixed fake data for testing the screens only. Do not set it in production.

## Deploy on Render

1. Create a Web Service from the public GitHub repository.
2. Build command: `pip install -r requirements.txt`. Start command: `gunicorn app:app`.
3. Add the environment variable `GEMINI_API_KEY`.
4. Choose a region where the Gemini API accepts requests (my first region returned "User location is not supported").

## Project structure

```
app.py              Flask app, Gemini calls, quote checks
templates/index.html  the whole page (HTML, CSS, JavaScript)
requirements.txt    flask, requests, gunicorn
README.md
```

## Testing

All testing was manual, on the live link and on a phone: empty input, nonsense text, text over 3000 characters, double click, refresh, empty and irrelevant replies, two replies in a row, download and print. Results are in the final project PDF.

## Known limits

- The AI service sometimes does not respond, especially on a slow network. The page then shows a message and only vague words are flagged; pressing Review again usually works. This can make the site look broken.
- The reply updater can miss a point on the first attempt and may need two or three tries. The user can also edit everything by hand.
- The quote check proves a quote exists in the text, not that the AI's label is correct. The user must review every point.
- Relative dates such as "next Monday" are not converted to a calendar date.
- English only. Requests and replies are limited to 3000 characters.
- No rate limiting: anyone with the link can use the AI quota.
- Testing was manual. There is no automated test suite, and accessibility has not been formally tested.
- The free Render server sleeps when idle, so the first load can take 30 to 50 seconds.
- User feedback was small and informal, and the time saving is only my own rough estimate.
- Project-type templates, listed in my Round 2 plan, were not built (see "Changes from the plan").

## Roadmap

**Next (reliability)**

- Automatic retry with a visible "still working" message, a Retry button, and the input kept safely on a slow network
- Rate limiting and basic abuse protection
- Automated tests for the quote check and both endpoints

**Next (product)**

- Ask for an exact date when the client says something relative like "next Monday"
- Project-type templates (website, app, design checklists)
- Show which question each reply answered

**Later**

- Hindi and Marathi support
- Shareable link so the client can fill in the answers directly
- Custom checklists for agencies
- Test with real freelancers and run a proper stopwatch comparison of manual scoping against the tool
- Formal accessibility check (keyboard and screen reader)

## Disclosure and credits

Built with help from an AI assistant (Claude). The three improvements were planned in my Round 2 form. On 12 December, before the Round 3 window opened, reference drafts of the code were generated with the assistant; none of it was committed to the repository or deployed at that time. The code in the repository was entered, tested, adjusted and committed by me after the window opened, and the commit history shows this. I made the design decisions and ran the tests.

Built by Rutuja (team ClarityCraft) for the CodeElitePune hackathon.
