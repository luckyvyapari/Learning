// Minimal URL shortener: Express + Redis cache-aside + 302 redirects + rate limit.
// npm i express ioredis
const express = require("express");
const Redis = require("ioredis");
const { encode } = require("./base62");
const { Snowflake } = require("./id-generators");

const app = express();
app.use(express.json());
const redis = new Redis();                 // cache + rate-limit counters
const ids = new Snowflake(Number(process.env.MACHINE_ID || 1));
const RESERVED = new Set(["api", "admin", "login", "static", "health"]);
const DB = new Map();                      // stand-in for DynamoDB/Cassandra: shortCode -> record

async function rateLimit(req, res, next) {
  const key = `rl:${req.ip}:${Math.floor(Date.now() / 3600000)}`; // fixed 1-hour window
  const count = await redis.incr(key);
  if (count === 1) await redis.expire(key, 3600);
  const limit = 10;                        // anonymous: 10 / hour
  res.set({ "X-RateLimit-Limit": limit, "X-RateLimit-Remaining": Math.max(0, limit - count) });
  if (count > limit) return res.status(429).set("Retry-After", 3600).json({ error: "Too many requests" });
  next();
}

app.post("/api/v1/shorten", rateLimit, async (req, res) => {
  const { long_url, custom_alias } = req.body;
  let url;
  try { url = new URL(long_url); } catch { return res.status(400).json({ error: "Invalid URL" }); }
  if (!["http:", "https:"].includes(url.protocol)) return res.status(400).json({ error: "Only http/https" });

  let code = custom_alias;
  if (code) {
    if (!/^[A-Za-z0-9_-]{3,30}$/.test(code) || RESERVED.has(code.toLowerCase()))
      return res.status(400).json({ error: "Bad alias" });
    if (DB.has(code)) return res.status(409).json({ error: "Alias taken" });   // real DB: conditional put
  } else {
    do { code = encode(ids.nextId()); } while (DB.has(code));                  // skip codes claimed as aliases
  }

  const now = Date.now();
  const record = { long_url: url.href, created_at: now, expires_at: now + 2 * 365 * 864e5, active: true };
  DB.set(code, record);
  res.status(201).json({ short_url: `https://short.url/${code}`, ...record });
});

app.get("/:code", async (req, res) => {
  const { code } = req.params;
  let rec = JSON.parse((await redis.get(`u:${code}`)) || "null");              // 1) cache
  if (!rec) {
    rec = DB.get(code);                                                        // 2) database on miss
    if (rec) await redis.set(`u:${code}`, JSON.stringify(rec), "EX", 86400);   // 3) populate cache (24h)
  }
  if (!rec || !rec.active || rec.expires_at < Date.now()) return res.status(404).send("Link not found or expired");

  redis.xadd("clicks", "*", "code", code, "ua", req.get("user-agent") || "",   // async analytics: just enqueue,
    "ref", req.get("referer") || "", "ip", req.ip).catch(() => {});            // never block the redirect
  res.redirect(302, rec.long_url);                                             // 302 so every click hits us
});

app.listen(3000, () => console.log("listening on :3000"));
