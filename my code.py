"""GreenCity - Waste Management & Recycling Monitoring System"""
import csv
import json
import os
from datetime import datetime

import matplotlib.pyplot as plt

TYPES = ["Plastic", "Paper", "Metal", "Glass", "Organic"]
LOW_RATE = 40  
records = {}   
transactions = []  

FOLDER = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(FOLDER, "collection_records.csv")
JSON_FILE = os.path.join(FOLDER, "recycling_transactions.json")
AREA_REPORT = os.path.join(FOLDER, "area_report.txt")
ENV_REPORT = os.path.join(FOLDER, "environment_report.txt")
FIELDS = ["id", "area", "type", "qty", "date", "status", "recycled"]


def log_transaction(rid):
    r = records[rid]
    transactions.append({
        "id": rid, "area": r["area"], "type": r["type"],
        "recycled_kg": r["recycled"],
        "recorded_on": datetime.now().strftime("%d-%m-%Y %H:%M:%S")})


def add(rid, area, wtype, qty, date, status="Collected", recycled=0.0):
    records[rid] = {"area": area, "type": wtype, "qty": qty, "date": date,
                    "status": status, "recycled": recycled}
    if recycled:
        log_transaction(rid)


def load_sample_data():
    add("R001", "Indiranagar", "Plastic", 120, "20-12-2026", recycled=80)
    add("R002", "Koramangala", "Organic", 200, "20-12-2026", recycled=60)
    add("R003", "Jayanagar", "Paper", 90, "21-12-2026", recycled=70)
    add("R004", "Whitefield", "Metal", 150, "21-12-2026", recycled=45)
    add("R005", "Indiranagar", "Glass", 60, "22-12-2026", recycled=30)
    add("R006", "Koramangala", "Plastic", 110, "22-12-2026", "Pending")


# ---------- Input helpers ----------
def ask_text(msg):
    while True:
        value = input(msg).strip()
        if value:
            return value
        print("This cannot be empty.")


def ask_number(msg, low=0.0, high=float("inf")):
    while True:
        try:
            value = float(input(msg))
            if low <= value <= high and value != float("inf"):
                return value
        except ValueError:
            pass
        print(f"Enter a number from {low} to {high}.")


def ask_choice(msg, options):
    while True:
        value = input(f"{msg} ({'/'.join(options)}): ").strip().title()
        if value in options:
            return value
        print("Invalid choice.")


def ask_date():
    while True:
        value = input("Collection date (DD-MM-YYYY): ").strip()
        try:
            datetime.strptime(value, "%d-%m-%Y")
            return value
        except ValueError:
            print("Invalid date.")


def ask_id():
    rid = ask_text("Record ID: ").upper()
    if rid not in records:
        print("Record not found.")
        return None
    return rid


def show(data):
    if not data:
        print("No records found.")
        return
    print(f"{'ID':<7}{'Area':<15}{'Type':<9}{'Qty(kg)':>8}"
          f"{'Recycled':>10}  {'Date':<12}Status")
    for rid, r in data.items():
        print(f"{rid:<7}{r['area']:<15}{r['type']:<9}{r['qty']:>8.1f}"
              f"{r['recycled']:>10.1f}  {r['date']:<12}{r['status']}")


# ---------- Calculations ----------
def collected():
    return [r for r in records.values() if r["status"] == "Collected"]


def totals(key, field="qty"):
    result = {}
    for r in collected():
        result[r[key]] = result.get(r[key], 0) + r[field]
    return result


def percent(part, whole):
    return part / whole * 100 if whole else 0


def total_waste():
    return sum(r["qty"] for r in collected())


def total_recycled():
    return sum(r["recycled"] for r in collected())


# ---------- A. Waste Collection Management ----------
# OPTION 1: Add record
def add_record():
    rid = ask_text("Record ID: ").upper()
    if rid in records:
        print("That ID already exists.")
        return
    area = ask_text("Area name: ").title()
    wtype = ask_choice("Waste type", TYPES)
    qty = ask_number("Quantity (kg): ")
    date = ask_date()
    status = ask_choice("Status", ["Collected", "Pending"])
    add(rid, area, wtype, qty, date, status)
    print("Record added.")


