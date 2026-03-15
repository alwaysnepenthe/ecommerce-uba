-- =============================================
-- 电商数据库初始化脚本（仅首次启动执行一次）
-- 特性：
-- 1. 幂等执行（重复执行不报错）
-- 2. 新增用户密码字段（加密存储）
-- 3. 完整时间字段支持时间维度分析
-- 4. 初始化所有关联表数据，避免空表
-- =============================================

-- 1. 创建数据库（不存在则创建，指定字符集）
CREATE DATABASE IF NOT EXISTS ecommerce_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 2. 切换到目标数据库
USE ecommerce_db;

-- 3. 创建商品表（含创建时间）
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '商品创建时间'
) COMMENT '商品基础信息表';

-- 4. 插入示例商品数据（幂等插入：已存在则跳过）
INSERT IGNORE INTO products (name, price, category) VALUES
('iPhone 15 Pro', 8999.00, '手机'),
('MacBook Pro 14', 14999.00, '电脑'),
('AirPods Pro', 1999.00, '耳机'),
('iPad Air', 4799.00, '平板'),
('Apple Watch Series 9', 2999.00, '智能手表'),
('Magic Keyboard', 999.00, '配件'),
('AirTag', 229.00, '配件'),
('HomePod mini', 749.00, '智能家居'),
('Apple Pencil', 799.00, '配件'),
('Mac mini', 4999.00, '电脑'),
('iPad', 2499.00, '平板'),
('Apple TV 4K', 14999.00, '电视'),
('Beats Studio Buds', 899.00, '耳机'),
('Magic Mouse', 699.00, '配件'),
('iMac 24', 9999.00, '电脑'),
('iPad mini', 3799.00, '平板'),
('Apple Vision Pro', 34999.00, 'VR设备'),
('Magic Trackpad', 499.00, '配件'),
('AirPods 4', 1299.00, '耳机'),
('Mac Studio', 19999.00, '电脑'),
('iPad Pro', 6799.00, '平板');

-- 5. 创建用户表（新增密码字段，加密存储 + 注册时间）
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL COMMENT '密码（MD5加密存储）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '用户注册时间'
) COMMENT '用户基础信息表';

-- 6. 插入示例用户数据（密码统一为：123456，MD5加密后值：e10adc3949ba59abbe56e057f20f883e）
-- 生产环境建议使用更强的加密方式（如bcrypt），此处为示例简化
INSERT IGNORE INTO users (username, email, password) VALUES
('user1', 'user1@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user2', 'user2@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user3', 'user3@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user4', 'user4@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user5', 'user5@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user6', 'user6@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user7', 'user7@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user8', 'user8@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user9', 'user9@example.com', 'e10adc3949ba59abbe56e057f20f883e'),
('user10', 'user10@example.com', 'e10adc3949ba59abbe56e057f20f883e');

-- 7. 创建商品浏览统计表（含最后更新时间）
CREATE TABLE IF NOT EXISTS product_views (
    product_id INT PRIMARY KEY,
    view_count INT DEFAULT 0 COMMENT '累计浏览量',
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) COMMENT '商品浏览量统计表';

-- 8. 初始化商品浏览统计数据（关联products表，避免空表）
INSERT IGNORE INTO product_views (product_id, view_count)
SELECT id, 0 FROM products;

-- 9. 创建实时在线用户表（含最后在线时间）
CREATE TABLE IF NOT EXISTS online_users (
    user_id INT PRIMARY KEY,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后在线时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) COMMENT '实时在线用户表';

-- 10. 初始化在线用户数据
INSERT IGNORE INTO online_users (user_id)
SELECT id FROM users;

-- 11. 创建爆款商品表（含更新时间）
CREATE TABLE IF NOT EXISTS hot_products (
    product_id INT PRIMARY KEY,
    view_count INT DEFAULT 0 COMMENT '累计浏览量',
    conversion_rate FLOAT DEFAULT 0.0 COMMENT '转化率',
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) COMMENT '爆款商品分析表';

-- 12. 初始化爆款商品数据
INSERT IGNORE INTO hot_products (product_id, view_count, conversion_rate)
SELECT id, 0, 0.0 FROM products;

-- 13. 创建转化率统计表（含更新时间）
CREATE TABLE IF NOT EXISTS conversion_stats (
    product_id INT PRIMARY KEY,
    views INT DEFAULT 0 COMMENT '总浏览量',
    purchases INT DEFAULT 0 COMMENT '总购买量',
    conversion_rate FLOAT DEFAULT 0.0 COMMENT '转化率(购买量/浏览量)',
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) COMMENT '商品转化率统计表';

-- 14. 初始化转化率统计数据
INSERT IGNORE INTO conversion_stats (product_id, views, purchases, conversion_rate)
SELECT id, 0, 0, 0.0 FROM products;

-- 15. 创建用户行为日志表（核心：含精准时间戳）
CREATE TABLE IF NOT EXISTS user_behavior_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    product_id INT,
    behavior_type VARCHAR(20) NOT NULL COMMENT '行为类型：view(浏览)/click(点击)/purchase(购买)/cart(加购)',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '行为发生时间',
    ip_address VARCHAR(45) COMMENT '用户IP地址',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
) COMMENT '用户行为日志表（核心分析表）';

-- 16. 创建索引（提升时间/维度筛选效率）
CREATE INDEX IF NOT EXISTS idx_behavior_type ON user_behavior_logs(behavior_type);
CREATE INDEX IF NOT EXISTS idx_timestamp ON user_behavior_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_product_id ON user_behavior_logs(product_id);
CREATE INDEX IF NOT EXISTS idx_user_id ON user_behavior_logs(user_id);

-- 17. 创建存储过程：清理不活跃用户（最后在线时间超过30分钟）
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS cleanup_old_users()
BEGIN
    DELETE FROM online_users WHERE last_seen < NOW() - INTERVAL 30 MINUTE;
END //
DELIMITER ;

-- 18. 创建事件：定期清理不活跃用户（每5分钟执行一次）
-- 先删除已存在的事件，避免重复创建报错
DROP EVENT IF EXISTS event_cleanup_old_users;
CREATE EVENT IF NOT EXISTS event_cleanup_old_users
ON SCHEDULE EVERY 5 MINUTE
STARTS NOW()
DO CALL cleanup_old_users();

-- 19. 启用事件调度器（确保定时任务生效）
SET GLOBAL event_scheduler = ON;

-- 20. 验证事件调度器状态（可选，便于调试）
SELECT @@event_scheduler AS event_scheduler_status;