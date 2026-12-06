# Run on the owner's own computer (Instagram is not reachable from the cloud runs):
#   pip install instaloader && python top_reels.py
# Ranks each account's last 80 reels by likes (views are hidden without login). Never log in with @try_manifestation.
import instaloader, itertools, time
L = instaloader.Instaloader()
accounts = ["hothighpriestess"]  # add more accounts here
for user in accounts:
    try:
        p = instaloader.Profile.from_username(L.context, user)
        reels = [x for x in itertools.islice(p.get_posts(), 80) if x.is_video]
        print(f"\n== {user} ({p.followers} followers)")
        for x in sorted(reels, key=lambda x: x.likes or 0, reverse=True)[:10]:
            pct = 100 * (x.likes or 0) / max(p.followers, 1)
            print(f"{x.likes:>8} likes {pct:5.1f}%  {x.comments:>5} comments  {x.date_utc.date()}  "
                  f"https://instagram.com/reel/{x.shortcode}  {(x.caption or '')[:70].replace(chr(10), ' ')}")
    except Exception as e:
        print(f"\n== {user}: failed -> {e}")
    time.sleep(30)
