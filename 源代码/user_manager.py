# user_manager.py - 用户管理模块
import hashlib
import datetime
from database import execute_query

class UserManager:
    def __init__(self):
        pass
    
    @staticmethod
    def hash_password(password):
        """密码加密"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, password, email, real_name=None, student_id=None, user_type='student'):
        """用户注册"""
        # 检查用户名是否已存在
        if self.get_user_by_username(username):
            return {'success': False, 'message': '用户名已存在'}
        
        # 检查邮箱是否已存在
        if self.get_user_by_email(email):
            return {'success': False, 'message': '邮箱已存在'}
        
        # 检查学号是否已存在
        if student_id and self.get_user_by_student_id(student_id):
            return {'success': False, 'message': '学号已存在'}
        
        # 加密密码
        hashed_password = self.hash_password(password)
        
        # 插入用户数据
        query = """
        INSERT INTO users (username, password, email, real_name, student_id, user_type, status)
        VALUES (?, ?, ?, ?, ?, ?, 'active')
        """
        params = (username, hashed_password, email, real_name, student_id, user_type)
        
        user_id = execute_query(query, params, fetch=False)
        
        if user_id:
            # 记录用户注册日志
            self.log_user_action(user_id, 'register', f'用户注册: {username}')
            return {'success': True, 'message': '注册成功', 'user_id': user_id}
        else:
            return {'success': False, 'message': '注册失败'}
    
    def login_user(self, username, password, ip_address='127.0.0.1'):
        """用户登录"""
        # 获取用户信息
        user = self.get_user_by_username(username)
        if not user:
            return {'success': False, 'message': '用户名不存在'}
        
        # 检查用户状态
        if user['status'] == 'deleted':
            return {'success': False, 'message': '该用户已被删除'}
        
        # 验证密码
        hashed_password = self.hash_password(password)
        if user['password'] != hashed_password:
            return {'success': False, 'message': '密码错误'}
        
        # 更新最后登录时间
        self.update_last_login(user['user_id'])
        
        # 记录登录日志
        self.log_user_action(user['user_id'], 'login', f'用户登录', ip_address)
        
        # 检查用户是否被禁言
        active_ban = self.get_active_ban(user['user_id'])
        is_banned = active_ban is not None
        
        return {
            'success': True, 
            'message': '登录成功' + (' (您已被禁言，无法发帖和回复)' if is_banned else ''), 
            'user': {
                'user_id': user['user_id'],
                'username': user['username'],
                'email': user['email'],
                'real_name': user['real_name'],
                'role': user['user_type'],
                'is_banned': is_banned
            }
        }
    
    def logout_user(self, user_id, ip_address='127.0.0.1'):
        """用户注销"""
        self.log_user_action(user_id, 'logout', f'用户注销', ip_address)
        return {'success': True, 'message': '注销成功'}
    
    def get_user_by_username(self, username):
        """根据用户名获取用户信息"""
        query = "SELECT * FROM users WHERE username = ?"
        result = execute_query(query, (username,))
        return result[0] if result else None
    
    def get_user_by_email(self, email):
        """根据邮箱获取用户信息"""
        query = "SELECT * FROM users WHERE email = ?"
        result = execute_query(query, (email,))
        return result[0] if result else None
    
    def get_user_by_student_id(self, student_id):
        """根据学号获取用户信息"""
        query = "SELECT * FROM users WHERE student_id = ?"
        result = execute_query(query, (student_id,))
        return result[0] if result else None
    
    def get_user_by_id(self, user_id):
        """根据用户ID获取用户信息"""
        query = "SELECT * FROM users WHERE user_id = ?"
        result = execute_query(query, (user_id,))
        return result[0] if result else None
    
    def update_last_login(self, user_id):
        """更新最后登录时间"""
        query = "UPDATE users SET last_login = datetime('now') WHERE user_id = ?"
        execute_query(query, (user_id,), fetch=False)
    
    def ban_user(self, user_id, admin_id, reason, ban_type='temporary', duration_days=None, duration_hours=None):
        """禁言用户"""
        # 检查用户是否存在
        user = self.get_user_by_id(user_id)
        if not user:
            return {'success': False, 'message': '用户不存在'}
        
        # 检查用户是否已被禁言
        active_ban = self.get_active_ban(user_id)
        if active_ban:
            return {'success': False, 'message': '该用户已被禁言'}
        
        # 计算禁言结束时间
        end_time = None
        if ban_type == 'temporary':
            if duration_hours:
                # 小时级别的禁言
                end_time = f"datetime('now', '+{duration_hours} hours')"
            elif duration_days:
                # 天级别的禁言
                end_time = f"datetime('now', '+{duration_days} days')"
            else:
                # 默认7天
                end_time = "datetime('now', '+7 days')"
        elif ban_type == 'permanent':
            end_time = None  # 永久禁言
        
        # 插入禁言记录
        query = """
        INSERT INTO user_bans (user_id, admin_id, reason, ban_type, end_time, status)
        VALUES (?, ?, ?, ?, ?, 'active')
        """
        params = (user_id, admin_id, reason, ban_type, end_time)
        
        ban_id = execute_query(query, params, fetch=False)
        
        if ban_id:
            # 更新用户状态
            self.update_user_status(user_id, 'banned')
            
            # 记录操作日志
            self.log_user_action(admin_id, 'ban_user', f'禁言用户: {user["username"]}', target_id=user_id)
            
            return {'success': True, 'message': '禁言成功', 'ban_id': ban_id}
        else:
            return {'success': False, 'message': '禁言失败'}
    
    def unban_user(self, user_id, admin_id, reason=None):
        """解除用户禁言"""
        # 获取活跃的禁言记录
        active_ban = self.get_active_ban(user_id)
        if not active_ban:
            return {'success': False, 'message': '该用户未被禁言'}
        
        # 更新禁言记录状态
        query = "UPDATE user_bans SET status = 'revoked' WHERE ban_id = ?"
        execute_query(query, (active_ban['ban_id'],), fetch=False)
        
        # 更新用户状态
        self.update_user_status(user_id, 'active')
        
        # 记录操作日志
        user = self.get_user_by_id(user_id)
        self.log_user_action(admin_id, 'unban_user', f'解除禁言: {user["username"]}', target_id=user_id)
        
        return {'success': True, 'message': '解除禁言成功'}
    
    def get_active_ban(self, user_id):
        """获取用户的活跃禁言记录"""
        query = """
        SELECT * FROM user_bans 
        WHERE user_id = ? AND status = 'active' 
        AND (end_time IS NULL OR end_time > datetime('now'))
        """
        result = execute_query(query, (user_id,))
        return result[0] if result else None
    
    def update_user_status(self, user_id, status):
        """更新用户状态"""
        query = "UPDATE users SET status = ? WHERE user_id = ?"
        execute_query(query, (status, user_id), fetch=False)
    
    def log_user_action(self, user_id, action_type, description, ip_address='127.0.0.1', target_id=None):
        """记录用户操作日志"""
        query = """
        INSERT INTO user_logs (user_id, action_type, target_id, description, ip_address)
        VALUES (?, ?, ?, ?, ?)
        """
        params = (user_id, action_type, target_id, description, ip_address)
        execute_query(query, params, fetch=False)
    
    def get_user_statistics(self, user_id):
        """获取用户统计信息"""
        query = """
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
        WHERE u.user_id = ?
        GROUP BY u.user_id, u.username, u.real_name, u.user_type
        """
        result = execute_query(query, (user_id,))
        return result[0] if result else None
    
    def get_user_total_views(self, user_id):
        """获取用户帖子的总浏览量"""
        query = """
        SELECT COALESCE(SUM(p.view_count), 0) as total_views
        FROM posts p
        WHERE p.user_id = ? AND p.status = 'published'
        """
        result = execute_query(query, (user_id,))
        return result[0]['total_views'] if result and result[0] else 0
    
    def get_all_users(self, page=1, page_size=20):
        """获取所有用户列表（分页）"""
        offset = (page - 1) * page_size
        query = """
        SELECT 
            u.user_id, 
            u.username, 
            u.email, 
            u.real_name, 
            u.student_id, 
            u.user_type as role, 
            u.status, 
            u.created_at, 
            u.last_login,
            CASE WHEN ub.ban_id IS NOT NULL THEN 1 ELSE 0 END as is_banned
        FROM users u
        LEFT JOIN user_bans ub ON u.user_id = ub.user_id 
            AND ub.status = 'active' 
            AND (ub.end_time IS NULL OR ub.end_time > datetime('now'))
        ORDER BY u.created_at DESC 
        LIMIT ? OFFSET ?
        """
        return execute_query(query, (page_size, offset))
    
    def search_users(self, keyword, page=1, page_size=20):
        """搜索用户"""
        offset = (page - 1) * page_size
        query = """
        SELECT user_id, username, email, real_name, student_id, user_type as role, status, created_at, last_login
        FROM users 
        WHERE username LIKE ? OR real_name LIKE ? OR email LIKE ? OR student_id LIKE ?
        ORDER BY created_at DESC 
        LIMIT ? OFFSET ?
        """
        search_term = f"%{keyword}%"
        return execute_query(query, (search_term, search_term, search_term, search_term, page_size, offset))
    
    def search_users_for_advanced_search(self, keyword):
        """高级搜索专用：搜索用户（返回完整信息）"""
        query = """
        SELECT 
            u.user_id,
            u.username,
            u.email,
            u.real_name,
            u.student_id,
            u.user_type as role,
            u.status,
            u.created_at,
            u.last_login,
            COUNT(DISTINCT p.post_id) as post_count,
            COUNT(DISTINCT r.reply_id) as reply_count,
            CASE WHEN ub.ban_id IS NOT NULL THEN 1 ELSE 0 END as is_banned
        FROM users u
        LEFT JOIN posts p ON u.user_id = p.user_id AND p.status = 'published'
        LEFT JOIN replies r ON u.user_id = r.user_id AND r.status = 'published'
        LEFT JOIN user_bans ub ON u.user_id = ub.user_id 
            AND ub.status = 'active' 
            AND (ub.end_time IS NULL OR ub.end_time > datetime('now'))
        WHERE u.username LIKE ? OR u.real_name LIKE ? OR u.email LIKE ? OR u.student_id LIKE ?
        GROUP BY u.user_id, u.username, u.email, u.real_name, u.student_id, u.user_type, u.status, u.created_at, u.last_login
        ORDER BY u.created_at DESC
        """
        search_term = f"%{keyword}%"
        return execute_query(query, (search_term, search_term, search_term, search_term))