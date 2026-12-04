# Demo: The Disappearing Speed (connection pool leak)

A reconstruction built for teaching. It is not data from a real incident.

## Install
- Python 3.10 or newer (python.org). On Windows tick "Add Python to PATH".
- In this folder:

      python -m venv .venv
      source .venv/bin/activate        # Windows: .venv\Scripts\activate
      pip install -r requirements.txt

No database server, Docker or internet needed once installed. Port 5000 must be
free.