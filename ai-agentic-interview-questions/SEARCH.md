# How to find AI interview questions on LinkedIn

For a person or any AI agent with a browser that is signed in to LinkedIn.

## Get the links

```bash
python3 scripts/search_urls.py
```

`data/queries.tsv` holds each search, when it was last run and how much it found.

## What works

| Pattern | Why it helps |
|---|---|
| Quoted phrase, such as `"interview experience"` | Posts with real rounds, fewer generic articles |
| `("GenAI" OR "Agentic AI")`, `(TCS OR Infosys)` | One search covers several words or companies |
| `NOT course` | Meant to drop adverts; effect not measured |
| `"Round 1" "Round 2"` | Finds structured, numbered reports |
| `datePosted="past-24h"`, `past-week`, `past-month` | Only recent posts |
| `sortBy="date_posted"` | Newest first. Without it, popular old posts and reposts repeat |
| Open the URL directly | No clicking through filters |

## Reading a result page

1. Wait about 5 seconds, scroll down 2 or 3 times, then read the page text once.
2. The page text already contains the full post. No need to click "more".
3. Do not scroll with injected JavaScript. It sent the page to a 404 once.
4. Posts linking to answers use `lnkd.in`, which shows the destination before leaving LinkedIn.
5. Carousel text is not in the page text. Use the export below.

## LinkedIn's post filters

| Filter | Values | URL parameter |
|---|---|---|
| Sort by | Top match, Latest | `sortBy="date_posted"` |
| Date posted | 24 hours, week, month | `datePosted="past-24h"` |
| Content type | videos, images, job posts, live videos, documents | `contentType="documents"` |
| From member, From company, Posted by | pick in "All filters" | not used here |

`contentType="documents"` shows carousels, usually the longest question lists.
`python3 scripts/search_urls.py --patterns past-24h` builds every keyword pattern from
`data/keywords.json`. Run a few per session, not all.

## Carousels, images and PDFs, without spending cloud tokens

LinkedIn puts the text of each carousel page and many images in the image `alt`, so OCR is
usually not needed.

1. Open a search, scroll, then run `tools/export_posts.js` in the page (DevTools console or a
   browser agent). It turns the carousel pages and saves `li-posts-*.json` to Downloads.
   Chrome blocks a second download from a site until you allow "automatic downloads" for it.
2. Run the local extractor (needs Ollama with `gemma3:4b` and `nomic-embed-text`):

```bash
python3 tools/extract.py ~/Downloads/li-posts-*.json
```

3. Read only `work/new-questions.md`: questions not already in `bank/`, each with the closest
   one there. A small local model misses and mislabels things, so check before adding.

The same script reads PDFs (`pdftotext`, OCR for scanned pages) and images (`tesseract`).
Tested on a real export of 9 document posts: about 4 minutes, 65 questions flagged new and 128
already known. Some flagged ones are still rewordings of bank questions, and statements without a
question mark are dropped, so lists written as topics are missed.

`work/` is not committed.

## What to skip

Job adverts, course and book promos without questions, posts for unrelated roles, and reposts
(the same company set often appears under five or more names).

## Improve the patterns

Each run, try one or two new searches:

```bash
python3 scripts/search_urls.py --try '"asked in interview" MCP' past-24h
```

Keep a search if it finds new sets: add it to `data/queries.tsv`. Update `last_run` and `yield`
(high: 3 or more new sets, medium: 1 or 2, low: none). Drop searches that stay low.

Ideas not tried yet: hashtags (`#interviewexperience #genai`), city or country names,
`"LLM Engineer"`, `"Applied AI"`, `"got rejected" interview LLM`, the Documents content filter.

## Limits

LinkedIn's terms forbid automated scraping and can restrict an account. Run a few searches by
hand or with a browser agent at human pace. No crawler, no likes or messages. A daily run is possible but still automation: at most 3
searches, and stop on any sign-in, captcha or warning page.
