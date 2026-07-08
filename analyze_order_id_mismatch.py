#!/usr/bin/env python3
"""
Diagnostic: วิเคราะห์ปัญหา Order ID Mismatch
"""

import sqlite3
import pandas as pd

print("\n" + "="*100)
print("🔍 Order ID Mismatch Analysis")
print("="*100 + "\n")

# อ่านข้อมูลจาก Database
print("📂 Reading data from Database...")
conn = sqlite3.connect('Server_App/database.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

c.execute("SELECT platform_order_id FROM orders ORDER BY platform_order_id")
db_orders = set(str(row[0]) for row in c.fetchall())
print(f"   Database Orders: {len(db_orders)}")

conn.close()

# อ่านข้อมูลจาก Income Excel
print("\n📄 Reading data from Income Excel...")
df = pd.read_excel(r'เอกสารทดลอง/income_20260703081103(UTC+7).xlsx')
excel_order_col = 'หมายเลขคำสั่งซื้อ/การปรับ'

# Extract Order IDs
excel_orders = set()
for val in df[excel_order_col].dropna():
    try:
        order_id = str(int(val))
        excel_orders.add(order_id)
    except (ValueError, TypeError):
        pass

print(f"   Excel Orders: {len(excel_orders)}")

# Compare
print("\n📊 Comparison:")
common = db_orders & excel_orders
db_only = db_orders - excel_orders
excel_only = excel_orders - db_orders

print(f"   ✅ Both: {len(common)}")
print(f"   ❌ DB only (not in Excel): {len(db_only)}")
print(f"   ❌ Excel only (not in DB): {len(excel_only)}")

# Show samples
print("\n📋 Samples of mismatches:")
print("\nDB only (first 10):")
for order_id in sorted(list(db_only))[:10]:
    print(f"   {order_id}")

print("\nExcel only (first 10):")
for order_id in sorted(list(excel_only))[:10]:
    print(f"   {order_id}")

# Check if it's a data type issue
print("\n\n🔬 Detailed Analysis:")
print("\nSample DB Order IDs:")
conn = sqlite3.connect('Server_App/database.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()
c.execute("SELECT platform_order_id FROM orders LIMIT 5")
for i, row in enumerate(c.fetchall(), 1):
    val = row[0]
    print(f"   {i}. {val} (type: {type(val).__name__}, len: {len(str(val))})")

conn.close()

print("\nSample Excel Order IDs:")
for i, val in enumerate(df[excel_order_col].dropna().head(5), 1):
    print(f"   {i}. {val} (type: {type(val).__name__}, len: {len(str(int(val)))})")

# Check CSV file
print("\n\n" + "="*100)
print("📊 Checking CSV (Order) File")
print("="*100 + "\n")

csv_file = r'เอกสารทดลอง/ทั้งหมด คำสั่งซื้อ-2026-07-03-08_12.csv'
try:
    df_csv = pd.read_csv(csv_file, encoding='utf-8')
    print(f"Columns in CSV: {list(df_csv.columns)[:5]}...")
    
    # Find Order ID column
    order_col = None
    for col in df_csv.columns:
        if 'order' in col.lower() or 'id' in col.lower():
            order_col = col
            break
    
    if order_col:
        print(f"\nOrder ID column: {order_col}")
        print("Sample values:")
        for val in df_csv[order_col].head(5):
            print(f"   {val}")
except Exception as e:
    print(f"Error reading CSV: {e}")

print("\n" + "="*100)
print("✅ Analysis Complete")
print("="*100 + "\n")
