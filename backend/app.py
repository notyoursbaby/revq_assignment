from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

DB_PATH = "data/revq.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/product/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """
    GET /api/product/:id
    Returns product details with platform pricing and availability info
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get product
        cursor.execute("""
            SELECT id, brand, normalized_name, size_value, size_unit, image_url
            FROM products
            WHERE id = ?
        """, (product_id,))
        
        product_row = cursor.fetchone()
        if not product_row:
            return jsonify({"error": "Product not found"}), 404
        
        product = dict(product_row)
        
        # Get platform products and latest pricing
        cursor.execute("""
            SELECT 
                pp.id,
                pp.platform,
                pp.platform_product_id,
                pp.raw_name,
                pp.raw_size,
                ps.price,
                ps.mrp,
                ps.discount_percent,
                ps.scraped_at as last_scraped
            FROM platform_products pp
            LEFT JOIN (
                SELECT 
                    platform_product_id,
                    price,
                    mrp,
                    discount_percent,
                    scraped_at
                FROM price_snapshots
                WHERE (platform_product_id, scraped_at) IN (
                    SELECT platform_product_id, MAX(scraped_at)
                    FROM price_snapshots
                    GROUP BY platform_product_id
                )
            ) ps ON pp.id = ps.platform_product_id
            WHERE pp.product_id = ?
        """, (product_id,))
        
        platform_rows = cursor.fetchall()
        platforms = []
        
        for row in platform_rows:
            platform_product_id = row['id']
            
            # Get availability stats
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT pincode) as total_pincodes,
                    SUM(CASE WHEN is_available = 1 THEN 1 ELSE 0 END) as available_pincodes
                FROM availability_snapshots
                WHERE platform_product_id = ?
                AND scraped_at = (
                    SELECT MAX(scraped_at) 
                    FROM availability_snapshots 
                    WHERE platform_product_id = ?
                )
            """, (platform_product_id, platform_product_id))
            
            avail_row = cursor.fetchone()
            available_pincodes = avail_row['available_pincodes'] or 0
            total_pincodes = avail_row['total_pincodes'] or 0
            
            platform_data = {
                "platform": row['platform'],
                "price": row['price'],
                "mrp": row['mrp'],
                "discount": row['discount_percent'],
                "available_pincodes": available_pincodes,
                "total_pincodes": total_pincodes,
                "last_scraped": row['last_scraped']
            }
            platforms.append(platform_data)
        
        conn.close()
        
        return jsonify({
            "product": {
                "id": product['id'],
                "name": product['normalized_name'],
                "brand": product['brand'],
                "size": f"{product['size_value']}{product['size_unit']}",
                "image_url": product['image_url']
            },
            "platforms": platforms
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/products', methods=['GET'])
def list_products():
    """List all products"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, brand, normalized_name, size_value, size_unit, image_url
            FROM products
            ORDER BY id
        """)
        
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({"products": products}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
