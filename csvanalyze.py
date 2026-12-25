import csv
from datetime import datetime, timedelta, timezone

LOG_FILE = "wiki_monitor.csv"
TZ_OFFSET_HOURS = 3  # Moscow time (UTC+3)
MIN_OUTAGE_SECONDS = 2


def parse_bool(val: str) -> bool:
  return val.strip().lower() == "true"


def format_duration(seconds: int) -> str:
  mins, secs = divmod(seconds, 60)
  hours, mins = divmod(mins, 60)
  if hours > 0:
    return f"{hours}h {mins}m {secs}s"
  return f"{mins}m {secs}s"


def analyze():
  local_tz = timezone(timedelta(hours=TZ_OFFSET_HOURS))

  total_checks = 0
  wiki_ok_count = 0
  local_net_fails = 0
  latencies = []

  outages = []
  current_outage = None

  with open(LOG_FILE, mode="r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
      total_checks += 1
      dt_utc = datetime.strptime(
          row["timestamp_utc"], "%Y-%m-%d %H:%M:%S"
      ).replace(tzinfo=timezone.utc)
      dt_local = dt_utc.astimezone(local_tz)

      wiki_ok = parse_bool(row["wiki_ok"])
      internet_ok = parse_bool(row["internet_ok"])
      status = row["wiki_status"]
      latency = float(row["wiki_latency_ms"])

      if wiki_ok:
        wiki_ok_count += 1
        latencies.append(latency)
        if current_outage is not None:
          outages.append(current_outage)
          current_outage = None
      else:
        if not internet_ok:
          local_net_fails += 1
          if current_outage is not None:
            outages.append(current_outage)
            current_outage = None
          continue

        if current_outage is None:
          current_outage = {
              "start": dt_local,
              "end": dt_local,
              "count": 1,
              "reasons": {status},
          }
        else:
          current_outage["end"] = dt_local
          current_outage["count"] += 1
          current_outage["reasons"].add(status)

  if current_outage is not None:
    outages.append(current_outage)

  valid_outages = [o for o in outages if o["count"] >= MIN_OUTAGE_SECONDS]

  print("=" * 65)
  print("WIKIPEDIA AVAILABILITY REPORT")
  print("=" * 65)
  print(f"Total checks:          {total_checks}")
  if total_checks > 0:
    uptime = (wiki_ok_count / (total_checks - local_net_fails)) * 100
    print(f"Uptime (excl. local):  {uptime:.3f}%")
  print(f"Local ISP drops:       {local_net_fails}s")

  if latencies:
    avg_lat = sum(latencies) / len(latencies)
    print(
        f"Latency (OK):          avg {avg_lat:.2f} ms | min"
        f" {min(latencies):.2f} ms | max {max(latencies):.2f} ms"
    )

  print("-" * 65)
  print(
      f"DETECTED BLOCKS / OUTAGES (>= {MIN_OUTAGE_SECONDS}s):"
      f" {len(valid_outages)}"
  )
  print("-" * 65)

  if not valid_outages:
    print("No blocks detected in the logged period.")
  else:
    for idx, o in enumerate(valid_outages, 1):
      duration_sec = int((o["end"] - o["start"]).total_seconds()) + 1
      reasons_str = ", ".join(o["reasons"])
      start_str = o["start"].strftime("%Y-%m-%d %H:%M:%S")
      end_str = o["end"].strftime("%H:%M:%S")
      print(
          f"#{idx:<2} | {start_str} -> {end_str} |"
          f" {format_duration(duration_sec):<10} | {reasons_str}"
      )
  print("=" * 65)


if __name__ == "__main__":
  analyze()
