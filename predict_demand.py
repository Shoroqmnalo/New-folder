import mysql.connector
import pandas as pd
from sklearn.linear_model import LinearRegression

def get_forecast():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="WJ28@krhps",
        database="ac_supply"
    )

    query = """
    SELECT 
        p.name AS product_name,
        DATE_FORMAT(o.date, '%Y-%m') AS month,
        SUM(o.quantity) AS total_quantity
    FROM orders o
    JOIN products p ON o.product_id = p.id
    GROUP BY p.name, month
    ORDER BY month;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    df["month_num"] = df["month"].str.replace("-", "").astype(int)

    products = df["product_name"].unique()
    results = []

    for product in products:
        product_data = df[df["product_name"] == product]
        
        if len(product_data) < 2:
            continue

        X = product_data["month_num"].values.reshape(-1, 1)
        y = product_data["total_quantity"].values

        model = LinearRegression()
        model.fit(X, y)

        next_month = df["month_num"].max() + 1
        prediction = model.predict([[next_month]])
        forecast = max(prediction[0], 0)

        results.append({
            "product": product,
            "predicted": round(forecast, 1)
        })

    return results