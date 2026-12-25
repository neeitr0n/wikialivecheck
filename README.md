# WikiAvailabilityMonitor

A lightweight Python utility for monitoring HTTPS availability and connection latency of Russian Wikipedia (`ru.wikipedia.org`).

## Background

In December 2026, network monitoring projects and users reported recurring, short-term disruptions in access to Wikipedia across Russia. According to technical measurements, access to the encyclopedia intermittently degrades or drops roughly every two hours for periods ranging from several minutes to half an hour.

Because these interruptions are periodic and can resemble standard ISP routing issues or temporary server load, this script is designed to log connection anomalies over time and distinguish target-specific filtering (timeouts, TLS errors, or TCP connection resets) from general local internet outages.

## How It Works

1. Sends an HTTPS `HEAD` request to `ru.wikipedia.org` over port `443` using Python's built-in `socket` and `ssl` modules.
2. Measures round-trip latency and records the HTTP status line or specific network exception (`Timeout`, `SSLError`, `ConnectionResetError`).
3. If the target host fails to respond, performs a fallback check against a control host (`ya.ru`) to verify whether local internet connectivity is intact.
4. Appends timestamped results (UTC) to a local CSV file (`wiki_monitor.csv`).

## Requirements

- Python 3.7+
- Standard library only (no external dependencies required)

## Usage

Clone the repository and run the script directly:

```bash
git clone https://github.com/neeitr0n/wikialivecheck
cd wikialivecheck
python wikialive.py
```

Press `Ctrl+C` to stop monitoring.

## Output Format

Results are logged to `wiki_monitor.csv` with the following columns:

| Column | Description |
| :--- | :--- |
| `timestamp_utc` | Check timestamp in `YYYY-MM-DD HH:MM:SS` (UTC) format |
| `wiki_ok` | Boolean indicating whether the HTTPS request succeeded |
| `wiki_status` | HTTP response status line or captured error type |
| `wiki_latency_ms` | Total connection and response time in milliseconds |
| `internet_ok` | Boolean indicating general connectivity based on the control host |

### Example Console Output

```text
Monitoring of ru.wikipedia.org launched. Logs: wiki_monitor.csv. Press Ctrl+C to stop it.
[2026-12-25 12:00:01] OK: True |  142.35 ms | HTTP/1.1 200 OK (Internet: True)
[2026-12-25 12:20:05] OK: False | 3000.00 ms | Timeout (probably shaping or packet drop) (Internet: True)
```

## License

MIT