# OPTION 2: Display all
def display_records():
    show(records)


# OPTION 3: Search by ID/area
def search_records():
    key = ask_text("Enter Record ID or area: ").lower()
    show({i: r for i, r in records.items()
          if key in (i.lower(), r["area"].lower())})


# OPTION 4: Update record
def update_record():
    rid = ask_id()
    if rid is None:
        return
    r = records[rid]
    old_recycled = r["recycled"]
    r["area"] = ask_text("New area: ").title()
    r["type"] = ask_choice("New waste type", TYPES)
    r["qty"] = ask_number("New quantity (kg): ")
    r["date"] = ask_date()
    r["status"] = ask_choice("Status", ["Collected", "Pending"])
    if r["status"] == "Pending":
        r["recycled"] = 0.0
    r["recycled"] = min(r["recycled"], r["qty"])
    if r["recycled"] != old_recycled:
        log_transaction(rid)
    print("Record updated.")


# OPTION 5: Pending areas
def pending_areas():
    areas = sorted({r["area"] for r in records.values()
                    if r["status"] == "Pending"})
    print("Pending areas:", ", ".join(areas) or "None")


# 6
def type_wise():
    for wtype in TYPES:
        print(f"\n--- {wtype} ---")
        show({i: r for i, r in records.items() if r["type"] == wtype})


# ---------- B. Recycling Management ----------
# 7&10
def record_recycling():
    """Also used to update an existing recycling entry."""
    rid = ask_id()
    if rid is None:
        return
    r = records[rid]
    if r["status"] == "Pending":
        print("Waste has not been collected yet.")
        return
    print(f"{r['type']}, {r['qty']} kg, currently recycled {r['recycled']} kg")
    r["recycled"] = ask_number("Recycled quantity (kg): ", 0, r["qty"])
    log_transaction(rid)
    print("Saved.")


#8
def classify_waste():
    amounts = totals("type", "recycled")
    for wtype in TYPES:
        print(f"{wtype:<9}: {totals('type').get(wtype, 0):.1f} kg collected, "
              f"{amounts.get(wtype, 0):.1f} kg recycled")


#9
def recyclable_quantity():
    print(f"Total recycled: {total_recycled():.1f} kg")


#11
def max_waste_area():
    areas = totals("area")
    if not areas:
        print("No data.")
        return
    top = max(areas.values())
    names = [a for a, q in areas.items() if q == top]
    print(f"Maximum waste: {', '.join(names)} ({top:.1f} kg)")


#12
def recycling_percentage():
    print(f"Recycling rate: {percent(total_recycled(), total_waste()):.2f}%")


# ---------- C. Environmental Analytics ----------
# OPTION 13: Top 3 areas
def draw_chart(data, title, filename):
    """Ask for bar or pie, then show the chart and save it as a PNG."""
    kind = ask_choice("Chart type", ["Bar", "Pie"])
    plt.figure(figsize=(7, 5))
    colors = {"Plastic": "tab:blue", "Paper": "tab:orange",
              "Metal": "tab:gray", "Glass": "tab:cyan",
              "Organic": "tab:green"}
    used = [colors.get(name, f"C{i}") for i, name in enumerate(data)]
    if kind == "Bar":
        bars = plt.bar(list(data), list(data.values()), color=used)
        plt.bar_label(bars, fmt="%.1f kg")
        plt.ylabel("Waste collected (kg)")
        plt.margins(y=0.1)
    else:
        # A pie cannot usefully show zero slices, so leave them out
        parts = [(n, q, c) for (n, q), c in zip(data.items(), used) if q > 0]
        if not parts:
            print("Nothing to plot.")
            plt.close()
            return
        names, values, shades = zip(*parts)
        total = sum(values)
        plt.pie(values, labels=names, colors=shades, startangle=90,
                autopct=lambda p: f"{p:.1f}%\n({p * total / 100:.1f} kg)")
    plt.title(title)
    plt.tight_layout()
    path = os.path.join(FOLDER, filename)
    plt.savefig(path)
    print("Chart saved to", path)
    print("Close the chart window to continue.")
    plt.show()
    plt.close()


