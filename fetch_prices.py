"""ดึงราคาหุ้นตามรายการใน symbols.txt แล้วเขียนลง prices.csv"""
import csv
import sys
from datetime import datetime, timedelta, timezone

import yfinance as yf

TH = timezone(timedelta(hours=7))


def quote(sym):
    t = yf.Ticker(sym)
    h = t.history(period="7d", interval="1d")[["Open", "Close"]].dropna()
    if len(h) < 2:
        raise ValueError("ข้อมูลราคาไม่พอ")
    opn = float(h["Open"].iloc[-1])
    price, prev = float(h["Close"].iloc[-1]), float(h["Close"].iloc[-2])
    change = price - prev
    pct = change / prev * 100 if prev else 0.0
    try:
        cur = t.fast_info.get("currency") or ""
    except Exception:
        cur = ""
    return [sym, round(opn, 2), round(price, 2), round(prev, 2), round(change, 2), round(pct, 2), cur,
            h.index[-1].strftime("%Y-%m-%d")]


def main():
    syms = [s.strip() for s in open("symbols.txt", encoding="utf-8") if s.strip()]
    rows, failed = [], []
    for s in syms:
        try:
            rows.append(quote(s))
        except Exception as e:  # noqa: BLE001
            failed.append(f"{s}: {e}")
    if not rows:
        sys.exit("ดึงราคาไม่ได้เลย ไม่แก้ไฟล์เดิม: " + "; ".join(failed))
    stamp = datetime.now(TH).strftime("%Y-%m-%d %H:%M")
    with open("prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "open", "price", "prev_close", "change", "pct", "currency", "price_date", "fetched_at"])
        for r in rows:
            w.writerow(r + [stamp])
    for m in failed:
        print("ข้าม", m)


if __name__ == "__main__":
    main()
