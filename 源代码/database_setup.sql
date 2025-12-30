-- 校园论坛人员信息管理系统 - 数据库初始化脚本

-- 创建数据库
CREATE DATABASE IF NOT EXISTS campus_forum CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE campus_forum;

-- 1. 用户表
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    real_name VARCHAR(50),
    student_id VARCHAR(20) UNIQUE,
    user_type ENUM('student', 'teacher', 'admin') DEFAULT 'student',
    status ENUM('active', 'banned', 'deleted') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_student_id (student_id),
    INDEX idx_status (status),
    INDEX idx_user_type (user_type)
);

-- 2. 帖子表
CREATE TABLE posts (
    post_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    post_type ENUM('discussion', 'question', 'announcement') DEFAULT 'discussion',
    status ENUM('published', 'deleted', 'locked') DEFAULT 'published',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    view_count INT DEFAULT 0,
    reply_count INT DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    INDEX idx_status (status),
    INDEX idx_post_type (post_type)
);

-- 3. 回复表
CREATE TABLE replies (
    reply_id INT PRIMARY KEY AUTO_INCREMENT,
    post_id INT NOT NULL,
    user_id INT NOT NULL,
    parent_reply_id INT NULL,
    content TEXT NOT NULL,
    status ENUM('published', 'deleted') DEFAULT 'published',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (parent_reply_id) REFERENCES replies(reply_id) ON DELETE CASCADE,
    INDEX idx_post_id (post_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    INDEX idx_parent_reply_id (parent_reply_id)
);

-- 4. 用户禁言表
CREATE TABLE user_bans (
    ban_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    admin_id INT NOT NULL,
    reason VARCHAR(500),
    ban_type ENUM('temporary', 'permanent') DEFAULT 'temporary',
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL,
    status ENUM('active', 'expired', 'revoked') DEFAULT 'active',
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (admin_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_end_time (end_time)
);

-- 5. 用户操作日志表
CREATE TABLE user_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    action_type ENUM('login', 'logout', 'register', 'post_create', 'post_delete', 'reply_create', 'reply_delete', 'ban_user', 'unban_user') NOT NULL,
    target_id INT NULL,
    description VARCHAR(500),
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_action_type (action_type),
    INDEX idx_created_at (created_at)
);

-- 创建视图

-- 用户发帖统计视图
CREATE VIEW user_post_stats AS
SELECT 
    u.user_id,
    u.username,
    u.real_name,
    u.user_type as role,
    COUNT(DISTINCT p.post_id) as post_count,
    COUNT(DISTINCT r.reply_id) as reply_count,
    MAX(p.created_at) as last_post_time,
    MAX(r.created_at) as last_reply_time
FROM users u
LEFT JOIN posts p ON u.user_id = p.user_id AND p.status = 'published'
LEFT JOIN replies r ON u.user_id = r.user_id AND r.status = 'published'
GROUP BY u.user_id, u.username, u.real_name, u.user_type;

-- 活跃用户视图
CREATE VIEW active_users_view AS
SELECT 
    u.user_id,
    u.username,
    u.real_name,
    u.user_type as role,
    u.last_login,
    COUNT(DISTINCT p.post_id) as recent_posts,
    COUNT(DISTINCT r.reply_id) as recent_replies
FROM users u
LEFT JOIN posts p ON u.user_id = p.user_id 
    AND p.status = 'published' 
    AND p.created_at >= datetime('now', '-7 days')
LEFT JOIN replies r ON u.user_id = r.user_id 
    AND r.status = 'published' 
    AND r.created_at >= datetime('now', '-7 days')
WHERE u.status = 'active'
GROUP BY u.user_id, u.username, u.real_name, u.user_type, u.last_login
HAVING (recent_posts + recent_replies) > 0;

-- 被禁言用户视图
CREATE VIEW banned_users_view AS
SELECT 
    u.user_id,
    u.username,
    u.real_name,
    ub.ban_id,
    ub.reason,
    ub.ban_type,
    ub.start_time,
    ub.end_time,
    admin.username as banned_by
FROM users u
JOIN user_bans ub ON u.user_id = ub.user_id
JOIN users admin ON ub.admin_id = admin.user_id
WHERE ub.status = 'active' AND u.status = 'banned';

-- 帖子回复统计视图
CREATE VIEW post_reply_counts AS
SELECT 
    p.post_id,
    p.title,
    p.user_id,
    u.username as author,
    p.created_at,
    p.view_count,
    p.reply_count,
    COUNT(DISTINCT r.reply_id) as actual_reply_count,
    MAX(r.created_at) as last_reply_time
FROM posts p
JOIN users u ON p.user_id = u.user_id
LEFT JOIN replies r ON p.post_id = r.post_id AND r.status = 'published'
WHERE p.status = 'published'
GROUP BY p.post_id, p.title, p.user_id, u.username, p.created_at, p.view_count, p.reply_count;

-- 创建触发器

-- 触发器1：自动更新帖子回复数量
CREATE TRIGGER update_post_reply_count
AFTER INSERT ON replies
FOR EACH ROW
BEGIN
    UPDATE posts 
    SET reply_count = (
        SELECT COUNT(*) 
        FROM replies 
        WHERE post_id = NEW.post_id 
        AND status = 'published'
    )
    WHERE post_id = NEW.post_id;
END;

-- 触发器2：自动记录用户操作日志
CREATE TRIGGER log_user_register
AFTER INSERT ON users
FOR EACH ROW
BEGIN
    INSERT INTO user_logs (user_id, action_type, description, ip_address)
    VALUES (NEW.user_id, 'register', '用户注册: ' || NEW.username, '127.0.0.1');
END;

-- 触发器3：检查用户禁言状态
CREATE TRIGGER check_user_ban_status
BEFORE UPDATE ON user_bans
FOR EACH ROW
BEGIN
    IF NEW.status = 'active' AND NEW.end_time IS NOT NULL AND NEW.end_time < datetime('now') THEN
        SET NEW.status = 'expired';
        UPDATE users SET status = 'active' WHERE user_id = NEW.user_id;
    END IF;
END;

-- 插入测试数据
INSERT INTO users (username, password, email, real_name, student_id, user_type) VALUES
('admin', 'hashed_password_123', 'admin@campus.edu', '系统管理员', 'A001', 'admin'),
('teacher1', 'hashed_password_456', 'teacher1@campus.edu', '张老师', 'T001', 'teacher'),
('student1', 'hashed_password_789', 'student1@campus.edu', '李同学', 'S001', 'student'),
('student2', 'hashed_password_abc', 'student2@campus.edu', '王同学', 'S002', 'student');

INSERT INTO posts (user_id, title, content, post_type) VALUES
(1, '欢迎来到校园论坛', '欢迎大家使用校园论坛系统！', 'announcement'),
(2, '关于课程安排的通知', '本学期课程安排如下...', 'announcement'),
(3, '学习交流：Python编程', '有没有同学一起学习Python？', 'discussion'),
(4, '求助：数据结构问题', '关于二叉树遍历的问题...', 'question');

INSERT INTO replies (post_id, user_id, content) VALUES
(1, 2, '感谢管理员！'),
(1, 3, '系统很好用！'),
(3, 4, '我也在学Python，一起交流吧！'),
(4, 2, '二叉树遍历有前序、中序、后序三种方式...');