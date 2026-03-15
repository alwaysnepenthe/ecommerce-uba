import pymysql
from flask import Flask, request, jsonify
import random

app = Flask(__name__)

# 数据库配置
DB_CONFIG = {
    'host': 'mysql',
    'user': 'root',
    'password': '171819ssj99!',
    'database': 'ecommerce_db',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# 安全的数据库连接函数
def get_db_connection():
    try:
        conn = pymysql.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"数据库连接失败: {str(e)}")
        raise

# 获取统计数据接口
@app.route('/api/stats')
def get_statistics():
    conn = None  # 初始化conn为None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 查询行为统计
        cursor.execute("""
            SELECT behavior_type, COUNT(*) as count 
            FROM user_behavior_logs 
            GROUP BY behavior_type
        """)
        stats = cursor.fetchall()
        return jsonify({"status": "success", "data": stats})
    
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    
    finally:
        if conn:  # 只有连接成功才关闭
            conn.close()

# 模拟数据生成接口
@app.route('/api/simulate_data', methods=['POST'])
def simulate_data():
    conn = None  # 初始化conn为None
    try:
        # 获取前端参数
        data = request.get_json()
        behavior_type = data.get('behavior_type', 'view')
        count = int(data.get('count', 1))
        
        # 连接数据库
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 批量插入模拟数据
        for _ in range(count):
            user_id = random.randint(1, 10)    # 随机用户ID 1-10
            product_id = random.randint(1, 20) # 随机商品ID 1-20
            ip = f"192.168.{random.randint(0,255)}.{random.randint(0,255)}" # 随机IP
            
            cursor.execute("""
                INSERT INTO user_behavior_logs (user_id, product_id, behavior_type, ip_address)
                VALUES (%s, %s, %s, %s)
            """, (user_id, product_id, behavior_type, ip))
        
        conn.commit()
        return jsonify({"status": "success", "message": f"成功生成{count}条{behavior_type}数据"})
    
    except Exception as e:
        if conn:  # 连接成功才回滚
            conn.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    
    finally:
        if conn:  # 连接成功才关闭
            conn.close()

# 模拟数据页面
@app.route('/simulate')
def simulate_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>模拟数据生成</title>
    </head>
    <body>
        <h1>用户行为数据模拟</h1>
        <div>
            <label>生成数量：</label>
            <input type="number" id="count" value="10" min="1" max="100">
        </div>
        <div>
            <label>行为类型：</label>
            <select id="behavior">
                <option value="view">浏览</option>
                <option value="purchase">购买</option>
            </select>
        </div>
        <button onclick="generateData()">生成数据</button>
        
        <script>
            async function generateData() {
                const count = document.getElementById('count').value;
                const behavior = document.getElementById('behavior').value;
                
                try {
                    const response = await fetch('/api/simulate_data', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({
                            count: count,
                            behavior_type: behavior
                        })
                    });
                    
                    const result = await response.json();
                    alert(result.message);
                } catch (error) {
                    alert('请求失败：' + error.message);
                }
            }
        </script>
    </body>
    </html>
    """

# 首页路由
@app.route('/')
def index():
    return '<h1>用户行为模拟系统</h1><a href="/simulate">前往模拟页面</a>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)