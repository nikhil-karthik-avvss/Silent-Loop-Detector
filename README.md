# Silent Loop Detector

A small Flask dashboard that sniffs live IP traffic with Scapy and flags
possible **silent routing loops**: flows whose TTL jumps unexpectedly between
consecutive packets in a short time window.

## How it works

`detector.py` captures packets on a chosen network interface. For every
`(src, dst)` flow it compares the TTL and arrival time with the previous packet:

- A packet is **suspect** if the TTL changed by `>= 2` within `3.0` seconds.
- After `3` suspect packets in one flow, a warning is printed to the console.
- Every packet after a flow's first is appended to `data/loop_log.csv`
  (`timestamp,src,dst,ttl_change,time_diff,suspect`).

`app.py` serves the dashboard and a JSON API that reads the CSV with pandas.

## Project structure

```
app.py              Flask app and routes
detector.py         Scapy sniffer and loop heuristic
templates/index.html  Dashboard page
static/             styles.css, chart.js
data/loop_log.csv   Packet log (created automatically)
requirements.txt
```

## Requirements

- Python 3.9+
- Packet capture needs root/administrator privileges
  (and Npcap on Windows, libpcap on Linux/macOS)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
sudo .venv/bin/python app.py
```

Open http://localhost:5000, pick an interface, and click **Start Capture**.
The server binds to `0.0.0.0` with Flask debug mode on, so only run it on
trusted networks.

## API

| Route         | Method | Description                                            |
|---------------|--------|--------------------------------------------------------|
| `/`           | GET    | Dashboard                                              |
| `/start`      | POST   | Start capture; form field `interface`                  |
| `/stop`       | GET    | Stop capture                                           |
| `/data`       | GET    | Last 25 packets, summary stats, last 30 TTL-change points |

## Configuration

Edit the constants at the top of `detector.py`:
`THRESHOLD_TTL_CHANGE`, `TIME_WINDOW`, `SUSPECT_LIMIT`, `LOG_FILE`.

## Known issues

- `templates/index.html` links `style.css`, but the file is `static/styles.css`,
  so the stylesheet does not load. Rename one to match the other.
- `static/chart.js` is empty, so the dashboard's chart and live polling
  logic are not implemented yet.
- Debug mode with the reloader can start the app twice; use `debug=False`
  when capturing.
