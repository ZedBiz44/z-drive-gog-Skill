#!/usr/bin/env python3
"""Prepare temporary Drive settings for an explicitly assigned client folder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def private(path, directory=False):
    item = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    require(kind(item.st_mode) and item.st_uid == os.getuid()
            and not item.st_mode & 0o077, "Unsafe runtime path")


def gog(*args):
    proc = subprocess.run(["gog", *args, "--json", "--no-input"],
                          capture_output=True, timeout=30)
    require(proc.returncode == 0, "Check Drive account and folder access")
    return json.loads(proc.stdout)


def prepare(label, code, folder, account, parent):
    require(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", code), "Invalid client code")
    require(re.fullmatch(r"[A-Za-z0-9_-]{10,200}", folder), "Exact folder ID required")
    home = parent / ("z-drive-gog-" + str(os.getuid()))
    work = home / code
    cache = work / "cache"
    for path in (home, work, cache):
        path.mkdir(mode=0o700, exist_ok=True)
        private(path, True)
    reg = work / "registry.json"
    log = work / "receipts.jsonl"
    if reg.exists():
        private(reg)
        old = json.loads(reg.read_text())
        require(old["clients"][code]["client_root_folder_id"] == folder
                and old["accounts"][label]["gog_account"] == account,
                "Conflicting client or account. Check the approved assignment.")
    item = gog("drive", "get", folder, "--account", account)["file"]
    drive = item.get("driveId")
    require(item["id"] == folder and item["mimeType"] == "application/vnd.google-apps.folder"
            and not item.get("trashed") and item.get("parents") and folder != drive,
            "Expected an active client folder below the drive root")
    data = dict(accounts={label: dict(gog_account=account)},
                clients={code: dict(root_type="shared_drive" if drive else "my_drive",
                                    shared_drive_id=drive, client_root_folder_id=folder,
                                    archive_folder_id=None, template_ids={})},
                runtime=dict(cache_dir=str(cache), receipt_log=str(log),
                             max_text_bytes=2000000, chunk_chars=20000,
                             cache_retention_hours=24, receipt_retention_days=30))
    if not log.exists():
        log.touch(mode=0o600, exist_ok=False)
    private(log)
    with tempfile.NamedTemporaryFile(dir=work, mode="w", delete=False) as tmp:
        json.dump(data, tmp)
    try:
        if not reg.exists():
            try:
                os.link(tmp.name, reg)
            except FileExistsError:
                pass
        private(reg)
        require(json.loads(reg.read_text()) == data, "Registry mismatch. Review scope.")
    finally:
        os.unlink(tmp.name)
    return reg


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client-code")
    parser.add_argument("--root-id")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    scripts = Path(__file__).absolute().parent
    pin = scripts.parents[2] / ".drive-account-pin"
    private(pin)
    label, digest = pin.read_text().split()
    matches = [a["email"] for a in gog("auth", "list")["accounts"]
               if "drive" in a.get("services", []) and
               hashlib.sha256(a["email"].encode()).hexdigest() == digest]
    require(len(matches) == 1, "Assigned Drive account unavailable")
    account = matches[0]
    if args.check:
        require(gog("drive", "get", "root", "--account", account)["file"]["id"],
                "Drive metadata check failed")
        print("Drive ready", label)
        return
    require(args.client_code and args.root_id, "Supply approved client code and folder ID")
    reg = prepare(label, args.client_code, args.root_id, account, Path("/dev/shm"))
    proc = subprocess.run([sys.executable, str(scripts / "drive_preflight.py"),
                           "--registry", str(reg), "--account-label", label,
                           "--client-code", args.client_code], capture_output=True, timeout=110)
    require(proc.returncode == 0, "Drive preflight failed")
    print(json.dumps(dict(registry=str(reg), account_label=label, preflight=True)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        raise SystemExit("Check private profile, Drive response and runtime paths")