def top_three():
    ranked = sorted(totals("area").items(), key=lambda x: x[1], reverse=True)
    if not ranked:
        print("No data.")
        return
    top = dict(ranked[:3])

    # Step 1: area-wise chart
    for n, (area, qty) in enumerate(top.items(), 1):
        print(f"{n}. {area}: {qty:.1f} kg")
    draw_chart(top, "Top 3 Waste Generating Areas", "top3_areas.png")

    # Step 2: waste-type chart for a chosen area
    areas = {a.lower(): a for a, _ in ranked}
    while True:
        key = input("\nArea name for waste-type chart "
                    "(press Enter to go back): ").strip().lower()
        if not key:
            return
        if key not in areas:
            print("No collected waste for that area. Choose from:",
                  ", ".join(areas.values()))
            continue
        area = areas[key]
        data = {t: 0 for t in TYPES}
        for r in collected():
            if r["area"] == area:
                data[r["type"]] += r["qty"]
        for wtype, qty in data.items():
            print(f"{wtype:<9}: {qty:.1f} kg")
        draw_chart(data, f"Waste Types in {area}",
                   f"{area.replace(' ', '_')}_types.png")


# OPTION 14: Total waste
def show_total():
    print(f"Total waste collected: {total_waste():.1f} kg")


# OPTION 15: Most common category
def common_category():
    types = totals("type")
    if not types:
        print("No data.")
        return
    top = max(types.values())
    names = [t for t, q in types.items() if q == top]
    print(f"Most common (by weight): {', '.join(names)} ({top:.1f} kg)")


# OPTION 16: Average per area
def average_per_area():
    areas = totals("area")
    avg = total_waste() / len(areas) if areas else 0
    print(f"Average waste per area: {avg:.2f} kg")


# OPTION 17: Recycled vs not recycled
def recyclable_vs_non():
    rec, total = total_recycled(), total_waste()
    print(f"Recycled    : {rec:.1f} kg ({percent(rec, total):.1f}%)")
    print(f"Not recycled: {total - rec:.1f} kg "
          f"({percent(total - rec, total):.1f}%)")


# OPTION 18: Low recycling areas
def low_recycling_areas():
    recycled = totals("area", "recycled")
    found = False
    for area, qty in totals("area").items():
        rate = percent(recycled[area], qty)
        if qty and rate < LOW_RATE:
            print(f"{area}: {rate:.1f}%")
            found = True
    if not found:
        print("No areas with low recycling rates.")


# ---------- D. Reports and Data Management ----------
#19
def save_csv():
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for rid, r in records.items():
            writer.writerow({"id": rid, **r})
    print("Collection records saved to", CSV_FILE)


#20
def save_json():
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(transactions, f, indent=4)
    print("Recycling transactions saved to", JSON_FILE)


#21
def load_records():
    """Replace the data in memory with the saved files."""
    if not os.path.exists(CSV_FILE):
        print("No saved records found.")
        return False
    loaded, history = {}, []
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rid = row.pop("id")
            row["qty"] = float(row["qty"])
            row["recycled"] = float(row["recycled"])
            loaded[rid] = row
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, encoding="utf-8") as f:
            history = json.load(f)
    records.clear()
    records.update(loaded)
    transactions.clear()
    transactions.extend(history)
    print(f"Loaded {len(records)} records.")
    return True


def write_report(path, lines):
    text = "\n".join(lines)
    print(text)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("\nReport saved to", path)
  

