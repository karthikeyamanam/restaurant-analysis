import pandas as pd
from flask import Flask, render_template, jsonify
import os

app = Flask(__name__)

# Load and process data
CSV_PATH = 'restaurant_orders_500.csv'
try:
    df = pd.read_csv(CSV_PATH)
    # Ensure column names don't have trailing spaces just in case
    df.columns = df.columns.str.strip()
    df['order_time'] = pd.to_datetime(df['order_time'])
    df['hour'] = df['order_time'].dt.hour
    df['date'] = df['order_time'].dt.date
except Exception as e:
    print(f"Error loading CSV: {e}")
    df = pd.DataFrame()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/order_patterns')
def order_patterns():
    if df.empty:
        return jsonify({"error": "Data not available"})
    
    # Orders by date
    daily_orders = df.groupby('date').size().reset_index(name='count')
    daily_orders['date'] = daily_orders['date'].astype(str)
    
    return jsonify({
        "dates": daily_orders['date'].tolist(),
        "counts": daily_orders['count'].tolist()
    })

@app.route('/api/popular_dishes')
def popular_dishes():
    if df.empty:
        return jsonify({"error": "Data not available"})
    
    # Aggregate sales and counts
    dish_stats = df.groupby('dish_name').agg(
        order_count=('order_id', 'count'),
        total_revenue=('price', 'sum')
    ).reset_index().sort_values(by='order_count', ascending=False)
    
    return jsonify({
        "dishes": dish_stats['dish_name'].tolist(),
        "order_counts": dish_stats['order_count'].tolist(),
        "total_revenue": dish_stats['total_revenue'].tolist()
    })

@app.route('/api/peak_times')
def peak_times():
    if df.empty:
        return jsonify({"error": "Data not available"})
    
    # Orders by hour
    hourly_orders = df.groupby('hour').size().reset_index(name='count')
    
    # Ensure all 24 hours are represented
    all_hours = pd.DataFrame({'hour': range(24)})
    hourly_orders_full = pd.merge(all_hours, hourly_orders, on='hour', how='left').fillna(0)
    
    return jsonify({
        "hours": hourly_orders_full['hour'].tolist(),
        "counts": hourly_orders_full['count'].tolist()
    })

if __name__ == '__main__':
    # Run server
    app.run(debug=True, port=5000)
