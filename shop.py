"""Tiny checkout API with a deliberate connection leak. Demo code only."""
import logging, sys, time
from flask import Flask, jsonify, request
from sqlalchemy import create_engine, text
from sqlalchemy.exc import TimeoutError as PoolTimeout
from sqlalchemy.pool import QueuePool

FIXED = "--fixed" in sys.argv
engine = create_engine("sqlite:///shop.db", poolclass=QueuePool, pool_size=10,
                       max_overflow=0, pool_timeout=1,
                       connect_args={"check_same_thread": False})
app = Flask(__name__)
failed_checkouts = []  # kept "for debugging": this is what keeps connections alive


def run_checkout(conn, coupon):
    conn.execute(text("SELECT 1"))
    time.sleep(0.02)  # simulated query work
    if coupon == "EXPIRED":
        raise ValueError("coupon expired")


@app.get("/checkout")
def checkout():
    coupon = request.args.get("coupon", "")
    try:
        if FIXED:
            with engine.connect() as conn:  # always returned to the pool
                run_checkout(conn, coupon)
        else:
            conn = engine.connect()
            try:
                run_checkout(conn, coupon)
            except ValueError:
                failed_checkouts.append(conn)  # BUG: never closed
                raise
            conn.close()
        return jsonify(status="ok")
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except PoolTimeout:
        return jsonify(error="no database connection available"), 503


@app.get("/pool")
def pool():
    return jsonify(in_use=engine.pool.checkedout(), size=engine.pool.size())


if __name__ == "__main__":
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    print("shop running on http://127.0.0.1:5000", "(FIXED)" if FIXED else "(leaky)")
    app.run(host="127.0.0.1", port=5000, threaded=True)
