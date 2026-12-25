import csv
import os
import socket
import ssl
import time
from datetime import datetime, timezone

# Settings
TARGET_HOST = "ru.wikipedia.org"
CONTROL_HOST = "ya.ru"  # Website of tech company whose website is usually available
PORT = 443
TIMEOUT = 3
INTERVAL = 1  # Check every 1 second
LOG_FILE = "wiki_monitor.csv"
USER_AGENT = "WikiAvailabilityMonitor/1.0 (https://github.com/neeitr0n/wikialivecheck)"

latency_len = 0

def check_https(host: str) -> dict:
    start_time = time.perf_counter()
    context = ssl.create_default_context()

    try:
        with socket.create_connection((host, PORT), timeout=TIMEOUT) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:

                request = (
                    f"HEAD / HTTP/1.1\r\n"
                    f"Host: {host}\r\n"
                    f"User-Agent: {USER_AGENT}\r\n"
                    f"Connection: close\r\n\r\n"
                )
                ssock.sendall(request.encode("utf-8"))
                response = ssock.recv(1024).decode("utf-8", errors="ignore")

                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                status_line = response.splitlines()[0] if response else "Empty response" 

                return {"ok": True, "status": status_line, "latency_ms": elapsed_ms}

    except socket.timeout:
        return {
            "ok": False,
            "status": "Timeout (probably shaping or packet drop)",
            "latency_ms": TIMEOUT * 1000,
        }

    except ssl.SSLError as e:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "ok": False,
            "status": f"TLS Error: {e.reason}",
            "latency_ms": elapsed_ms,
        }

    except ConnectionResetError:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "ok": False,
            "status": "Connection Reset (probably connection drop by DPI / TSPU)",
            "latency_ms": elapsed_ms,
        }

    except Exception as e:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "ok": False,
            "status": f"Error: {type(e).__name__} - {e}",
            "latency_ms": elapsed_ms,
        }

def main():
    file_exists = os.path.isfile(LOG_FILE)

    with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "timestamp_utc",
                "wiki_ok",
                "wiki_status",
                "wiki_latency_ms",
                "internet_ok",
            ])

        print(
            f"Monitoring of {TARGET_HOST} launched. Logs: {LOG_FILE}. Press"
            " Ctrl+C to stop it."
        )

        while True:
            now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            wiki_res = check_https(TARGET_HOST)

            internet_ok = True
            if not wiki_res["ok"]:
                control_res = check_https(CONTROL_HOST)
                internet_ok = control_res["ok"]

            row = [
                now,
                wiki_res["ok"],
                wiki_res["status"],
                wiki_res["latency_ms"],
                internet_ok,
            ]

            writer.writerow(row)
            f.flush()

            print(
                f"[{now}] OK: {wiki_res['ok']} | {wiki_res['latency_ms']:7.2f} ms |"
                f" {wiki_res['status']} (Internet: {internet_ok})"
            )

            time.sleep(INTERVAL)

if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("\nMonitoring was stopped.")

