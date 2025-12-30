# app.py - Flask后端API主文件
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from config import APP_CONFIG
from user_manager import UserManager
from post_manager import PostManager
from complex_queries import ComplexQueries
import json
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# 配置应用
app.secret_key = APP_CONFIG['secret_key']
app.debug = APP_CONFIG['debug']

# 允许外部访问
host = '0.0.0.0'
port = 5000

# 初始化管理器
user_manager = UserManager()
post_manager = PostManager()
complex_queries = ComplexQueries()

@app.route('/')
def index():
    """首页 - 返回前端页面"""
    return render_template('index.html')

# 用户管理API
@app.route('/api/users/register', methods=['POST'])
def register_user():
    """用户注册"""
    try:
        data = request.get_json()
        result = user_manager.register_user(
            username=data.get('username'),
            password=data.get('password'),
            real_name=data.get('real_name'),
            user_type=data.get('user_type', 'student'),
            email=data.get('email'),
            student_id=data.get('student_id')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/users/login', methods=['POST'])
def login_user():
    """用户登录"""
    try:
        data = request.get_json()
        result = user_manager.login_user(
            username=data.get('username'),
            password=data.get('password')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/users/logout', methods=['POST'])
def logout_user():
    """用户注销"""
    try:
        data = request.get_json()
        result = user_manager.logout_user(data.get('user_id'))
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/users/<int:user_id>')
def get_user_info(user_id):
    """获取用户信息"""
    try:
        user = user_manager.get_user_by_id(user_id)
        if user:
            # 获取用户统计信息
            user_stats = user_manager.get_user_statistics(user_id)
            
            # 合并用户信息和统计信息
            user_data = dict(user)
            if user_stats:
                user_data['post_count'] = user_stats.get('post_count', 0)
                user_data['reply_count'] = user_stats.get('reply_count', 0)
                # 获取用户帖子的总浏览量
                user_data['view_count'] = user_manager.get_user_total_views(user_id)
            else:
                user_data['post_count'] = 0
                user_data['reply_count'] = 0
                user_data['view_count'] = 0
            
            return jsonify({'success': True, 'data': user_data})
        else:
            return jsonify({'success': False, 'message': '用户不存在'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/users')
def get_all_users():
    """获取所有用户列表"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = user_manager.get_all_users(
            page=page,
            page_size=per_page
        )
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/users/<int:user_id>/ban', methods=['POST'])
def ban_user(user_id):
    """禁言用户"""
    try:
        data = request.get_json()
        result = user_manager.ban_user(
            user_id=user_id,
            admin_id=data.get('admin_id'),
            reason=data.get('reason'),
            ban_type=data.get('ban_type', 'temporary'),
            duration_days=data.get('duration_days'),
            duration_hours=data.get('duration_hours')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/users/<int:user_id>/unban', methods=['POST'])
def unban_user(user_id):
    """解除禁言"""
    try:
        data = request.get_json()
        result = user_manager.unban_user(
            user_id=user_id,
            admin_id=data.get('admin_id')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# 帖子管理API
@app.route('/api/posts', methods=['GET'])
def get_posts():
    """获取帖子列表"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        result = post_manager.get_all_posts(
            page=page,
            page_size=per_page
        )
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts', methods=['POST'])
def create_post():
    """创建帖子"""
    try:
        data = request.get_json()
        result = post_manager.create_post(
            user_id=data.get('user_id'),
            title=data.get('title'),
            content=data.get('content'),
            post_type=data.get('post_type', 'discussion')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts/<int:post_id>')
def get_post(post_id):
    """获取帖子详情"""
    try:
        result = post_manager.get_post_by_id(post_id)
        if result:
            return jsonify({'success': True, 'data': result})
        else:
            return jsonify({'success': False, 'message': '帖子不存在'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    """更新帖子"""
    try:
        data = request.get_json()
        result = post_manager.update_post(
            post_id=post_id,
            user_id=data.get('user_id'),
            title=data.get('title'),
            content=data.get('content')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    """删除帖子"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        # 检查用户是否为管理员或教师
        user_info = user_manager.get_user_by_id(user_id)
        user_type = user_info.get('user_type') if user_info else 'student'
        is_admin_or_teacher = user_type in ['admin', 'teacher']
        
        result = post_manager.delete_post(
            post_id=post_id,
            user_id=user_id,
            is_admin=is_admin_or_teacher
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts/<int:post_id>/view', methods=['POST'])
def increment_post_view(post_id):
    """增加帖子浏览量"""
    try:
        # 增加帖子浏览量
        post_manager.increment_view_count(post_id)
        return jsonify({'success': True, 'message': '浏览量已增加'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# 回复管理API
@app.route('/api/posts/<int:post_id>/replies', methods=['GET'])
def get_replies(post_id):
    """获取帖子回复"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = post_manager.get_replies_by_post(
            post_id=post_id,
            page=page,
            page_size=per_page
        )
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts/<int:post_id>/replies', methods=['POST'])
def create_reply(post_id):
    """创建回复"""
    try:
        data = request.get_json()
        result = post_manager.create_reply(
            post_id=post_id,
            user_id=data.get('user_id'),
            content=data.get('content'),
            parent_reply_id=data.get('parent_reply_id')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/replies/<int:reply_id>', methods=['DELETE'])
def delete_reply(reply_id):
    """删除回复"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        # 检查用户是否为管理员或教师
        user_info = user_manager.get_user_by_id(user_id)
        user_type = user_info.get('user_type') if user_info else 'student'
        is_admin_or_teacher = user_type in ['admin', 'teacher']
        
        result = post_manager.delete_reply(
            reply_id=reply_id,
            user_id=user_id,
            is_admin=is_admin_or_teacher
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# 复杂查询API
@app.route('/api/statistics/user-activity')
def get_user_activity():
    """获取用户活跃度统计"""
    try:
        result = complex_queries.get_user_post_statistics()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/statistics/active-users')
def get_active_users():
    """获取活跃用户统计"""
    try:
        result = complex_queries.get_active_users_last_7_days()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/statistics/all-active-users')
def get_all_active_users():
    """获取所有发帖回复的活跃用户并按发帖回复量排名"""
    try:
        result = complex_queries.get_all_active_users_by_contribution()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/statistics/popular-posts')
def get_popular_posts():
    """获取热门帖子"""
    try:
        limit = request.args.get('limit', 10, type=int)
        result = complex_queries.get_popular_posts_with_replies(limit)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/statistics/dashboard')
def get_dashboard_stats():
    """获取首页统计"""
    try:
        result = complex_queries.get_admin_dashboard_statistics()
        return jsonify({'success': True, 'data': result[0] if result else {}})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/search')
def search_all():
    """高级搜索：支持搜索帖子和用户"""
    try:
        keyword = request.args.get('keyword', '')
        search_type = request.args.get('type', 'all')  # all, posts, users
        user_role = request.args.get('user_role')
        post_type = request.args.get('post_type')
        min_replies = request.args.get('min_replies', 0, type=int)
        
        results = {'posts': [], 'users': []}
        
        # 搜索帖子
        if search_type in ['all', 'posts']:
            posts_result = complex_queries.search_complex_posts(
                keyword=keyword,
                user_role=user_role,
                post_type=post_type,
                min_replies=min_replies
            )
            results['posts'] = posts_result
        
        # 搜索用户
        if search_type in ['all', 'users']:
            users_result = user_manager.search_users_for_advanced_search(keyword)
            results['users'] = users_result
        
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/posts/<int:post_id>/reply-hierarchy')
def get_reply_hierarchy(post_id):
    """获取回复层次结构"""
    try:
        result = complex_queries.get_post_reply_hierarchy(post_id)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'message': '资源未找到'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'message': '服务器内部错误'}), 500

if __name__ == '__main__':
    app.run(host=host, port=port, debug=True)