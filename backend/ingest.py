import sqlite3
import json
import re

DB_PATH = "data/revq.db"

# ---------- NORMALIZATION ----------

def normalize_name(name):
    name = name.lower()
    name = re.sub(r'[\|\-\(\)]', ' ', name)
    name = re.sub(r'yogabar', '', name)
    name = re.sub(r'protein bar', '', name)
    name = re.sub(r'\s+', ' ', name)
    return name.strip()

def extract_size(text):
    text = text.lower()

    # grams
    match = re.search(r'(\d+)\s*(g|gm)', text)
    if match:
        return int(match.group(1))

    # kg → grams
    match = re.search(r'(\d+(\.\d+)?)\s*(kg)', text)
    if match:
        return int(float(match.group(1)) * 1000)

    return 0  # FIX: never None

def is_match(name1, name2, size1, size2):
    tokens1 = set(name1.split())
    tokens2 = set(name2.split())

    common = tokens1 & tokens2

    return (
        len(common) >= 2 and
        abs(size1 - size2) <= 50
    )

# ---------- DB ----------

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ---------- PRODUCT MATCH ----------

def find_or_create_product(conn, brand, raw_name, size, image):
    cursor = conn.cursor()

    normalized = normalize_name(raw_name)

    # FIX: ensure size is not null
    if size is None:
        size = 0

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    for p in products:
        if is_match(normalized, p["normalized_name"], size, p["size_value"]):
            return p["id"]

    cursor.execute("""
        INSERT INTO products (brand, normalized_name, size_value, size_unit, image_url)
        VALUES (?, ?, ?, 'g', ?)
    """, (brand, normalized, size, image))

    return cursor.lastrowid

# ---------- INSERT HELPERS ----------

def insert_platform_product(conn, product_id, platform, platform_id, raw_name, size):
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO platform_products (product_id, platform, platform_product_id, raw_name, raw_size)
        VALUES (?, ?, ?, ?, ?)
    """, (product_id, platform, platform_id, raw_name, str(size)))

    return cursor.lastrowid

def insert_price(conn, platform_product_id, price, mrp, discount, ts):
    conn.execute("""
        INSERT INTO price_snapshots (platform_product_id, price, mrp, discount_percent, scraped_at)
        VALUES (?, ?, ?, ?, ?)
    """, (platform_product_id, price, mrp, discount, ts))

def insert_availability(conn, platform_product_id, availability, ts):
    for pin, val in availability.items():
        if isinstance(val, bool):
            is_available = int(val)
        elif isinstance(val, str):
            is_available = 1 if val == "available" else 0
        elif isinstance(val, int):
            is_available = 1 if val > 0 else 0
        else:
            is_available = 0

        conn.execute("""
            INSERT INTO availability_snapshots (platform_product_id, pincode, is_available, scraped_at)
            VALUES (?, ?, ?, ?)
        """, (platform_product_id, pin, is_available, ts))

# ---------- INGEST ----------

def ingest_blinkit(conn):
    data = json.load(open("data/blinkit.json"))
    ts = data["scraped_at"]

    for p in data["products"]:
        name = p["name"]
        size = extract_size(name)

        product_id = find_or_create_product(conn, "Yogabar", name, size, p["image_url"])

        pp_id = insert_platform_product(conn, product_id, "blinkit", p["blinkit_id"], name, size)

        insert_price(conn, pp_id, p["selling_price"], p["mrp"], p["discount_percent"], ts)

        availability = {a["pincode"]: a["in_stock"] for a in p["availability"]}
        insert_availability(conn, pp_id, availability, ts)

def ingest_zepto(conn):
    data = json.load(open("data/zepto.json"))
    ts = data["fetched_on"]

    for p in data["items"]:
        name = p["title"]
        size = extract_size(name)

        product_id = find_or_create_product(conn, "Yogabar", name, size, p["image"])

        pp_id = insert_platform_product(conn, product_id, "zepto", p["sku_code"], name, size)

        mrp = p["price"]["mrp"]
        final = p["price"]["final"]
        discount = int((1 - final / mrp) * 100)

        insert_price(conn, pp_id, final, mrp, discount, ts)

        insert_availability(conn, pp_id, p["stock_by_pincode"], ts)

def ingest_instamart(conn):
    data = json.load(open("data/instamart.json"))
    ts = data["snapshot_time"]

    for p in data["results"]:
        name = p["display_name"]
        size = extract_size(name)

        product_id = find_or_create_product(conn, "Yogabar", name, size, p["image"])

        pp_id = insert_platform_product(conn, product_id, "instamart", p["product_id"], name, size)

        mrp = p["store_mrp"]
        final = p["store_selling_price"]
        discount = int((1 - final / mrp) * 100)

        insert_price(conn, pp_id, final, mrp, discount, ts)

        availability = {a["pin"]: a["available_qty"] for a in p["store_availability"]}
        insert_availability(conn, pp_id, availability, ts)

# ---------- MAIN ----------

def main():
    conn = get_conn()

    ingest_blinkit(conn)
    ingest_zepto(conn)
    ingest_instamart(conn)

    conn.commit()
    conn.close()

    print("✅ Ingestion complete")

if __name__ == "__main__":
    main()