#22
def area_report():
    lines = ["AREA-WISE WASTE REPORT",
             f"{'Area':<15}{'Collected':>10}{'Recycled':>10}"
             f"{'Rate':>8}{'Pending':>9}"]
    qty, rec = totals("area"), totals("area", "recycled")
    for area in sorted({r["area"] for r in records.values()}):
        pending = sum(r["qty"] for r in records.values()
                      if r["area"] == area and r["status"] == "Pending")
        q, c = qty.get(area, 0), rec.get(area, 0)
        lines.append(f"{area:<15}{q:>10.1f}{c:>10.1f}"
                     f"{percent(c, q):>7.1f}%{pending:>9.1f}")
    write_report(AREA_REPORT, lines)


#23
def environment_report():
    areas, types = totals("area"), totals("type")
    recycled = totals("area", "recycled")
    total, rec = total_waste(), total_recycled()
    ranked = sorted(areas, key=areas.get, reverse=True)[:3]
    common = max(types, key=types.get) if types else "No data"
    low = [a for a in areas
           if areas[a] and percent(recycled[a], areas[a]) < LOW_RATE]
    pending = sorted({r["area"] for r in records.values()
                      if r["status"] == "Pending"})
    write_report(ENV_REPORT, [
        "ENVIRONMENTAL PERFORMANCE REPORT",
        f"Generated on          : {datetime.now():%d-%m-%Y %H:%M}",
        f"Total waste collected : {total:.1f} kg",
        f"Total recycled        : {rec:.1f} kg",
        f"Not recycled          : {total - rec:.1f} kg",
        f"Recycling rate        : {percent(rec, total):.2f}%",
        f"Average per area      : {total / len(areas) if areas else 0:.2f} kg",
        f"Most common category  : {common}",
        f"Top 3 areas           : {', '.join(ranked) or 'None'}",
        f"Low recycling areas   : {', '.join(low) or 'None'}",
        f"Pending areas         : {', '.join(pending) or 'None'}"])


# ---------- Menu ----------
MENU = [
    ("A. WASTE COLLECTION", [
        ("Add record", add_record),                       # 1
        ("Display all", display_records),                 # 2
        ("Search by ID/area", search_records),            # 3
        ("Update record", update_record),                 # 4
        ("Pending areas", pending_areas),                 # 5
        ("Type-wise details", type_wise)]),               # 6
    ("B. RECYCLING", [
        ("Record recyclable material", record_recycling), # 7
        ("Classify waste", classify_waste),               # 8
        ("Recyclable quantity", recyclable_quantity),     # 9
        ("Update recycling record", record_recycling),    # 10
        ("Area with maximum waste", max_waste_area),      # 11
        ("Recycling percentage", recycling_percentage)]), # 12
    ("C. ANALYTICS", [
        ("Top 3 areas", top_three),                       # 13
        ("Total waste", show_total),                      # 14
        ("Most common category", common_category),        # 15
        ("Average per area", average_per_area),           # 16
        ("Recycled vs not recycled", recyclable_vs_non),  # 17
        ("Low recycling areas", low_recycling_areas)]),   # 18
    ("D. REPORTS AND DATA", [
        ("Save records to CSV", save_csv),                # 19
        ("Save transactions to JSON", save_json),         # 20
        ("Load previous records", load_records),          # 21
        ("Area-wise report", area_report),                # 22
        ("Environmental report", environment_report)]),   # 23
]


def main():
    if os.path.exists(CSV_FILE):
        if not load_records():
            print("Fix or move the saved files, then run again.")
            return
    else:
        load_sample_data()
    while True:
        actions = []
        print("\n===== GreenCity =====")
        for heading, items in MENU:
            print(f"\n{heading}")
            for name, func in items:
                actions.append(func)
                print(f"{len(actions):>3}. {name}")
        print("  0. Save and exit")          # OPTION 0
        choice = int(ask_number("Choice: ", 0, len(actions)))
        if choice == 0:
            save_csv()
            save_json()
            break
        actions[choice - 1]()
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
"""GreenCity - Waste Management & Recycling Monitoring System"""
import csv
import json
import os
from datetime import datetime

