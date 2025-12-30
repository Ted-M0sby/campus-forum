# complex_queries.py - 复杂查询功能模块
from database import execute_query

class ComplexQueries:
    def __init__(self):
        pass
    
    def get_user_post_statistics(self):
        """获取用户发帖统计（多表连接查询）"""
        query = """
        SELECT 
            u.user_id,
            u.username,
            u.real_name,
            u.user_type as role,
            COUNT(DISTINCT p.post_id) as total_posts,
            COUNT(DISTINCT r.reply_id) as total_replies,
            MAX(p.created_at) as last_post_time,
            MAX(r.created_at) as last_reply_time,
            SUM(p.view_count) as total_views,
            SUM(p.reply_count) as total_post_replies
        FROM users u
        LEFT JOIN posts p ON u.user_id = p.user_id AND p.status = 'published'
        LEFT JOIN replies r ON u.user_id = r.user_id AND r.status = 'published'
        WHERE u.status = 'active'
        GROUP BY u.user_id, u.username, u.real_name, u.user_type
        ORDER BY total_posts DESC, total_replies DESC
        """
        return execute_query(query)
    
    def get_active_users_last_7_days(self):
        """获取最近7天活跃用户（按发帖回复时间统计）"""
        query = """
        SELECT 
            u.user_id,
            u.username,
            u.real_name,
            u.user_type,
            (
                SELECT COUNT(*) 
                FROM posts p 
                WHERE p.user_id = u.user_id 
                AND p.status = 'published'
                AND p.created_at >= datetime('now', '-7 days')
            ) as recent_posts,
            (
                SELECT COUNT(*) 
                FROM replies r 
                WHERE r.user_id = u.user_id 
                AND r.status = 'published'
                AND r.created_at >= datetime('now', '-7 days')
            ) as recent_replies,
            (
                SELECT COUNT(*) 
                FROM posts p 
                WHERE p.user_id = u.user_id 
                AND p.status = 'published'
            ) as total_posts,
            (
                SELECT COUNT(*) 
                FROM replies r 
                WHERE r.user_id = u.user_id 
                AND r.status = 'published'
            ) as total_replies,
            u.last_login
        FROM users u
        WHERE u.status = 'active'
        AND (
            EXISTS (SELECT 1 FROM posts p WHERE p.user_id = u.user_id AND p.status = 'published' AND p.created_at >= datetime('now', '-7 days'))
            OR EXISTS (SELECT 1 FROM replies r WHERE r.user_id = u.user_id AND r.status = 'published' AND r.created_at >= datetime('now', '-7 days'))
        )
        ORDER BY (recent_posts + recent_replies) DESC, (total_posts + total_replies) DESC
        """
        return execute_query(query)
    
    def get_all_active_users_by_contribution(self):
        """获取所有发帖回复的活跃用户并按发帖回复量排名"""
        query = """
        SELECT 
            u.user_id,
            u.username,
            u.real_name,
            u.user_type,
            (
                SELECT COUNT(*) 
                FROM posts p 
                WHERE p.user_id = u.user_id 
                AND p.status = 'published'
            ) as total_posts,
            (
                SELECT COUNT(*) 
                FROM replies r 
                WHERE r.user_id = u.user_id 
                AND r.status = 'published'
            ) as total_replies,
            (
                SELECT COUNT(*) 
                FROM posts p 
                WHERE p.user_id = u.user_id 
                AND p.status = 'published'
            ) + (
                SELECT COUNT(*) 
                FROM replies r 
                WHERE r.user_id = u.user_id 
                AND r.status = 'published'
            ) as total_contributions,
            u.last_login
        FROM users u
        WHERE u.status = 'active'
        AND (
            EXISTS (SELECT 1 FROM posts p WHERE p.user_id = u.user_id AND p.status = 'published')
            OR EXISTS (SELECT 1 FROM replies r WHERE r.user_id = u.user_id AND r.status = 'published')
        )
        ORDER BY total_contributions DESC, total_posts DESC, total_replies DESC
        """
        return execute_query(query)
    
    def get_popular_posts_with_replies(self, limit=10):
        """获取热门帖子及其回复统计（多表连接 + 聚合）"""
        query = """
        SELECT 
            p.post_id,
            p.title,
            p.content,
            p.post_type,
            p.view_count,
            p.reply_count,
            p.created_at,
            u.username as author_name,
            u.real_name as author_real_name,
            (
                SELECT COUNT(*) 
                FROM replies r 
                WHERE r.post_id = p.post_id 
                AND r.status = 'published'
            ) as actual_reply_count,
            (
                SELECT MAX(created_at) 
                FROM replies r 
                WHERE r.post_id = p.post_id 
                AND r.status = 'published'
            ) as last_reply_time,
            -- 计算热度分数：回复重要性高于浏览量
            (p.reply_count * 10 + p.view_count * 1) as hot_score
        FROM posts p
        JOIN users u ON p.user_id = u.user_id
        WHERE p.status = 'published'
        ORDER BY hot_score DESC, last_reply_time DESC
        LIMIT ?
        """
        return execute_query(query, (limit,))
    
    def get_user_ban_history(self, user_id):
        """获取用户禁言历史（多表连接 + 子查询）"""
        query = """
        SELECT 
            ub.ban_id,
            ub.reason,
            ub.ban_type,
            ub.start_time,
            ub.end_time,
            ub.status as ban_status,
            admin.username as banned_by,
            admin.real_name as admin_real_name,
            (
                SELECT COUNT(*) 
                FROM user_logs ul 
                WHERE ul.user_id = ub.user_id 
                AND ul.action_type = 'ban_user'
                AND ul.target_id = ub.user_id
            ) as ban_count
        FROM user_bans ub
        JOIN users admin ON ub.admin_id = admin.user_id
        WHERE ub.user_id = ?
        ORDER BY ub.start_time DESC
        """
        return execute_query(query, (user_id,))
    
    def get_daily_activity_statistics(self, days=30):
        """获取每日活动统计（日期聚合 + 多表连接）"""
        query = """
        SELECT 
            date(created_at) as activity_date,
            COUNT(DISTINCT CASE WHEN action_type = 'post_create' THEN log_id END) as new_posts,
            COUNT(DISTINCT CASE WHEN action_type = 'reply_create' THEN log_id END) as new_replies,
            COUNT(DISTINCT CASE WHEN action_type = 'register' THEN log_id END) as new_users,
            COUNT(DISTINCT user_id) as active_users
        FROM user_logs
        WHERE created_at >= datetime('now', '-? days')
        GROUP BY date(created_at)
        ORDER BY activity_date DESC
        """
        return execute_query(query, (days,))
    
    def get_post_reply_hierarchy(self, post_id):
        """获取帖子的回复层次结构（递归查询）"""
        query = """
        WITH RECURSIVE reply_tree AS (
            -- 基础查询：获取顶级回复
            SELECT 
                r.reply_id,
                r.parent_reply_id,
                r.content,
                r.created_at,
                u.username,
                u.real_name,
                1 as level,
                CAST(r.reply_id AS CHAR(100)) as path
            FROM replies r
            JOIN users u ON r.user_id = u.user_id
            WHERE r.post_id = ? 
            AND r.parent_reply_id IS NULL
            AND r.status = 'published'
            
            UNION ALL
            
            -- 递归查询：获取子回复
            SELECT 
                r.reply_id,
                r.parent_reply_id,
                r.content,
                r.created_at,
                u.username,
                u.real_name,
                rt.level + 1 as level,
                rt.path || '->' || r.reply_id as path
            FROM replies r
            JOIN users u ON r.user_id = u.user_id
            JOIN reply_tree rt ON r.parent_reply_id = rt.reply_id
            WHERE r.status = 'published'
        )
        SELECT * FROM reply_tree
        ORDER BY path
        """
        return execute_query(query, (post_id,))
    
    def get_user_contribution_ranking(self, top_n=20):
        """获取用户贡献排名（复杂聚合 + 排名）"""
        query = """
        SELECT 
            u.user_id,
            u.username,
            u.real_name,
            u.user_type as role,
            COUNT(DISTINCT p.post_id) as post_count,
            COUNT(DISTINCT r.reply_id) as reply_count,
            COALESCE(SUM(p.view_count), 0) as total_views,
            COALESCE(SUM(p.reply_count), 0) as total_post_replies,
            (
                COUNT(DISTINCT p.post_id) * 10 + 
                COUNT(DISTINCT r.reply_id) * 5 +
                COALESCE(SUM(p.view_count), 0) * 0.1 +
                COALESCE(SUM(p.reply_count), 0) * 2
            ) as contribution_score,
            RANK() OVER (ORDER BY (
                COUNT(DISTINCT p.post_id) * 10 + 
                COUNT(DISTINCT r.reply_id) * 5 +
                COALESCE(SUM(p.view_count), 0) * 0.1 +
                COALESCE(SUM(p.reply_count), 0) * 2
            ) DESC) as user_rank
        FROM users u
        LEFT JOIN posts p ON u.user_id = p.user_id AND p.status = 'published'
        LEFT JOIN replies r ON u.user_id = r.user_id AND r.status = 'published'
        WHERE u.status = 'active'
        GROUP BY u.user_id, u.username, u.real_name, u.user_type
        ORDER BY contribution_score DESC
        LIMIT ?
        """
        return execute_query(query, (top_n,))
    
    def search_complex_posts(self, keyword, user_role=None, post_type=None, min_replies=0):
        """复杂搜索：根据关键词、用户角色、帖子类型、最小回复数搜索"""
        # 添加调试信息
        print(f"搜索关键词: {keyword}")
        print(f"搜索参数: user_role={user_role}, post_type={post_type}, min_replies={min_replies}")
        
        query = """
        SELECT 
            p.post_id,
            p.title,
            p.content,
            p.post_type,
            p.view_count,
            p.reply_count,
            p.created_at,
            u.username,
            u.real_name,
            u.user_type,
            (
                SELECT COUNT(*) 
                FROM replies r 
                WHERE r.post_id = p.post_id 
                AND r.status = 'published'
            ) as actual_reply_count
        FROM posts p
        JOIN users u ON p.user_id = u.user_id
        WHERE p.status = 'published'
        AND (p.title LIKE ? OR p.content LIKE ?)
        """
        
        params = [f"%{keyword}%", f"%{keyword}%"]
        
        if user_role:
            query += " AND u.user_type = ?"
            params.append(user_role)
        
        if post_type:
            query += " AND p.post_type = ?"
            params.append(post_type)
        
        # 使用子查询来过滤最小回复数
        if min_replies > 0:
            query += " AND (SELECT COUNT(*) FROM replies r WHERE r.post_id = p.post_id AND r.status = 'published') >= ?"
            params.append(min_replies)
        
        query += " ORDER BY p.created_at DESC"
        
        print(f"执行的SQL查询: {query}")
        print(f"查询参数: {params}")
        
        result = execute_query(query, tuple(params))
        print(f"查询结果: {result}")
        
        return result
    
    def get_admin_dashboard_statistics(self):
        """管理员首页统计（多维度聚合）"""
        query = """
        SELECT 
            -- 用户统计
            (SELECT COUNT(*) FROM users WHERE status = 'active') as active_users,
            (SELECT COUNT(*) FROM users WHERE status = 'banned') as banned_users,
            (SELECT COUNT(*) FROM users WHERE user_type = 'admin') as admin_users,
            (SELECT COUNT(*) FROM users WHERE user_type = 'teacher') as teacher_users,
            (SELECT COUNT(*) FROM users WHERE user_type = 'student') as student_users,
            
            -- 内容统计
            (SELECT COUNT(*) FROM posts WHERE status = 'published') as total_posts,
            (SELECT COUNT(*) FROM replies WHERE status = 'published') as total_replies,
            (SELECT COALESCE(SUM(view_count), 0) FROM posts WHERE status = 'published') as total_views,
            
            -- 今日统计
            (SELECT COUNT(*) FROM posts WHERE status = 'published' AND date(created_at) = date('now')) as today_posts,
            (SELECT COUNT(*) FROM replies WHERE status = 'published' AND date(created_at) = date('now')) as today_replies,
            (SELECT COUNT(*) FROM users WHERE date(created_at) = date('now')) as today_registrations,
            
            -- 禁言统计
            (SELECT COUNT(*) FROM user_bans WHERE status = 'active') as active_bans,
            (SELECT COUNT(*) FROM user_bans WHERE status = 'expired') as expired_bans
        """
        return execute_query(query)