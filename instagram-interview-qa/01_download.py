"""Step 1: list all videos on the profile and download them (resumable).
Usage: python 01_download.py [--limit N] [--cookies-from-browser chrome]
"""
import argparse, json, time, random, requests
import instaloader
from config import *

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="max videos (0 = all)")
    ap.add_argument("--url", help="download just this reel URL/shortcode (adds it to the library)")
    ap.add_argument("--new-only", type=int, default=0, metavar="N",
                    help="sync mode: stop after N consecutive already-downloaded videos (feed is newest-first)")
    ap.add_argument("--login", help="IG username to login (only if anonymous gets blocked)")
    args = ap.parse_args()

    L = instaloader.Instaloader(quiet=True, download_pictures=False, save_metadata=False)
    if args.login:
        L.load_session_from_file(args.login)  # run `instaloader -l USER` once first
    posts = json.loads(POSTS_JSON.read_text()) if POSTS_JSON.exists() else {}
    if args.url:
        code = args.url.rstrip("/").split("/")[-1]
        feed = [instaloader.Post.from_shortcode(L.context, code)]
    else:
        feed = instaloader.Profile.from_username(L.context, USERNAME).get_posts()
    n = known_streak = seen = 0
    last_seen = None
    failed_walk = None
    it = iter(feed)
    while True:
        try:
            post = next(it)
        except StopIteration:
            break
        except Exception as e:  # feed listing broke: say so loudly, never "done" silently
            failed_walk = f"{type(e).__name__}: {str(e)[:200]}"
            print(f"[FEED ERROR] listing stopped after {seen} posts (last {last_seen}): {failed_walk}", flush=True)
            break
        seen += 1
        last_seen = f"{post.shortcode} {post.date_utc:%Y-%m-%d}"
        if seen % 20 == 0:
            print(f"[scan] {seen} posts seen, now at {last_seen}", flush=True)
        if not post.is_video:
            continue
        code = post.shortcode
        out = VIDEOS / f"{code}.mp4"
        meta = posts.setdefault(code, {})
        meta.update(shortcode=code, url=f"https://www.instagram.com/reel/{code}/",
                    date=post.date_utc.isoformat(), caption=post.caption or "",
                    duration=post.video_duration or meta.get("duration"))
        if out.exists() and out.stat().st_size > 0:
            known_streak += 1
            if args.new_only and known_streak >= args.new_only:
                print(f"sync: {known_streak} known videos in a row, stopping"); break
            continue
        known_streak = 0
        try:
            with requests.get(post.video_url, stream=True, timeout=60) as r:
                r.raise_for_status()
                tmp = out.with_suffix(".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                tmp.rename(out)
            print(f"[ok] {code} {post.date_utc:%Y-%m-%d}", flush=True)
        except Exception as e:
            print(f"[fail] {code}: {e}", flush=True)
        POSTS_JSON.write_text(json.dumps(posts, indent=1, ensure_ascii=False))
        n += 1
        if args.limit and n >= args.limit:
            break
        time.sleep(random.uniform(2, 5))  # be polite, avoid rate limit
    POSTS_JSON.write_text(json.dumps(posts, indent=1, ensure_ascii=False))
    print(f"scanned {seen} posts, oldest seen {last_seen}", flush=True)
    print(f"done. {len(posts)} videos known, {len(list(VIDEOS.glob('*.mp4')))} downloaded")
    if failed_walk:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