import matplotlib.pyplot as plt

TYPES = ["Plastic", "Paper", "Metal", "Glass", "Organic"]
LOW_RATE = 40  
records = {}   
transactions = []  

FOLDER = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(FOLDER, "collection_records.csv")
JSON_FILE = os.path.join(FOLDER, "recycling_transactions.json")
AREA_REPORT = os.path.join(FOLDER, "area_report.txt")
ENV_REPORT = os.path.join(FOLDER, "environment_report.txt")
FIELDS = ["id", "area", "type", "qty", "date", "status", "recycled"]


def log_transaction(rid):
    r = records[rid]
    transactions.append({
        "id": rid, "area": r["area"], "type": r["type"],
        "recycled_kg": r["recycled"],
        "recorded_on": datetime.now().strftime("%d-%m-%Y %H:%M:%S")})


def add(rid, area, wtype, qty, date, status="Collected", recycled=0.0):
    records[rid] = {"area": area, "type": wtype, "qty": qty, "date": date,
                    "status": status, "recycled": recycled}
    if recycled:
        log_transaction(rid)


def load_sample_data():
    add("R001", "Indiranagar", "Plastic", 120, "20-12-2026", recycled=80)
    add("R002", "Koramangala", "Organic", 200, "20-12-2026", recycled=60)
    add("R003", "Jayanagar", "Paper", 90, "21-12-2026", recycled=70)
    add("R004", "Whitefield", "Metal", 150, "21-12-2026", recycled=45)
    add("R005", "Indiranagar", "Glass", 60, "22-12-2026", recycled=30)
    add("R006", "Koramangala", "Plastic", 110, "22-12-2026", "Pending")


# ---------- Input helpers ----------
def ask_text(msg):
    while True:
        value = input(msg).strip()
        if value:
            return value
        print("This cannot be empty.")


def ask_number(msg, low=0.0, high=float("inf")):
    while True:
        try:
            value = float(input(msg))
            if low <= value <= high and value != float("inf"):
                return value
        except ValueError:
            pass
        print(f"Enter a number from {low} to {high}.")


def ask_choice(msg, options):
    while True:
        value = input(f"{msg} ({'/'.join(options)}): ").strip().title()
        if value in options:
            return value
        print("Invalid choice.")


def ask_date():
    while True:
        value = input("Collection date (DD-MM-YYYY): ").strip()
        try:
            datetime.strptime(value, "%d-%m-%Y")
            return value
        except ValueError:
            print("Invalid date.")


def ask_id():
    rid = ask_text("Record ID: ").upper()
    if rid not in records:
        print("Record not found.")
        return None
    return rid


def show(data):
    if not data:
        print("No records found.")
        return
    print(f"{'ID':<7}{'Area':<15}{'Type':<9}{'Qty(kg)':>8}"
          f"{'Recycled':>10}  {'Date':<12}Status")
    for rid, r in data.items():
        print(f"{rid:<7}{r['area']:<15}{r['type']:<9}{r['qty']:>8.1f}"
              f"{r['recycled']:>10.1f}  {r['date']:<12}{r['status']}")


# ---------- Calculations ----------
def collected():
    return [r for r in records.values() if r["status"] == "Collected"]


def totals(key, field="qty"):
    result = {}
    for r in collected():
        result[r[key]] = result.get(r[key], 0) + r[field]
    return result


def percent(part, whole):
    return part / whole * 100 if whole else 0


def total_waste():
    return sum(r["qty"] for r in collected())


def total_recycled():
    return sum(r["recycled"] for r in collected())


# ---------- A. Waste Collection Management ----------
# OPTION 1: Add record
def add_record():
    rid = ask_text("Record ID: ").upper()
    if rid in records:
        print("That ID already exists.")
        return
    area = ask_text("Area name: ").title()
    wtype = ask_choice("Waste type", TYPES)
    qty = ask_number("Quantity (kg): ")
    date = ask_date()
    status = ask_choice("Status", ["Collected", "Pending"])
    add(rid, area, wtype, qty, date, status)
    print("Record added.")


