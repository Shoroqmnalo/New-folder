from flask import Flask, render_template, send_file
import pandas as pd
import plotly
import plotly.graph_objs as go
import json
from db_config import get_connection
from predict_demand import get_forecast
import io

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/top-products')
def top_products():
    conn = get_connection()
    query = """
        SELECT p.name AS product_name, SUM(o.quantity) AS total_sold
        FROM orders o
        JOIN products p ON o.product_id = p.id
        GROUP BY p.name
        ORDER BY total_sold DESC
        LIMIT 5;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    
    chart_data = {
        "data": [go.Pie(labels=df['product_name'], values=df['total_sold'])],
        "layout": go.Layout(title="المنتجات الأكثر مبيعًا")
    }

    chart_json = json.dumps(chart_data, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template('top_products.html', chart_json=chart_json)

@app.route('/low-stock')
def low_stock():
    conn = get_connection()
    query = """
        SELECT name AS product_name, stock_qty
        FROM products
        WHERE stock_qty < 10
        ORDER BY stock_qty ASC;
    """
    df = pd.read_sql(query, conn)
    conn.close()

    chart_data = {
        "data": [go.Bar(
            x=df['product_name'],
            y=df['stock_qty'],
            marker=dict(
                color=df['stock_qty'],
                colorscale=[[0, 'red'], [0.5, 'orange'], [1, 'darkgoldenrod']],
                reversescale=False
            )
        )],
        "layout": go.Layout(
            title="المنتجات منخفضة المخزون",
            xaxis={"title": "المنتج"},
            yaxis={"title": "الكمية المتبقية"}
        )
    }

    chart_json = json.dumps(chart_data, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template('low_stock.html', chart_json=chart_json)

@app.route('/export-low-stock')
def export_low_stock():
    conn = get_connection()
    query = """
        SELECT name AS المنتج, stock_qty AS الكمية_المتبقية
        FROM products
        WHERE stock_qty < 10
        ORDER BY stock_qty ASC;
    """
    df = pd.read_sql(query, conn)
    conn.close()

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='منتجات منخفضة')

    output.seek(0)
    return send_file(output, download_name="تقرير_المنتجات_منخفضة.xlsx", as_attachment=True)

@app.route('/demand-forecast')
def demand_forecast():
    results = get_forecast()  
    products = [item['product'] for item in results]
    values = [item['predicted'] for item in results]

    chart_data = {
        "data": [go.Scatter(x=products, y=values, mode='lines+markers', line=dict(color='purple'))],
        "layout": go.Layout(title="توقع الطلب خلال الشهر القادم", xaxis={"title": "المنتج"}, yaxis={"title": "الكمية المتوقعة"})
    }

    chart_json = json.dumps(chart_data, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template("forecast.html", chart_json=chart_json)

@app.route('/dashboard')
def dashboard():
    conn = get_connection()
    products_query = "SELECT COUNT(*) AS total_products FROM products"
    total_products = pd.read_sql(products_query, conn)['total_products'][0]

    orders_query = "SELECT COUNT(*) AS total_orders FROM orders"
    total_orders = pd.read_sql(orders_query, conn)['total_orders'][0]

    low_stock_query = "SELECT COUNT(*) AS low_stock_count FROM products WHERE stock_qty < 10"
    low_stock_count = pd.read_sql(low_stock_query, conn)['low_stock_count'][0]

    daily_orders_query = """
        SELECT date as order_date, COUNT(*) AS order_count
        FROM orders
        GROUP BY date
        ORDER BY date DESC
        LIMIT 7;
    """
    df_orders = pd.read_sql(daily_orders_query, conn)
    conn.close()

    df_orders = df_orders.sort_values('order_date')  
    shipment_chart_data = {
        "data": [
            go.Bar(x=df_orders['order_date'], y=df_orders['order_count'], marker_color='#7c5fe9')
        ],
        "layout": go.Layout(title="عدد الطلبات خلال آخر 7 أيام", xaxis={"title": "التاريخ"}, yaxis={"title": "عدد الطلبات"})
    }

    return render_template("dashboard.html",
                           total_products=total_products,
                           total_shipments=total_orders,
                           low_stock_count=low_stock_count,
                           shipment_chart_data=json.dumps(shipment_chart_data, cls=plotly.utils.PlotlyJSONEncoder))

if __name__ == '__main__':
    app.run(debug=True)