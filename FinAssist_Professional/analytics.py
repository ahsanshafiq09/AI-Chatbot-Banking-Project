"""Pure financial analytics helpers. Monetary amounts remain integer pence."""
from collections import defaultdict
from datetime import date
import csv
import io

def shift_month(month, offset):
    year, number = map(int, month.split("-"))
    year, index = divmod(year * 12 + number - 1 + offset, 12)
    return f"{year:04d}-{index+1:02d}"

def report_months(transactions, today=None):
    current = (today or date.today()).strftime("%Y-%m")
    return sorted({current, *(t["timestamp"][:7] for t in transactions)}, reverse=True)

def summarize(transactions, month):
    """Compute opening/closing balances and category-level cash flows for a month."""
    rows = [t for t in transactions if t["timestamp"][:7] == month]
    opening = sum(t["amount"] for t in transactions if t["timestamp"][:7] < month)
    incoming = [t for t in rows if t["amount"] > 0]
    outgoing = [t for t in rows if t["amount"] < 0]
    inflow = sum(t["amount"] for t in incoming)
    outflow = -sum(t["amount"] for t in outgoing)
    buckets = defaultdict(int)
    counts = defaultdict(int)
    for t in outgoing:
        buckets[t["category"]] -= t["amount"]
        counts[t["category"]] += 1
    spend = [{"category": cat, "amount": value, "count": counts[cat],
              "share": value / outflow if outflow else 0}
             for cat, value in sorted(buckets.items(), key=lambda x: (-x[1], x[0]))]
    return {"month":month, "opening":opening, "inflow":inflow, "outflow":outflow,
            "net":inflow-outflow, "closing":opening+inflow-outflow,
            "transaction_count":len(rows), "incoming_count":len(incoming), "outgoing_count":len(outgoing),
            "average_outflow":outflow / len(outgoing) if outgoing else None,
            "outflow_ratio":outflow / inflow if inflow else None,
            "spend":spend}

def category_comparison(current, previous):
    a = {x["category"]:x for x in current["spend"]}
    b = {x["category"]:x for x in previous["spend"]}
    output = []
    for cat in sorted(set(a) | set(b)):
        now = a.get(cat, {}).get("amount", 0)
        prior = b.get(cat, {}).get("amount", 0)
        output.append({"category":cat, "amount":now, "prior":prior, "change":now-prior,
                       "share":now/current["outflow"] if current["outflow"] else 0,
                       "count":a.get(cat, {}).get("count", 0)})
    return sorted(output, key=lambda row:(-row["amount"],row["category"]))

def waterfall(summary):
    return (["Opening balance", "Money in", "Money out", "Closing balance"],
            ["absolute", "relative", "relative", "total"],
            [summary["opening"], summary["inflow"], -summary["outflow"], 0],
            [summary["opening"], summary["inflow"], -summary["outflow"], summary["closing"]])

def management_csv(summary, previous):
    result = io.StringIO(newline="")
    writer = csv.writer(result)
    writer.writerow(["Month", "Opening balance GBP", "Money in GBP", "Money out GBP", "Net flow GBP", "Closing balance GBP", "Transaction count"])
    for s in (summary, previous):
        writer.writerow([s["month"], *[f"{s[k]/100:.2f}" for k in ("opening","inflow","outflow","net","closing")], s["transaction_count"]])
    writer.writerow([])
    writer.writerow(["Expense category", "Selected month GBP", "Previous month GBP", "Change GBP", "Share percent", "Outgoing transactions"])
    for r in category_comparison(summary, previous):
        writer.writerow([r["category"], *[f"{r[k]/100:.2f}" for k in ("amount","prior","change")], f"{100*r['share']:.2f}", r["count"]])
    return result.getvalue()
