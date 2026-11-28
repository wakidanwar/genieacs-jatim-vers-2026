#!/usr/bin/env python3
"""Pemeriksa read-only akses remote WAN pada device HG8145V5 tertentu.

Tidak menulis database, tidak mengirim task ke device, tidak membaca/mencetak
kredensial. Dijalankan tiap 30 menit dari /etc/cron.d/genieacs-tree-refresh.
Status device/IP tidak sensitif dicetak ke stdout untuk dicatat cron.
"""

import os
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

DB = os.environ.get("GENIEACS_DB", "genieacs")
LOG = os.environ.get("REMOTE_WAN_CHECK_LOG", "/var/log/genieacs-remote-wan-check.log")
TIMEOUT = float(os.environ.get("REMOTE_WAN_CHECK_TIMEOUT", "3"))
STALE_MINUTES = int(os.environ.get("REMOTE_WAN_CHECK_STALE_MINUTES", "10"))
MAX_LOG_BYTES = 2_000_000
KEEP_LINES = 500

# Device yang sudah dibuka akses remote WAN-nya. Tambahkan ID di sini bila ada
# device HG8145V5 lain yang akan dipantau.
DEVICES = [
    "00259E-HG8145V5-48575443E29FFFAC",
    "00259E-HG8145V5-48575443DED3A5AC",
    "00259E-HG8145V5-485754438ED729AE",
]
PORTS = (22, 23, 80)

ACL = "InternetGatewayDevice.X_HW_Security.AclServices."
FORCE_CLOSE = (
    "InternetGatewayDevice.X_HW_FeatureList.BBSPCustomization.WanAccessForceCloseEnable"
)

QUERY = r"""
var ids = %s;
ids.forEach(function(id) {
  var d = db.devices.findOne({_id: id});
  if (!d) { print(id + "|MISSING|||||0|0|-"); return; }
  function g(p) {
    var o = d;
    p.split(".").forEach(function(k) { o = o && typeof o === "object" ? o[k] : undefined; });
    return o && typeof o === "object" && ("_value" in o) ? String(o._value) : "-";
  }
  var ips = [];
  (function w(o) {
    if (!o || typeof o !== "object") return;
    Object.keys(o).forEach(function(k) {
      var x = o[k];
      if (x && typeof x === "object" && ("_value" in x)) {
        if (k === "ExternalIPAddress" && /^\d+\.\d+\.\d+\.\d+$/.test(String(x._value))) {
          if (ips.indexOf(String(x._value)) < 0) ips.push(String(x._value));
        }
      } else if (k.charAt(0) !== "_") {
        w(x);
      }
    });
  })(d);
  print([
    id,
    g("%sHTTPWanEnable"),
    g("%sSSHWanEnable"),
    g("%sTELNETWanEnable"),
    g("%s"),
    ips.join(","),
    db.tasks.countDocuments({device: id}),
    db.faults.countDocuments({device: id}),
    d._lastInform ? d._lastInform.toISOString() : "-"
  ].join("|"));
});
""" % (
    repr(DEVICES).replace("'", '"'),
    ACL,
    ACL,
    ACL,
    FORCE_CLOSE,
)


def rotate_log() -> None:
    try:
        if os.path.getsize(LOG) <= MAX_LOG_BYTES:
            return
        with open(LOG, encoding="utf-8", errors="replace") as handle:
            lines = handle.readlines()[-KEEP_LINES:]
        tmp = LOG + ".tmp"
        with open(tmp, "w", encoding="utf-8") as handle:
            handle.writelines(lines)
        os.replace(tmp, LOG)
        os.chmod(LOG, 0o640)
    except OSError:
        pass


def query_state() -> list:
    out = subprocess.check_output(
        ["mongosh", DB, "--quiet", "--eval", QUERY], text=True, timeout=60
    )
    return [line.strip() for line in out.splitlines() if line.strip()]


def mask_ip(ip: str) -> str:
    parts = ip.split(".")
    return ".".join(parts[:3] + ["*"]) if len(parts) == 4 else "<ip>"


def port_open(ip: str, port: int) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=TIMEOUT):
            return True
    except OSError:
        return False


def http_ok(ip: str) -> bool:
    try:
        with urllib.request.urlopen(f"http://{ip}/", timeout=TIMEOUT) as response:
            return response.status < 500
    except urllib.error.HTTPError as error:
        return error.code < 500
    except (OSError, ValueError):
        return False


def parse_ts(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def main() -> int:
    rotate_log()
    stamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    rows = query_state()
    if len(rows) != len(DEVICES):
        print(f"{stamp} FAIL parser: dapat {len(rows)} baris, expected {len(DEVICES)}")
        return 1

    failed = False
    for row in rows:
        fields = row.split("|")
        if len(fields) != 9:
            failed = True
            print(f"{stamp} FAIL parser device={fields[0] if fields else '-'}")
            continue
        (device, http, ssh, telnet, force, ips_raw, tasks, faults, inform) = fields
        problems = []
        if device == "MISSING":
            print(f"{stamp} FAIL device={device} problem=device_tidak_ada")
            failed = True
            continue
        for name, value, expected in (
            ("HTTP", http, "true"),
            ("SSH", ssh, "true"),
            ("TELNET", telnet, "true"),
            ("forceClose", force, "false"),
        ):
            if value != expected:
                problems.append(f"{name}={value}")
        if tasks != "0":
            problems.append(f"tasks={tasks}")
        if faults != "0":
            problems.append(f"faults={faults}")
        ts = parse_ts(inform)
        if ts is None or datetime.now(timezone.utc) - ts > timedelta(minutes=STALE_MINUTES):
            problems.append("inform_lama")

        ips = [ip for ip in ips_raw.split(",") if ip]
        if not ips:
            problems.append("tanpa_ip_wan")
        else:
            reachable = []
            detail = []
            for ip in ips:
                closed = [str(port) for port in PORTS if not port_open(ip, port)]
                web = http_ok(ip)
                if not closed and web:
                    reachable.append(ip)
                else:
                    detail.append(
                        f"{mask_ip(ip)}:port_tutup={','.join(closed) or '-'},http={'ok' if web else 'gagal'}"
                    )
            if not reachable:
                problems.append("; ".join(detail))

        if problems:
            failed = True
            print(f"{stamp} FAIL device={device} problem={'; '.join(problems)}")
        else:
            print(f"{stamp} OK device={device} ip={','.join(mask_ip(ip) for ip in ips)}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
