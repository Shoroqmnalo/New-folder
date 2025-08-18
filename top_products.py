import mysql.connector
import pandas as pd

# الاتصال بقاعدة البيانات
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="WJ28@krhps",  # ← غيريها بكلمة المرور حقتك
    database="ac_supply"
)

# استعلام لجلب أكثر المنتجات مبيعًا
query = """
SELECT p.name AS product_name, SUM(o.quantity) AS total_sold
FROM orders o
JOIN products p ON o.product_id = p.id
GROUP BY p.name
ORDER BY total_sold DESC
LIMIT 5;
"""

# نفذ الاستعلام وحوّله إلى DataFrame
df = pd.read_sql(query, conn)

# عرض النتائج
print(" Top Selling Products:")
print(df)

# إغلاق الاتصال
conn.close()