# OPTION 2: Display all
def display_records():
    show(records)


# OPTION 3: Search by ID/area
def search_records():
    key = ask_text("Enter Record ID or area: ").lower()
    show({i: r for i, r in records.items()
          if key in (i.lower(), r["area"].lower())})


# OPTION 4: Update record
def update_record():
    rid = ask_id()
    if rid is None:
        return
    r = records[rid]
    old_recycled = r["recycled"]
    r["area"] = ask_text("New area: ").title()
    r["type"] = ask_choice("New waste type", TYPES)
    r["qty"] = ask_number("New quantity (kg): ")
    r["date"] = ask_date()
    r["status"] = ask_choice("Status", ["Collected", "Pending"])
    if r["status"] == "Pending":
        r["recycled"] = 0.0
    r["recycled"] = min(r["recycled"], r["qty"])
    if r["recycled"] != old_recycled:
        log_transaction(rid)
    print("Record updated.")


# OPTION 5: Pending areas
def pending_areas():
    areas = sorted({r["area"] for r in records.values()
                    if r["status"] == "Pending"})
    print("Pending areas:", ", ".join(areas) or "None")


# 6
def type_wise():
    for wtype in TYPES:
        print(f"\n--- {wtype} ---")
        show({i: r for i, r in records.items() if r["type"] == wtype})


# ---------- B. Recycling Management ----------
# 7&10
def record_recycling():
    """Also used to update an existing recycling entry."""
    rid = ask_id()
    if rid is None:
        return
    r = records[rid]
    if r["status"] == "Pending":
        print("Waste has not been collected yet.")
        return
    print(f"{r['type']}, {r['qty']} kg, currently recycled {r['recycled']} kg")
    r["recycled"] = ask_number("Recycled quantity (kg): ", 0, r["qty"])
    log_transaction(rid)
    print("Saved.")


#8
def classify_waste():
    amounts = totals("type", "recycled")
    for wtype in TYPES:
        print(f"{wtype:<9}: {totals('type').get(wtype, 0):.1f} kg collected, "
              f"{amounts.get(wtype, 0):.1f} kg recycled")


#9
def recyclable_quantity():
    print(f"Total recycled: {total_recycled():.1f} kg")


#11
def max_waste_area():
    areas = totals("area")
    if not areas:
        print("No data.")
        return
    top = max(areas.values())
    names = [a for a, q in areas.items() if q == top]
    print(f"Maximum waste: {', '.join(names)} ({top:.1f} kg)")


#12
def recycling_percentage():
    print(f"Recycling rate: {percent(total_recycled(), total_waste()):.2f}%")


# ---------- C. Environmental Analytics ----------
# OPTION 13: Top 3 areas
def draw_chart(data, title, filename):
    """Ask for bar or pie, then show the chart and save it as a PNG."""
    kind = ask_choice("Chart type", ["Bar", "Pie"])
    plt.figure(figsize=(7, 5))
    colors = {"Plastic": "tab:blue", "Paper": "tab:orange",
              "Metal": "tab:gray", "Glass": "tab:cyan",
              "Organic": "tab:green"}
    used = [colors.get(name, f"C{i}") for i, name in enumerate(data)]
    if kind == "Bar":
        bars = plt.bar(list(data), list(data.values()), color=used)
        plt.bar_label(bars, fmt="%.1f kg")
        plt.ylabel("Waste collected (kg)")
        plt.margins(y=0.1)
    else:
        # A pie cannot usefully show zero slices, so leave them out
        parts = [(n, q, c) for (n, q), c in zip(data.items(), used) if q > 0]
        if not parts:
            print("Nothing to plot.")
            plt.close()
            return
        names, values, shades = zip(*parts)
        total = sum(values)
        plt.pie(values, labels=names, colors=shades, startangle=90,
                autopct=lambda p: f"{p:.1f}%\n({p * total / 100:.1f} kg)")
    plt.title(title)
    plt.tight_layout()
    path = os.path.join(FOLDER, filename)
    plt.savefig(path)
    print("Chart saved to", path)
    print("Close the chart window to continue.")
    plt.show()
    plt.close()


