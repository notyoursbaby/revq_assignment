import sqlite3
import os

DB_PATH = "data/revq.db"

def init_db():
    """Initialize SQLite database with schema"""
    # Remove existing DB for clean slate
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Table 1: Canonical products
    cursor.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            normalized_name TEXT NOT NULL,
            size_value REAL NOT NULL,
            size_unit TEXT NOT NULL,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Table 2: Platform-specific product mappings
    cursor.execute("""
        CREATE TABLE platform_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            platform TEXT NOT NULL,
            platform_product_id TEXT NOT NULL,
            raw_name TEXT NOT NULL,
            raw_size TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id),
            UNIQUE(platform, platform_product_id)
        )
    """)
    
    # Table 3: Price snapshots
    cursor.execute("""
        CREATE TABLE price_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform_product_id INTEGER NOT NULL,
            price REAL NOT NULL,
            mrp REAL,
            discount_percent REAL,
            scraped_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (platform_product_id) REFERENCES platform_products(id)
        )
    """)
    
    # Table 4: Availability snapshots
    cursor.execute("""
        CREATE TABLE availability_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform_product_id INTEGER NOT NULL,
            pincode TEXT NOT NULL,
            is_available INTEGER NOT NULL,
            scraped_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (platform_product_id) REFERENCES platform_products(id)
        )
    """)
    
    # Create indexes
    cursor.execute("""
        CREATE INDEX idx_platform_product_scraped 
        ON price_snapshots(platform_product_id, scraped_at DESC)
    """)
    
    cursor.execute("""
        CREATE INDEX idx_availability_platform_pincode 
        ON availability_snapshots(platform_product_id, pincode, scraped_at DESC)
    """)
    
    cursor.execute("""
        CREATE INDEX idx_products_lookup
        ON products(brand, normalized_name, size_value, size_unit)
    """)
    
    cursor.execute("""
        CREATE INDEX idx_platform_products_product_id
        ON platform_products(product_id)
    """)
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

if __name__ == "__main__":
    init_db()
