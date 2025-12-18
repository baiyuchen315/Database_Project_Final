# ml_module/analyze_reviews.py
from textblob import TextBlob
from sqlalchemy import create_engine, text
import pandas as pd

# === 数据库配置 ===
DB_USER = 'root'
DB_PASSWORD = 'Your_password_here' 
DB_HOST = 'localhost'
DB_NAME = 'retail_db'

# 创建连接
connection_str = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(connection_str)

def run_analysis():
    print("--- Initiate the ML Sentiment Analysis Task ---")
    
    # 1. 从数据库读取评论
    query = "SELECT Review_ID, Review_Text, Sentiment_Score FROM Customer_Review"
    try:
        df = pd.read_sql(query, engine)
    except Exception as e:
        print(f"读取数据库失败: {e}")
        return

    print(f"Obtain {len(df)} comments。Analyzing...")
    
    if df.empty:
        print("警告: 数据库无数据。")
        return

    # 2. 应用 ML 模型 (TextBlob)
    def get_sentiment(text):
        if not text: return 0.0
        # 计算分数
        score = TextBlob(str(text)).sentiment.polarity
        
        # 【调试点 1】打印每一条的计算结果
        # 如果这里打印出来的 Score 都是 0.0，说明 TextBlob 无法识别您的文本（可能是中文问题）
        print(f"DEBUG [Calculating] - Text: {str(text)[:15]}... => Score: {score}")
        
        return score

    df['Sentiment_Score'] = df['Review_Text'].apply(get_sentiment)

    # 【调试点 2】打印最终准备写入的数据概览
    print("\nDEBUG [Ready to update] - Preview Data:")
    print(df[['Review_Text', 'Sentiment_Score']].head())
    print("-" * 30)

    # 3. 将结果写回数据库
    with engine.begin() as conn:
        for index, row in df.iterrows():
            score = row['Sentiment_Score']
            rid = row['Review_ID']

            print(f"DEBUG [Updating DB] - ID: {rid}, Saving Score: {score}")

            sql = text("UPDATE Customer_Review SET Sentiment_Score = :score WHERE Review_ID = :rid")
            conn.execute(sql, {"score": score, "rid": rid})
            
    print("DB Updating Completed. Finish Analyze")
    print("----------------------------")

if __name__ == "__main__":
    run_analysis()