def top_three():
    ranked = sorted(totals("area").items(), key=lambda x: x[1], reverse=True)
    if not ranked:
        print("No data.")
        return
    top = dict(ranked[:3])

    # Step 1: area-wise chart
    for n, (area, qty) in enumerate(top.items(), 1):
        print(f"{n}. {area}: {qty:.1f} kg")
    draw_chart(top, "Top 3 Waste Generating Areas", "top3_areas.png")

    # Step 2: waste-type chart for a chosen area
    areas = {a.lower(): a for a, _ in ranked}
    while True:
        key = input("\nArea name for waste-type chart "
                    "(press Enter to go back): ").strip().lower()
        if not key:
            return
        if key not in areas:
            print("No collected waste for that area. Choose from:",
                  ", ".join(areas.values()))
            continue
        area = areas[key]
        data = {t: 0 for t in TYPES}
        for r in collected():
            if r["area"] == area:
                data[r["type"]] += r["qty"]
        for wtype, qty in data.items():
            print(f"{wtype:<9}: {qty:.1f} kg")
        draw_chart(data, f"Waste Types in {area}",
                   f"{area.replace(' ', '_')}_types.png")


# OPTION 14: Total waste
def show_total():
    print(f"Total waste collected: {total_waste():.1f} kg")


# OPTION 15: Most common category
def common_category():
    types = totals("type")
    if not types:
        print("No data.")
        return
    top = max(types.values())
    names = [t for t, q in types.items() if q == top]
    print(f"Most common (by weight): {', '.join(names)} ({top:.1f} kg)")


# OPTION 16: Average per area
def average_per_area():
    areas = totals("area")
    avg = total_waste() / len(areas) if areas else 0
    print(f"Average waste per area: {avg:.2f} kg")


# OPTION 17: Recycled vs not recycled
def recyclable_vs_non():
    rec, total = total_recycled(), total_waste()
    print(f"Recycled    : {rec:.1f} kg ({percent(rec, total):.1f}%)")
    print(f"Not recycled: {total - rec:.1f} kg "
          f"({percent(total - rec, total):.1f}%)")


# OPTION 18: Low recycling areas
def low_recycling_areas():
    recycled = totals("area", "recycled")
    found = False
    for area, qty in totals("area").items():
        rate = percent(recycled[area], qty)
        if qty and rate < LOW_RATE:
            print(f"{area}: {rate:.1f}%")
            found = True
    if not found:
        print("No areas with low recycling rates.")


# ---------- D. Reports and Data Management ----------
#19
def save_csv():
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for rid, r in records.items():
            writer.writerow({"id": rid, **r})
    print("Collection records saved to", CSV_FILE)


#20
def save_json():
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(transactions, f, indent=4)
    print("Recycling transactions saved to", JSON_FILE)


#21
def load_records():
    """Replace the data in memory with the saved files."""
    if not os.path.exists(CSV_FILE):
        print("No saved records found.")
        return False
    loaded, history = {}, []
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rid = row.pop("id")
            row["qty"] = float(row["qty"])
            row["recycled"] = float(row["recycled"])
            loaded[rid] = row
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, encoding="utf-8") as f:
            history = json.load(f)
    records.clear()
    records.update(loaded)
    transactions.clear()
    transactions.extend(history)
    print(f"Loaded {len(records)} records.")
    return True


def write_report(path, lines):
    text = "\n".join(lines)
    print(text)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("\nReport saved to", path)
  

