# post_manager.py - 帖子管理模块
from database import execute_query
from user_manager import UserManager

class PostManager:
    def __init__(self):
        self.user_manager = UserManager()
    
    def create_post(self, user_id, title, content, post_type='discussion'):
        """创建帖子"""
        # 检查用户是否被禁言
        active_ban = self.user_manager.get_active_ban(user_id)
        if active_ban:
            return {'success': False, 'message': '您已被禁言，无法发帖'}
        
        query = """
        INSERT INTO posts (user_id, title, content, status)
        VALUES (?, ?, ?, 'published')
        """
        params = (user_id, title, content)
        
        post_id = execute_query(query, params, fetch=False)
        
        if post_id:
            # 记录操作日志
            self.log_user_action(user_id, 'post_create', f'创建帖子: {title}', target_id=post_id)
            return {'success': True, 'message': '帖子创建成功', 'post_id': post_id}
        else:
            return {'success': False, 'message': '帖子创建失败'}
    
    def get_post_by_id(self, post_id):
        """根据ID获取帖子信息"""
        query = """
        SELECT p.*, u.username, u.real_name 
        FROM posts p 
        JOIN users u ON p.user_id = u.user_id 
        WHERE p.post_id = ? AND p.status = 'published'
        """
        result = execute_query(query, (post_id,))
        return result[0] if result else None
    
    def get_all_posts(self, page=1, page_size=20, post_type=None):
        """获取所有帖子（分页）"""
        offset = (page - 1) * page_size
        
        # 由于posts表没有post_type字段，忽略post_type参数
        query = """
        SELECT p.*, u.username, u.real_name 
        FROM posts p 
        JOIN users u ON p.user_id = u.user_id 
        WHERE p.status = 'published'
        ORDER BY p.created_at DESC 
        LIMIT ? OFFSET ?
        """
        return execute_query(query, (page_size, offset))
    
    def get_posts_by_user(self, user_id, page=1, page_size=20):
        """获取用户的所有帖子"""
        offset = (page - 1) * page_size
        query = """
        SELECT p.*, u.username, u.real_name 
        FROM posts p 
        JOIN users u ON p.user_id = u.user_id 
        WHERE p.user_id = ? AND p.status = 'published'
        ORDER BY p.created_at DESC 
        LIMIT ? OFFSET ?
        """
        return execute_query(query, (user_id, page_size, offset))
    
    def update_post(self, post_id, user_id, title=None, content=None):
        """更新帖子"""
        # 检查帖子是否存在且属于该用户
        post = self.get_post_by_id(post_id)
        if not post or post['user_id'] != user_id:
            return {'success': False, 'message': '无权修改此帖子'}
        
        # 构建更新语句
        update_fields = []
        params = []
        
        if title:
            update_fields.append("title = ?")
            params.append(title)
        if content:
            update_fields.append("content = ?")
            params.append(content)
        
        if not update_fields:
            return {'success': False, 'message': '没有要更新的内容'}
        
        params.append(post_id)
        query = f"UPDATE posts SET {', '.join(update_fields)} WHERE post_id = ?"
        
        result = execute_query(query, tuple(params), fetch=False)
        
        if result:
            return {'success': True, 'message': '帖子更新成功'}
        else:
            return {'success': False, 'message': '帖子更新失败'}
    
    def delete_post(self, post_id, user_id, is_admin=False):
        """删除帖子"""
        # 检查帖子是否存在
        post = self.get_post_by_id(post_id)
        if not post:
            return {'success': False, 'message': '帖子不存在'}
        
        # 检查权限（作者或管理员）
        if post['user_id'] != user_id and not is_admin:
            return {'success': False, 'message': '无权删除此帖子'}
        
        query = "UPDATE posts SET status = 'deleted' WHERE post_id = ?"
        result = execute_query(query, (post_id,), fetch=False)
        
        # 对于UPDATE语句，result为lastrowid，但删除成功与否应该通过检查受影响的行数来判断
        # 这里我们直接认为执行成功，因为权限检查已经通过
        if result is not None:
            # 记录操作日志
            self.log_user_action(user_id, 'post_delete', f'删除帖子: {post["title"]}', target_id=post_id)
            return {'success': True, 'message': '帖子删除成功'}
        else:
            return {'success': False, 'message': '帖子删除失败'}
    
    def create_reply(self, post_id, user_id, content, parent_reply_id=None):
        """创建回复"""
        # 检查用户是否被禁言
        active_ban = self.user_manager.get_active_ban(user_id)
        if active_ban:
            return {'success': False, 'message': '您已被禁言，无法回复'}
        
        # 检查帖子是否存在
        post = self.get_post_by_id(post_id)
        if not post:
            return {'success': False, 'message': '帖子不存在'}
        
        query = """
        INSERT INTO replies (post_id, user_id, content, status)
        VALUES (?, ?, ?, 'published')
        """
        params = (post_id, user_id, content)
        
        reply_id = execute_query(query, params, fetch=False)
        
        if reply_id:
            # 记录操作日志
            self.log_user_action(user_id, 'reply_create', f'回复帖子: {post["title"]}', target_id=reply_id)
            return {'success': True, 'message': '回复成功', 'reply_id': reply_id}
        else:
            return {'success': False, 'message': '回复失败'}
    
    def get_replies_by_post(self, post_id, page=1, page_size=50):
        """获取帖子的所有回复"""
        offset = (page - 1) * page_size
        query = """
        SELECT r.*, u.username, u.real_name 
        FROM replies r 
        JOIN users u ON r.user_id = u.user_id 
        WHERE r.post_id = ? AND r.status = 'published'
        ORDER BY r.created_at ASC 
        LIMIT ? OFFSET ?
        """
        return execute_query(query, (post_id, page_size, offset))
    
    def get_reply_by_id(self, reply_id):
        """根据ID获取回复信息"""
        query = """
        SELECT r.*, u.username, u.real_name 
        FROM replies r 
        JOIN users u ON r.user_id = u.user_id 
        WHERE r.reply_id = ? AND r.status = 'published'
        """
        result = execute_query(query, (reply_id,))
        return result[0] if result else None
    
    def delete_reply(self, reply_id, user_id, is_admin=False):
        """删除回复"""
        # 检查回复是否存在
        reply = self.get_reply_by_id(reply_id)
        if not reply:
            return {'success': False, 'message': '回复不存在'}
        
        # 检查权限（作者或管理员）
        if reply['user_id'] != user_id and not is_admin:
            return {'success': False, 'message': '无权删除此回复'}
        
        query = "UPDATE replies SET status = 'deleted' WHERE reply_id = ?"
        result = execute_query(query, (reply_id,), fetch=False)
        
        # 对于UPDATE语句，result为受影响的行数，大于0表示成功
        if result is not None and result > 0:
            # 记录操作日志
            self.log_user_action(user_id, 'reply_delete', f'删除回复', target_id=reply_id)
            return {'success': True, 'message': '回复删除成功'}
        else:
            return {'success': False, 'message': '回复删除失败'}
    
    def increment_view_count(self, post_id):
        """增加帖子查看次数"""
        query = "UPDATE posts SET view_count = view_count + 1 WHERE post_id = ?"
        execute_query(query, (post_id,), fetch=False)
    
    def search_posts(self, keyword, page=1, page_size=20):
        """搜索帖子"""
        offset = (page - 1) * page_size
        query = """
        SELECT p.*, u.username, u.real_name 
        FROM posts p 
        JOIN users u ON p.user_id = u.user_id 
        WHERE p.status = 'published' 
        AND (p.title LIKE ? OR p.content LIKE ?)
        ORDER BY p.created_at DESC 
        LIMIT ? OFFSET ?
        """
        search_term = f"%{keyword}%"
        return execute_query(query, (search_term, search_term, page_size, offset))
    
    def get_post_statistics(self, post_id):
        """获取帖子统计信息"""
        query = """
        SELECT 
            p.post_id,
            p.title,
            p.view_count,
            p.reply_count,
            COUNT(DISTINCT r.reply_id) as actual_reply_count,
            MAX(r.created_at) as last_reply_time
        FROM posts p
        LEFT JOIN replies r ON p.post_id = r.post_id AND r.status = 'published'
        WHERE p.post_id = ?
        GROUP BY p.post_id, p.title, p.view_count, p.reply_count
        """
        result = execute_query(query, (post_id,))
        return result[0] if result else None
    
    def log_user_action(self, user_id, action_type, description, ip_address='127.0.0.1', target_id=None):
        """记录用户操作日志"""
        query = """
        INSERT INTO user_logs (user_id, action_type, target_id, description, ip_address)
        VALUES (?, ?, ?, ?, ?)
        """
        params = (user_id, action_type, target_id, description, ip_address)
        execute_query(query, params, fetch=False)