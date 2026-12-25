# Mistral AI

## Software Engineer (April 2026)

Posted on LinkedIn by vishal sharma.
Linked page: https://lnkd.in/gB2_fQvu

### Round 1: Python coding

**1. Remaining GPU capacity per cluster per day**

Start each day with a copy of the capacities, subtract every usage for that day and cluster, and return one row per day.

**2. Maximum GPU allocation with switching**

With free switching, sum the largest remaining value of each day.

**3. Maximum allocation with at most K switches**

Dynamic programming over day, cluster and switches used: best[c][s] = value today + max(best[c][s], best[other][s-1]). Keeping the top two previous values per s gives O(days x clusters x K).

### Round 2: System design

**1. PDF-to-Markdown API for 1,000 pages**

Split by page, rasterize on CPU workers, batch pages to GPU OCR, run the memory-heavy stage in its own pool, process pages in parallel and reassemble in order. Stream finished pages.

**2. Async redesign for concurrent requests**

Accept the upload, return a job ID, queue per stage, scale each pool separately, round-robin between jobs for fairness, store results in object storage, notify by webhook or polling, retry per page.
