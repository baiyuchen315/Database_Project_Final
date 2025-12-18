# webapp/app.py
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import sys
import os

# 将上级目录加入路径，以便导入 ml_module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from ml_module.analyze_reviews import run_analysis

app = Flask(__name__)

# 数据库配置
DB_PASSWORD = 'My_password_here' 

app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://root:{DB_PASSWORD}@localhost/retail_db?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

@app.route('/')
def dashboard():
    # 查询1: 存在风险的产品 (平均情感分数 < 0)
    risk_sql = text("""
        SELECT p.Product_ID, p.Name, AVG(r.Sentiment_Score) as Avg_Score, COUNT(r.Review_ID) as Review_Count
        FROM Product p
        JOIN Customer_Review r ON p.Product_ID = r.Product_ID
        GROUP BY p.Product_ID, p.Name
        HAVING Avg_Score < 0
        ORDER BY Avg_Score ASC
    """)
    risk_products = db.session.execute(risk_sql).fetchall()

    # 查询2: 最新评论
    reviews_sql = text("SELECT Review_Text, Sentiment_Score FROM Customer_Review ORDER BY Created_At DESC LIMIT 5")
    recent_reviews = db.session.execute(reviews_sql).fetchall()

    return render_template('dashboard.html', risk_products=risk_products, recent_reviews=recent_reviews)

@app.route('/analyze', methods=['POST'])
def analyze():
    # 触发 ML 管道
    run_analysis()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
