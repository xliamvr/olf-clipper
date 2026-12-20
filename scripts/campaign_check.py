#!/usr/bin/env python3
"""Validate a clip-campaign brief and check deliverables against it.

Stdlib only. The campaign.json is filled from the ACTUAL brief Liam
received (never invented); this script turns it into a numbered
checklist and refuses to pass a brief or caption that would get a clip
rejected: missing required hashtag/mention/link/credit, impossible
duration band, missing watermark/disclosure the brief demands, an
account that is not named, or a submit deadline nobody computed.

campaign.json shape (see references/contoh-campaign.json):
  {
    "platform": "MotionClip",
    "brand": "NamaBrand",
    "accounts": ["@akun.tiktok"],
    "duration_min": 20, "duration_max": 60,
    "required_hashtags": ["#brand", "#campaign"],
    "required_mentions": ["@brand"],
    "required_links": ["https://..."],
    "credit_line": "Sumber: ...",
    "watermark": "BRAND",              // or null
    "disclosure": "Konten berbayar",   // or null; only if brief asks
    "exclusive": true,
    "submit_deadline_minutes": 30,     // after posting; or null
    "timezone": "Asia/Jakarta"
  }

Usage:
  campaign_check.py check campaign.json [--checklist checklist.md]
  campaign_check.py caption campaign.json caption.txt
  campaign_check.py deadline campaign.json --posted "2026-12-20 19:05"
Exit code 0 = pass, 1 = errors found (warnings do not fail).
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def load_campaign(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("campaign.json must be a JSON object")
    return data


def validate(c: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    if not str(c.get("platform", "")).strip():
        errors.append("platform kosong: isi nama platform campaign dari brief")
    accounts = c.get("accounts")
    if not isinstance(accounts, list) or not [a for a in accounts if str(a).strip()]:
        errors.append("accounts kosong: akun posting wajib disebut (clip dari akun "
                      "yang tidak terdaftar biasanya ditolak)")
    dmin, dmax = c.get("duration_min"), c.get("duration_max")
    if not isinstance(dmin, (int, float)) or not isinstance(dmax, (int, float)):
        errors.append("duration_min/duration_max wajib angka detik dari brief")
    elif dmin <= 0 or dmax <= dmin:
        errors.append(f"rentang durasi tidak masuk akal: {dmin}-{dmax} detik")
    elif dmax > 180:
        warnings.append(f"duration_max {dmax}s panjang untuk clip vertikal; cek brief lagi")
    for field, prefix in (("required_hashtags", "#"), ("required_mentions", "@")):
        items = c.get(field, [])
        if items is None:
            items = []
        if not isinstance(items, list):
            errors.append(f"{field} harus list")
            continue
        for item in items:
            if not str(item).startswith(prefix) or " " in str(item):
                errors.append(f"{field} item tidak valid: {item!r} (harus diawali {prefix}, tanpa spasi)")
    links = c.get("required_links") or []
    if not isinstance(links, list):
        errors.append("required_links harus list")
    else:
        for link in links:
            if not re.match(r"https?://\S+$", str(link)):
                errors.append(f"required_links bukan URL valid: {link!r}")
    if not str(c.get("credit_line", "")).strip():
        errors.append("credit_line kosong: setiap clip wajib kredit sumber/brand "
                      "persis seperti brief")
    if c.get("watermark") is not None and not str(c["watermark"]).strip():
        errors.append("watermark diisi tapi kosong: isi teksnya atau null")
    if c.get("disclosure") is not None and not str(c["disclosure"]).strip():
        errors.append("disclosure diisi tapi kosong: isi teksnya atau null")
    if not isinstance(c.get("exclusive"), bool):
        warnings.append("exclusive belum ditentukan (true/false): tanya brief, "
                        "ini menentukan boleh multi-posting atau tidak")
    deadline = c.get("submit_deadline_minutes")
    if deadline is not None and (not isinstance(deadline, (int, float)) or deadline <= 0):
        errors.append("submit_deadline_minutes harus angka menit positif atau null")
    tz = c.get("timezone", "Asia/Jakarta")
    try:
        ZoneInfo(str(tz))
    except (ZoneInfoNotFoundError, ValueError):
        errors.append(f"timezone tidak dikenal: {tz!r}")
    if not (c.get("required_hashtags") or c.get("required_mentions")
            or c.get("required_links")):
        warnings.append("tidak ada hashtag/mention/link wajib: pastikan memang "
                        "brief tidak mensyaratkannya")
    return errors, warnings


def checklist_lines(c: dict) -> list[str]:
    lines = [f"# Checklist campaign: {c.get('platform', '?')}"
             + (f" — {c['brand']}" if c.get("brand") else ""), ""]
    n = 0

    def add(text):
        nonlocal n
        n += 1
        lines.append(f"{n}. [ ] {text}")

    add(f"Posting hanya dari akun: {', '.join(c.get('accounts') or ['?'])}")
    add(f"Durasi clip {c.get('duration_min')}-{c.get('duration_max')} detik, 1080x1920")
    if c.get("watermark"):
        add(f"Watermark \"{c['watermark']}\" tampil di clip (render --watermark)")
    if c.get("disclosure"):
        add(f"Disclosure \"{c['disclosure']}\" di detik awal (render --disclosure)")
    add(f"Kredit persis: {c.get('credit_line', '?')}")
    for tag in c.get("required_hashtags") or []:
        add(f"Caption mengandung {tag}")
    for mention in c.get("required_mentions") or []:
        add(f"Caption mengandung mention {mention}")
    for link in c.get("required_links") or []:
        add(f"Caption mengandung link {link}")
    if c.get("exclusive") is True:
        add("Eksklusif: clip ini TIDAK diposting ke platform/akun lain")
    elif c.get("exclusive") is False:
        add("Multi-posting diizinkan brief (varian platform boleh)")
    if c.get("submit_deadline_minutes"):
        add(f"Submit link maksimal {c['submit_deadline_minutes']} menit setelah "
            f"posting (hitung: campaign_check.py deadline)")
    add("Cek arsip anti-dobel sebelum render, tambah arsip sesudahnya")
    add("QA gate PASS dan frame awal/tengah/akhir dilihat sendiri")
    return lines


def check_caption(c: dict, caption: str) -> list[str]:
    errors = []
    low = caption.lower()
    for tag in c.get("required_hashtags") or []:
        if tag.lower() not in low:
            errors.append(f"caption kehilangan hashtag wajib {tag}")
    for mention in c.get("required_mentions") or []:
        if mention.lower() not in low:
            errors.append(f"caption kehilangan mention wajib {mention}")
    for link in c.get("required_links") or []:
        if link not in caption:
            errors.append(f"caption kehilangan link wajib {link}")
    credit = str(c.get("credit_line", "")).strip()
    if credit and credit.lower() not in low:
        errors.append(f"caption kehilangan kredit wajib: {credit!r}")
    return errors


def cmd_check(args) -> int:
    c = load_campaign(args.campaign)
    errors, warnings = validate(c)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    if errors:
        print(f"FAIL: {len(errors)} error, {len(warnings)} warning — brief belum siap render")
        return 1
    lines = checklist_lines(c)
    out = args.checklist or "checklist.md"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"PASS: campaign valid ({len(warnings)} warning), checklist -> {out}")
    print("\n".join(lines))
    return 0


def cmd_caption(args) -> int:
    c = load_campaign(args.campaign)
    errors, _ = validate(c)
    if errors:
        for e in errors:
            print(f"error: {e}")
        print("FAIL: campaign.json sendiri belum valid, perbaiki dulu")
        return 1
    with open(args.caption_file, encoding="utf-8") as fh:
        caption = fh.read()
    errors = check_caption(c, caption)
    for e in errors:
        print(f"error: {e}")
    if errors:
        print(f"FAIL: caption belum memenuhi brief ({len(errors)} kekurangan)")
        return 1
    print("PASS: caption mengandung semua hashtag/mention/link/kredit wajib")
    return 0


def cmd_deadline(args) -> int:
    c = load_campaign(args.campaign)
    minutes = c.get("submit_deadline_minutes")
    if not minutes:
        print("error: campaign ini tidak punya submit_deadline_minutes di brief",
              file=sys.stderr)
        return 1
    tz = ZoneInfo(str(c.get("timezone", "Asia/Jakarta")))
    posted = None
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            posted = datetime.strptime(args.posted, fmt).replace(tzinfo=tz)
            break
        except ValueError:
            continue
    if posted is None:
        print("error: --posted formatnya \"YYYY-MM-DD HH:MM\"", file=sys.stderr)
        return 1
    limit = posted + timedelta(minutes=float(minutes))
    print(f"posting : {posted.strftime('%Y-%m-%d %H:%M %Z')}")
    print(f"deadline: {limit.strftime('%Y-%m-%d %H:%M %Z')} "
          f"({minutes} menit setelah posting) — submit sebelum jam ini")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="validate campaign.json, write checklist.md")
    p.add_argument("campaign")
    p.add_argument("--checklist", help="checklist output path (default checklist.md)")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("caption", help="verify a caption file against the brief")
    p.add_argument("campaign")
    p.add_argument("caption_file")
    p.set_defaults(fn=cmd_caption)
    p = sub.add_parser("deadline", help="compute the submit deadline from post time")
    p.add_argument("campaign")
    p.add_argument("--posted", required=True, help='"YYYY-MM-DD HH:MM" local time')
    p.set_defaults(fn=cmd_deadline)
    args = parser.parse_args()
    try:
        return args.fn(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
