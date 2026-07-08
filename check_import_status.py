#!/usr/bin/env python3
"""ตรวจสอบเหตุผลที่ข้ามไป"""

import sqlite3
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from Server_App.repositories.finance_repository import FinanceImportLogRepository

conn = sqlite3.connect('Server_App/database.db')
conn.row_factory = sqlite3.Row
repo = FinanceImportLogRepository(conn)

# นับตามสถานะ
c = conn.cursor()
c.execute("SELECT import_status, COUNT(*) as cnt FROM finance_import_log GROUP BY import_status")
print("Import Log Summary:")
for row in c.fetchall():
    print(f"  {row['import_status']}: {row['cnt']}")

# ดู sample logs
print("\nSample logs (first 15):")
c.execute("""
    SELECT platform_order_id, error_message, import_status 
    FROM finance_import_log
    LIMIT 15
""")
for row in c.fetchall():
    print(f"  {row['platform_order_id']:20s} | {row['import_status']:10s} | {row['error_message']}")

# ดู Order ID ที่พบบ่อยที่สุดในไฟล์ Excel
print("\n\nChecking Excel file Order IDs...")
import pandas as pd
df = pd.read_excel(r'เอกสารทดลอง/income_20260703081103(UTC+7).xlsx')

# Find order ID column
order_id_col = None
for col in df.columns:
    if 'หมายเลข' in col and 'คำสั่งซื้อ' in col:
        order_id_col = col
        break

if order_id_col:
    print(f"Found Order ID column: {order_id_col}")
    
    # ดู sample order IDs
    print("\nSample Order IDs from Excel:")
    sample_ids = df[order_id_col].dropna().head(10)
    for idx, val in enumerate(sample_ids):
        print(f"  {idx}: {val} (type: {type(val).__name__})")
    
    # นับว่ากี่ตัวที่เป็นตัวเลข
    valid_ids = df[order_id_col].dropna().astype(str).str.replace('.0', '', regex=False)
    print(f"\nTotal Order IDs in Excel: {len(valid_ids)}")
    
    # ดูค่าที่ไม่ใช่ตัวเลข
    try:
        numeric_ids = pd.to_numeric(df[order_id_col], errors='coerce')
        non_numeric = df[order_id_col][numeric_ids.isna()]
        print(f"Non-numeric Order IDs: {len(non_numeric)}")
        if len(non_numeric) > 0:
            print("Samples:")
            for val in non_numeric.head(5):
                print(f"  {val} (type: {type(val).__name__})")
    except Exception as e:
        print(f"Error: {e}")

conn.close()
