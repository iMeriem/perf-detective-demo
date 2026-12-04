"""Small load generator: python loadtest.py --bad 0   |   --bad 2"""
import argparse, random, threading, time
import requests

URL = "http://127.0.0.1:5000"
p = argparse.ArgumentParser()
p.add_argument("--bad", type=float, default=0, help="%% of requests with an expired coupon")
p.add_argument("--users", type=int, default=8)
p.add_argument("--seconds", type=int, default=30)
a = p.parse_args()

results, lock = [], threading.Lock()
end = time.time() + a.seconds


def user():
    s = requests.Session()
    while time.time() < end:
        coupon = "EXPIRED" if random.random() * 100 < a.bad else "WELCOME"
        t = time.time()
        try:
            code = s.get(f"{URL}/checkout", params={"coupon": coupon}, timeout=5).status_code
        except requests.RequestException:
            code = 0
        with lock:
            results.append((code, (time.time() - t) * 1000))
        time.sleep(0.05)


threads = [threading.Thread(target=user, daemon=True) for _ in range(a.users)]
for t in threads:
    t.start()
print(f"{'sec':>4} {'req/s':>6} {'failed':>7} {'p95 ms':>7} {'pool in use':>12}")
seen = 0
for sec in range(1, a.seconds + 1):
    time.sleep(1)
    with lock:
        batch = results[seen:]
        seen = len(results)
    lat = sorted(ms for _, ms in batch)
    p95 = lat[int(len(lat) * 0.95)] if lat else 0
    failed = sum(1 for c, _ in batch if c in (0, 503))
    try:
        st = requests.get(f"{URL}/pool", timeout=2).json()
        used = f"{st['in_use']}/{st['size']}"
    except requests.RequestException:
        used = "?"
    print(f"{sec:>4} {len(batch):>6} {failed:>7} {p95:>7.0f} {used:>12}", flush=True)
for t in threads:
    t.join()
