# Demo: The Disappearing Speed (connection pool leak)

A reconstruction built for teaching. It is not data from a real incident.

## Install (before the conference)
- Python 3.10 or newer (python.org). On Windows tick "Add Python to PATH".
- In this folder:

      python -m venv .venv
      source .venv/bin/activate        # Windows: .venv\Scripts\activate
      pip install -r requirements.txt

No database server, Docker or internet needed once installed. Port 5000 must be
free (on macOS turn off AirPlay Receiver, which uses it).

## Run (two terminals, venv active in both)
| Time | Terminal 1 | Terminal 2 | Say |
|---|---|---|---|
| 0:00 | python shop.py | | "A simple checkout API, pool of 10." |
| 0:30 | | python loadtest.py --bad 0 --seconds 20 | "Happy path only. All green." |
| 1:30 | | python loadtest.py --bad 2 | "Same load, 2% expired coupons." |
| 2:30 | | (watch pool in use climb) | "Who is holding the connections?" |
| 3:15 | show shop.py, the BUG line | | "The error path never closes." |
| 4:00 | Ctrl+C, python shop.py --fixed | python loadtest.py --bad 2 --seconds 20 | "Same traffic, no failures." |

Restart shop.py between rehearsals to empty the pool.
Backup: record a screen video of a full run in case the live demo fails.
