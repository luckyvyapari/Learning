# Case Study 1 — Design a URL Shortener (bit.ly / TinyURL)

Source: Udemy *System Design & Architecture Masterclass* — Section 3 (lectures 18–22 + handout).
Read top to bottom. Code lives in [`code/url-shortener/`](code/url-shortener/) and was run/syntax-checked. **[note]** marks my corrections or clarifications to the lecture.

**Contents:** [1 Problem](#1-the-problem) · [2 Requirements](#2-requirements) · [3 Estimation](#3-quick-estimation) · [4 API design](#4-api-design) · [5 Database design](#5-database-design) · [6 Short-code generation](#6-short-code-generation-the-core-problem) · [7 Scaling & caching](#7-scaling--caching) · [8 Final architecture](#8-final-architecture) · [9 Common mistakes](#9-common-mistakes) · [10 Interview checklist](#10-interview-checklist) · [11 Code](#11-code)

---

## 1. The problem
Turn a long URL into a short one, and redirect visitors who open the short one.

`https://www.amazon.com/products/electronics/computers/laptops/gaming-laptop-rtx-4080?ref=shopping_cart&session=12345` (~150 chars) → `https://short.url/abc123` (~25 chars).

Looks like CRUD, but isn't: **reads (redirects) dominate writes ~100:1**, redirects must be <100 ms, and links must never silently break. Real scale (bit.ly): ~600M new links/month, ~8B clicks/month, 30B+ stored, peaks ~100K req/s. Favourite interview question (Google, Amazon, Microsoft).

> Lecture advice: try it yourself on paper for 20–30 min first (API → schema → code generation → scaling), then compare.

## 2. Requirements

**Functional**
1. Create a short URL from a long URL.
2. Redirect short → long (fast).
3. Custom aliases (`short.url/summer-sale`).
4. Expiry (default ~2 years).
5. Analytics: clicks, unique clicks, country, device, referrer, time (this is how shorteners make money — premium analytics).
6. Reject invalid/unsafe URLs; anonymous + authenticated use; rate limits and quotas.

**Non-functional**
- Redirect latency **< 100 ms**.
- Availability **≥ 99.9%** (a dead shortener breaks every campaign/post that used it).
- Scale to **100B URLs** eventually; horizontally scalable.
- Code length **≤ 7 chars**, alphanumeric `[a-zA-Z0-9]` (62 symbols) → 62⁷ ≈ **3.5 trillion** combinations.
- Abuse prevention; global low latency.

**Assumptions given:** 100M new URLs/month · read:write = 100:1 · peak ≈ 100K req/s.

## 3. Quick estimation
- Writes: 100M / month ÷ ~2.6M s ≈ **~40 writes/s avg**. Reads ≈ 100× → **~4,000 reads/s avg**. Peak 100K req/s ≈ 25× average (viral links) → peak ≈ 99K redirects + 1K creates per second.
- Storage: ~500 B/record × 100M × 12 × 5 yrs = 6B records ≈ **3 TB** (fits comfortably; 3 copies ≈ 9 TB).
- Cache: 80/20 rule → cache hottest 20%. For 1B URLs → 200M × 500 B ≈ **100 GB** of Redis, split over several nodes.
- Length check: 6 chars = 62⁶ ≈ 56.8B; 7 chars = 3.5T. 7 is plenty. **[note]** 100B URLs fits easily in 7 chars.

## 4. API design
Design principle: start from user actions — shorten, visit, view stats. Version from day one (`/api/v1/...`, URL versioning is explicit and easy to test with curl/Postman).

### 4.1 Create
```
POST /api/v1/shorten
{ "long_url": "https://www.amazon.com/...", "custom_alias": "my-product" (optional), "expiry": optional }
→ 201 { "short_url": "https://short.url/ABC123", "long_url": "...", "created_at": "...", "expires_at": "..." }
```
- Alias is optional: most users don't care; brands do (`nike.link/summer-sale`).
- Returning `long_url` lets clients confirm what was stored.
- **Same long URL submitted twice?** Options: (1) always make a new code — wastes a bit of space, but each user/campaign gets **its own analytics**; (2) return existing code — saves space, mixes analytics. **Chosen: (1)**, storage is cheap.

### 4.2 Redirect
```
GET /{shortCode}  →  302 Location: <long_url>      (404 if missing/expired)
```
**301 vs 302 — crucial decision**
| | 301 (permanent) | 302 (temporary) |
|---|---|---|
| Browser caching | Cached → repeat visits skip your server | Not cached → every click hits you |
| Analytics | Incomplete | **Accurate** |
| Change/expire destination later | Hard | Easy |
| Raw speed | Better for repeat visitors | Slightly more load |

→ **Use 302** because analytics (and expiry/edit) matter. Trade-off consciously accepted. 404 should be a friendly page ("expired or removed").

### 4.3 Analytics
```
GET /api/v1/stats/{shortCode}
→ { total_clicks, unique_clicks, by_country{}, by_device{}, by_time[], referrers[] }
```
Each redirect captures IP (geo), User-Agent (device), Referer, timestamp — **but never process it synchronously** (adds latency). Push to a queue; workers process later.

### 4.4 Errors
| Code | When |
|---|---|
| 400 | Invalid/malformed URL (also: not http/https) |
| 403 | Blocked/unsafe URL (phishing blacklist, banned domains) |
| 404 | Short code not found / expired / removed |
| 409 | Custom alias already taken |
| 429 | Rate limit exceeded (send `Retry-After`) |
| 500 | Unexpected server error |

### 4.5 Other API decisions
- **Rate limits** (layered): anonymous ~10/hour per IP, registered ~100/hour, premium ~10,000/hour. Return headers `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.
- **Auth:** anonymous OK for basic shortening; custom aliases, analytics, higher limits need auth. API keys (`X-API-Key`) for programmatic use, JWT after login for web.
- **Bulk:** `POST /api/v1/bulk-shorten` takes an array (cap ~100/request).
- **Validation:** http/https only (no `file:`/`ftp:`), valid domain, optional DNS check (adds latency), blacklist phishing/competitor/adult domains.

## 5. Database design

### 5.1 SQL vs NoSQL
Access pattern: write once, read many, lookup by short code (key-value), occasionally list by user.
| | SQL (Postgres/MySQL) | NoSQL (DynamoDB/Cassandra) |
|---|---|---|
| + | ACID (no duplicate codes), flexible queries/joins, familiar | Horizontal scale from day one, built for key-value, millions req/s, geo-replication built in |
| − | Harder to scale writes (replicas, sharding) , overkill for K/V | Weaker consistency, complex queries harder, separate system for analytics |

**Decision (hybrid):**
- **NoSQL** for the URL mapping (hot redirect path).
- **SQL (Postgres)** for users, billing and analytics (rich queries/joins).

### 5.2 Tables
**`urls`** (NoSQL) — partition key `short_code`
| field | note |
|---|---|
| short_code (PK) | `ABC123` |
| long_url | original |
| created_at, expires_at | expiry |
| user_id | nullable (anonymous) |
| is_custom | bool — custom vs generated (analytics, pricing tiers) |
| is_active | **soft delete** flag |

GSI on `user_id` → "show me all my links".

**`clicks`** (SQL / warehouse) — `short_code`, `clicked_at`, `ip`, `user_agent`, `referrer`, `country`, `city`. Compound index `(short_code, clicked_at)` for "clicks for ABC123 in last 7 days".

### 5.3 Decisions & why
- **Click count NOT in the `urls` row.** Updating the same row on every click creates a **hot partition** for popular links. Keep a separate analytics store, update counts asynchronously (eventually consistent is fine).
- **Raw clicks can reach billions of rows.** Keep raw for ~30 days, then roll up into daily summaries (e.g. "1,000 clicks from USA on Jan 15").
- **Expiry = soft delete** (`is_active=false`), don't hard-delete: users complain, links can be reactivated, history preserved. Archive links inactive >5 years to cold storage (S3 Glacier).
- **Sharding:** NoSQL partitions automatically by short code (even spread). SQL: shard by code range (A–F, G–M…) with careful rebalancing.
- **Hot partition mitigation:** key salting — store `ABC123-0` … `ABC123-9` and read a random one (spreads a viral link over 10 partitions; reads slightly more complex).
- **Consistency:** URL **creation** needs strong consistency (never issue the same code twice → conditional write / unique constraint). **Analytics** eventual is fine.
- **Backups/DR:** daily backups + point-in-time recovery (undo accidental deletes); replicate across regions (DynamoDB Global Tables).
- **Cache** hot URLs in Redis (see §7). **No deduplication index** on `long_url` (expensive on large text, and we want separate analytics anyway).

## 6. Short-code generation (the core problem)
Goal: **unique, short (≤7), fast, scalable.**

### 6.1 Approach A — Hash the long URL (MD5/SHA-256, take first 7 chars)
- Simple, but truncation causes **collisions**.
- Birthday paradox: with 3.5T slots you hit ~50% chance of *some* collision after only ~**2 million** URLs (≈ √(2·N·ln2)). Far too early.
- Fixes (append counter `ABC123-1`, use more chars) make codes **longer** and add complexity. → Not ideal.

### 6.2 Approach B — Counter + Base62 ✅ (preferred)
Keep a counter; each new URL gets the next number; encode it in **Base62** (`0-9A-Za-z`). Unique number ⇒ unique code ⇒ **zero collisions**.
```js
encode(125938)  // -> "WlG"   (lecture's "w7c" was illustrative; real value depends on alphabet order)
```
Problem: one global counter is a **bottleneck/single point of failure** across many servers. Solutions:

1. **Range allocation.** Coordinator (ZooKeeper, or a DB row with atomic increment) hands each server a block (server 1: 1–1M, server 2: 1M–2M …). Server generates locally with no coordination; asks for a new block when exhausted. Crash wastes at most one block — fine.
2. **Snowflake-style IDs (Twitter).** 64-bit = **41 bits timestamp (ms) | 10 bits machine id | 12 bits sequence**. Unique without coordination; roughly time-ordered. **[note]** The resulting number is ~63 bits → Base62 gives **~10–11 characters**, longer than the 7-char goal. Use Snowflake when you can accept longer codes; otherwise prefer range allocation (counter stays small).
3. **Pre-generated code pool.** A background service fills Redis with e.g. 1M unused codes; creation just pops one (fastest write path). Cost: extra moving parts; pool must itself be generated uniquely (counter) or random-with-uniqueness-check.

### 6.3 Improvements
- **Start the counter high** (e.g. 62⁵ = 916,132,832 → always 6 chars). Avoids awkward 1–2 char codes (`A`, `AB`).
- **Make codes unguessable.** Sequential codes are enumerable (`w7c` → `w7d`). Scramble before encoding: XOR with a secret then multiply by an odd constant modulo 2ᵏ — a **bijection**, so still collision-free. Keep k = 41 bits so the Base62 code stays ≤ 7 chars (2⁴¹ ≈ 2.2T < 62⁷ ≈ 3.5T).
- **Base58 instead of Base62.** Drop confusable characters (`0 O 1 l I`), like Bitcoin addresses. Fewer combos, better UX when people read/type links.

### 6.4 Custom aliases
Separate path: validate (allowed chars, length, **reserved words** like `api`, `admin`) → check availability → insert directly (no encoding). On conflict return **409**. The generator must **skip codes already claimed as aliases** — check DB before using a generated code, or use a Bloom filter for a fast "definitely not used" test. Many users may want the same alias (`deals`): first one wins.

### 6.5 Abuse at generation level
Rate limit at API **and** watch patterns (thousands of URLs/minute from one source is suspicious). A billion junk URLs would burn a noticeable slice of the namespace.

### 6.6 Summary
| Approach | Collisions | Length | Bottleneck | Verdict |
|---|---|---|---|---|
| Hash + truncate | Yes (birthday) | 7 | None | Avoid |
| Global counter + Base62 | None | Short | Counter | Fine at small scale |
| Counter w/ range allocation | None | Short (6–7) | Coordinator only per block | ✅ best default |
| Snowflake + Base62 | None | ~10–11 | None | OK if length isn't critical |
| Pre-generated pool | None | Short | Pool refill | ✅ fastest writes, more complexity |

## 7. Scaling & caching
Targets: 100K req/s peak → ~99K redirects/s + ~1K creates/s.

### 7.1 Caching layers (reads dominate)
1. **Browser** — not used (we chose 302 on purpose, accepted trade-off).
2. **CDN** — cache the redirect response ~1 hour at the edge. A viral link with 10M clicks/hour mostly never touches origin. CDN logs still give analytics.
3. **Redis/Memcached (app cache)** — key = `short_code`, value = long URL + metadata, TTL ~24 h, **cache-aside** pattern. ~90% hit rate ⇒ DB load drops 10×. Size ≈ 100 GB for 200M hot entries, across several nodes.
4. **Database** — only on cache miss.

**Redirect path:** `CDN → load balancer → redirect server → Redis → database`. Most requests never get past CDN/Redis.
**Create path:** `LB → shortening server → get code (counter/range service) → write DB → (invalidate cache) → return short URL`.

### 7.2 Separate read and write infrastructure
Redirect servers (read-optimised, many) and shortening servers (write, few) scale **independently**. Both stateless behind load balancers (see Section 2 notes), multiple LBs for redundancy.

### 7.3 Scaling the data stores
- **NoSQL:** auto-sharding by key; enable auto-scaling of read/write capacity. Watch **hot keys** (celebrity link) → key salting / spread over partitions, plus edge caching.
- **Postgres analytics:** read replicas, partition tables by date, archive old data to a warehouse (Redshift).

### 7.4 Traffic spikes
Viral tweet = ~10× load. Auto-scaling takes 2–3 min to add instances, so in the gap use **circuit breakers + graceful degradation**: temporarily disable expensive analytics, **keep redirecting**, backfill analytics later from logs.

### 7.5 Global distribution
Regions (US, EU, Asia minimum), each with app servers, cache and DB replicas (DynamoDB Global Tables / Cassandra multi-region). Hard part: **cross-region write conflicts** (two users claim the same alias at the same time). Options: single primary region for writes, or consensus (Paxos/Raft); most services accept eventual consistency and tolerate rare conflicts. Edge compute (Cloudflare Workers, Lambda@Edge) can push popular mappings to the edge and redirect without touching origin — big cost saver.

### 7.6 Analytics at scale
Clicks → **Kafka/Kinesis** → **Spark/Flink** (real-time processing) → **data warehouse** → analytics queries. Completely separates operational (redirect) and analytical workloads, so redirects stay fast.

### 7.7 Rate limiting & abuse
- **Centralised** in Redis (per-server counters are useless: users get spread across servers). Counter per key with sliding or fixed window; reject with 429.
- **DDoS:** Cloudflare / AWS Shield for volumetric attacks.
- Malicious URL checks (blacklist/safe-browsing) at creation.

### 7.8 Monitoring
- **App:** request rate, error rate, latency. **Infra:** CPU, memory, network. **Business:** URLs created/min, redirects/s.
- Alerts: error rate >1% → page on-call; DB latency >100 ms → investigate.
- **Distributed tracing** (Jaeger, AWS X-Ray) to see where time is spent.

### 7.9 Cost optimisation
- Tiered storage: hot (SSD DB) → warm (HDD) → cold (S3). Unused 6 months → cold; unused 2 years → archive/delete.
- Spot instances for analytics, batch jobs, dev.
- Edge redirects for popular links.

## 8. Final architecture
```
                         ┌─────────┐
 Browser ──► CDN (edge) ─┤ cache?  ├─ hit ──► 302 (served at edge)
                         └────┬────┘
                              │ miss
                              ▼
                     Load balancers (redundant)
                       ┌──────┴────────┐
                 Redirect servers   Shortening servers ──► ID service (range allocator / pool)
                       │  (stateless)       │ (stateless)
                       ▼                    ▼
                  Redis cache ◄──────── NoSQL: urls (sharded, replicated, multi-region)
                       │ miss
                       ▼
                  NoSQL: urls
 Redirect servers ──(click event, async)──► Kafka/Kinesis ──► Flink/Spark ──► Warehouse / Postgres analytics
 Postgres: users, billing, analytics   |   Redis: rate limits, cache   |   Monitoring + tracing everywhere
```
Architect mental model from the handout: **don't start by drawing servers.** Start with product behaviour → find the dominant workload (redirects) → isolate the hot path (code lookup + redirect, no heavy sync work) → separate concerns (URL mapping = operational, clicks = event data, users/billing = relational, abuse = policy) → scale each part independently.

## 9. Common mistakes
1. Treating it as plain CRUD — the redirect path is a very high-throughput read path.
2. Hashing the URL and truncating without collision handling.
3. Choosing 301 "for speed" and losing analytics.
4. Storing click count in the URL row → hot partitions.
5. Forgetting custom-alias conflicts and reserved words.
6. Forgetting malicious URLs and spam/namespace exhaustion.
7. Processing analytics synchronously during the redirect.
8. Forgetting expiry, archival and long-term storage cost.
9. Assuming cache solves everything — viral links still make hot keys and CDN/origin pressure.
10. Ignoring cross-region write conflicts (custom aliases).

## 10. Interview checklist (say these out loud)
- [ ] Clarify requirements + scale (100M/month, 100:1, 100K peak, ≤7 chars, <100 ms, 99.9%).
- [ ] State the dominant workload: **reads**; hot path = redirect.
- [ ] API: `POST /shorten`, `GET /{code}` (302 + why), `GET /stats`, error codes, versioning, auth, rate limits.
- [ ] DB: NoSQL for mapping, SQL for users/analytics; schema; indexes; soft delete; no click count in main row.
- [ ] Code generation: why hashing collides (birthday), counter + Base62, range allocation / Snowflake / pre-generated pool, custom aliases.
- [ ] Caching: CDN → Redis (cache-aside) → DB; sizing via 80/20.
- [ ] Scaling: read/write split, stateless servers, hot keys, multi-region, async analytics via Kafka.
- [ ] Reliability: circuit breakers, graceful degradation, backups, replication.
- [ ] Abuse: centralised rate limiting, URL blacklist, DDoS protection.
- [ ] Cost: tiered storage, spot instances, edge redirects.

## 11. Code
All in [`code/url-shortener/`](code/url-shortener/):
| File | What it shows | Status |
|---|---|---|
| `base62.js` | Base62 encode/decode (`encode(125938)` → `WlG`, 62⁷ = 3,521,614,606,208) | Run ✅ |
| `id-generators.js` | Range allocator, Snowflake (10k unique IDs), reversible scramble (100k collision-free) | Run ✅ |
| `server.js` | Express API: validate URL, alias checks (409), 302 redirect, Redis cache-aside, rate limit (429), async click events to a Redis stream | Syntax-checked only (needs Redis + `npm i express ioredis`; DB is an in-memory `Map` standing in for DynamoDB) |

Core idea in 12 lines:
```js
const { encode } = require("./base62");

// create
let code = custom_alias || encode(nextIdFromRangeAllocator());   // unique ⇒ no collision
db.put(code, { long_url, expires_at, active: true }, { ifNotExists: true }); // 409 if alias taken

// redirect (hot path)
let rec = await redis.get(code);                 // 1. cache
if (!rec) { rec = db.get(code); redis.set(code, rec, "EX", 86400); } // 2. DB + populate
if (!rec || !rec.active || expired(rec)) return 404;
queue.push({ code, ua, ref, ip });               // 3. analytics async, never block
return redirect(302, rec.long_url);              // 4. 302 keeps analytics
```

---
**One-line summary:** a URL shortener is a read-heavy key-value lookup. Generate unique short codes with counter + Base62, cache aggressively (CDN → Redis), keep redirects light by pushing analytics to a queue, and use 302 so every click is counted.