#22
def area_report():
    lines = ["AREA-WISE WASTE REPORT",
             f"{'Area':<15}{'Collected':>10}{'Recycled':>10}"
             f"{'Rate':>8}{'Pending':>9}"]
    qty, rec = totals("area"), totals("area", "recycled")
    for area in sorted({r["area"] for r in records.values()}):
        pending = sum(r["qty"] for r in records.values()
                      if r["area"] == area and r["status"] == "Pending")
        q, c = qty.get(area, 0), rec.get(area, 0)
        lines.append(f"{area:<15}{q:>10.1f}{c:>10.1f}"
                     f"{percent(c, q):>7.1f}%{pending:>9.1f}")
    write_report(AREA_REPORT, lines)


#23
def environment_report():
    areas, types = totals("area"), totals("type")
    recycled = totals("area", "recycled")
    total, rec = total_waste(), total_recycled()
    ranked = sorted(areas, key=areas.get, reverse=True)[:3]
    common = max(types, key=types.get) if types else "No data"
    low = [a for a in areas
           if areas[a] and percent(recycled[a], areas[a]) < LOW_RATE]
    pending = sorted({r["area"] for r in records.values()
                      if r["status"] == "Pending"})
    write_report(ENV_REPORT, [
        "ENVIRONMENTAL PERFORMANCE REPORT",
        f"Generated on          : {datetime.now():%d-%m-%Y %H:%M}",
        f"Total waste collected : {total:.1f} kg",
        f"Total recycled        : {rec:.1f} kg",
        f"Not recycled          : {total - rec:.1f} kg",
        f"Recycling rate        : {percent(rec, total):.2f}%",
        f"Average per area      : {total / len(areas) if areas else 0:.2f} kg",
        f"Most common category  : {common}",
        f"Top 3 areas           : {', '.join(ranked) or 'None'}",
        f"Low recycling areas   : {', '.join(low) or 'None'}",
        f"Pending areas         : {', '.join(pending) or 'None'}"])


# ---------- Menu ----------
MENU = [
    ("A. WASTE COLLECTION", [
        ("Add record", add_record),                       # 1
        ("Display all", display_records),                 # 2
        ("Search by ID/area", search_records),            # 3
        ("Update record", update_record),                 # 4
        ("Pending areas", pending_areas),                 # 5
        ("Type-wise details", type_wise)]),               # 6
    ("B. RECYCLING", [
        ("Record recyclable material", record_recycling), # 7
        ("Classify waste", classify_waste),               # 8
        ("Recyclable quantity", recyclable_quantity),     # 9
        ("Update recycling record", record_recycling),    # 10
        ("Area with maximum waste", max_waste_area),      # 11
        ("Recycling percentage", recycling_percentage)]), # 12
    ("C. ANALYTICS", [
        ("Top 3 areas", top_three),                       # 13
        ("Total waste", show_total),                      # 14
        ("Most common category", common_category),        # 15
        ("Average per area", average_per_area),           # 16
        ("Recycled vs not recycled", recyclable_vs_non),  # 17
        ("Low recycling areas", low_recycling_areas)]),   # 18
    ("D. REPORTS AND DATA", [
        ("Save records to CSV", save_csv),                # 19
        ("Save transactions to JSON", save_json),         # 20
        ("Load previous records", load_records),          # 21
        ("Area-wise report", area_report),                # 22
        ("Environmental report", environment_report)]),   # 23
]


def main():
    if os.path.exists(CSV_FILE):
        if not load_records():
            print("Fix or move the saved files, then run again.")
            return
    else:
        load_sample_data()
    while True:
        actions = []
        print("\n===== GreenCity =====")
        for heading, items in MENU:
            print(f"\n{heading}")
            for name, func in items:
                actions.append(func)
                print(f"{len(actions):>3}. {name}")
        print("  0. Save and exit")          # OPTION 0
        choice = int(ask_number("Choice: ", 0, len(actions)))
        if choice == 0:
            save_csv()
            save_json()
            break
        actions[choice - 1]()
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
