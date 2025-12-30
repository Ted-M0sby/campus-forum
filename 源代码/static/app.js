// app.js - 前端JavaScript功能
let currentUser = null;
let currentPage = 1;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardStats();
    loadRecentPosts();
    loadActiveUsers();
    
    // 绑定搜索表单提交事件
    document.getElementById('search-form').addEventListener('submit', function(e) {
        e.preventDefault();
        performSearch();
    });
});

// 显示不同页面部分
function showSection(sectionName) {
    // 隐藏所有部分
    document.querySelectorAll('.section').forEach(section => {
        section.style.display = 'none';
    });
    
    // 移除所有活动链接
    document.querySelectorAll('.sidebar .nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    // 显示目标部分
    document.getElementById(sectionName + '-section').style.display = 'block';
    
    // 激活对应链接（仅在通过导航链接调用时）
    const targetLink = document.querySelector(`.sidebar .nav-link[onclick*="'${sectionName}'"]`);
    if (targetLink) {
        targetLink.classList.add('active');
    }
    
    // 根据部分加载数据
    switch(sectionName) {
        case 'dashboard':
            loadDashboardStats();
            loadRecentPosts();
            loadActiveUsers();
            break;
        case 'posts':
            loadPosts();
            break;
        case 'users':
            loadUsers();
            break;
        case 'statistics':
            loadStatistics();
            break;
    }
}

// 显示登录模态框
function showLoginModal() {
    const modal = new bootstrap.Modal(document.getElementById('loginModal'));
    modal.show();
}

// 显示注册模态框
function showRegisterModal() {
    const modal = new bootstrap.Modal(document.getElementById('registerModal'));
    modal.show();
}

// 显示发帖模态框
function showCreatePostModal() {
    if (!currentUser) {
        alert('请先登录');
        showLoginModal();
        return;
    }
    const modal = new bootstrap.Modal(document.getElementById('createPostModal'));
    modal.show();
}

// 用户登录
async function login() {
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    
    if (!username || !password) {
        alert('请输入用户名和密码');
        return;
    }
    
    try {
        const response = await fetch('/api/users/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentUser = result.user;
            document.getElementById('current-user').textContent = 
                `${currentUser.real_name} (${currentUser.username})`;
            
            // 关闭模态框
            bootstrap.Modal.getInstance(document.getElementById('loginModal')).hide();
            
            // 清空表单
            document.getElementById('login-form').reset();
            
            // 重新加载数据
            loadDashboardStats();
            
            alert('登录成功！');
        } else {
            alert('登录失败：' + result.message);
        }
    } catch (error) {
        console.error('登录错误:', error);
        alert('登录过程中发生错误');
    }
}

// 用户注册
async function register() {
    const username = document.getElementById('register-username').value;
    const password = document.getElementById('register-password').value;
    const realName = document.getElementById('register-realname').value;
    const role = document.getElementById('register-role').value;
    const email = document.getElementById('register-email').value;
    
    if (!username || !password || !realName) {
        alert('请填写必填字段');
        return;
    }
    
    try {
        const response = await fetch('/api/users/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username,
                password,
                real_name: realName,
                user_type: role,
                email
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // 关闭模态框
            bootstrap.Modal.getInstance(document.getElementById('registerModal')).hide();
            
            // 清空表单
            document.getElementById('register-form').reset();
            
            alert('注册成功！请登录');
            showLoginModal();
        } else {
            alert('注册失败：' + result.message);
        }
    } catch (error) {
        console.error('注册错误:', error);
        alert('注册过程中发生错误');
    }
}

// 创建帖子
async function createPost() {
    if (!currentUser) {
        alert('请先登录');
        return;
    }
    
    const title = document.getElementById('post-title').value;
    const content = document.getElementById('post-content').value;
    const postType = document.getElementById('post-type').value;
    
    if (!title || !content) {
        alert('请填写标题和内容');
        return;
    }
    
    try {
        const response = await fetch('/api/posts', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUser.user_id,
                title,
                content,
                post_type: postType
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // 关闭模态框
            bootstrap.Modal.getInstance(document.getElementById('createPostModal')).hide();
            
            // 清空表单
            document.getElementById('create-post-form').reset();
            
            // 重新加载帖子列表
            loadPosts();
            
            alert('发帖成功！');
        } else {
            alert('发帖失败：' + result.message);
        }
    } catch (error) {
        console.error('发帖错误:', error);
        alert('发帖过程中发生错误');
    }
}

// 删除帖子
async function deletePost(postId) {
    if (!currentUser) {
        alert('请先登录');
        return;
    }
    
    // 确认删除
    if (!confirm('确定要删除这个帖子吗？此操作不可撤销。')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/posts/${postId}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUser.user_id
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('帖子删除成功！');
            // 重新加载帖子列表
            loadPosts();
        } else {
            alert('删除失败：' + result.message);
        }
    } catch (error) {
        console.error('删除帖子错误:', error);
        alert('删除过程中发生错误');
    }
}

// 加载首页统计数据
async function loadDashboardStats() {
    try {
        const response = await fetch('/api/statistics/dashboard');
        const result = await response.json();
        
        if (result.success) {
            const stats = result.data;
            const statsHtml = `
                <div class="col-md-3">
                    <div class="stat-card" style="cursor: pointer;" onclick="showActiveUsersList()">
                        <h4>${stats.active_users || 0}</h4>
                        <p>活跃用户</p>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <h4>${stats.total_posts || 0}</h4>
                        <p>总帖子数</p>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <h4>${stats.total_replies || 0}</h4>
                        <p>总回复数</p>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <h4>${stats.total_views || 0}</h4>
                        <p>总浏览量</p>
                    </div>
                </div>
            `;
            document.getElementById('dashboard-stats').innerHTML = statsHtml;
        }
    } catch (error) {
        console.error('加载统计数据错误:', error);
    }
}

// 显示活跃用户列表
function showActiveUsersList() {
    // 滚动到活跃用户区域
    const activeUsersSection = document.getElementById('active-users');
    if (activeUsersSection) {
        activeUsersSection.scrollIntoView({ behavior: 'smooth' });
        
        // 高亮显示活跃用户区域
        activeUsersSection.style.border = '2px solid #9c27b0';
        activeUsersSection.style.borderRadius = '10px';
        activeUsersSection.style.padding = '10px';
        activeUsersSection.style.transition = 'all 0.3s';
        
        // 3秒后移除高亮
        setTimeout(() => {
            activeUsersSection.style.border = 'none';
            activeUsersSection.style.padding = '0';
        }, 3000);
    }
}

// 加载最新帖子
async function loadRecentPosts() {
    try {
        const response = await fetch('/api/posts?page=1&per_page=5');
        const result = await response.json();
        
        if (result.success) {
            const posts = result.data || [];
            let postsHtml = '';
            
            posts.forEach(post => {
                postsHtml += `
                    <div class="card post-card" style="cursor: pointer;" onclick="showPostDetail(${post.post_id})">
                        <div class="card-body">
                            <h6 class="card-title">${post.title}</h6>
                            <p class="card-text text-muted">${post.content.substring(0, 100)}...</p>
                            <div class="d-flex justify-content-between align-items-center">
                                <small class="text-muted">${post.real_name || post.username}</small>
                                <small class="text-muted">${new Date(post.create_time).toLocaleString()}</small>
                            </div>
                        </div>
                    </div>
                `;
            });
            
            document.getElementById('recent-posts').innerHTML = postsHtml || '<p>暂无帖子</p>';
        }
    } catch (error) {
        console.error('加载最新帖子错误:', error);
    }
}

// 加载活跃用户
async function loadActiveUsers() {
    try {
        // 使用新的API获取所有发帖回复的活跃用户并按贡献量排名
        const response = await fetch('/api/statistics/all-active-users');
        const result = await response.json();
        
        if (result.success) {
            const users = result.data || [];
            let usersHtml = '';
            
            if (users.length === 0) {
                usersHtml = '<div class="text-center text-muted"><p>无活跃用户</p></div>';
            } else {
                users.forEach((user, index) => {
                    const activityScore = user.total_contributions || ((user.total_posts || 0) + (user.total_replies || 0));
                    const rank = index + 1;
                    const rankClass = rank <= 3 ? `rank-${rank}` : '';
                    
                    usersHtml += `
                        <div class="active-user-card ${rankClass}" style="cursor: pointer;" onclick="showUserDetail(${user.user_id})">
                            <div class="d-flex align-items-center">
                                <div class="user-rank">${rank}</div>
                                <div class="user-avatar">${user.real_name.charAt(0)}</div>
                                <div class="user-info">
                                    <div class="user-name">${user.real_name}</div>
                                    <div class="user-role">${user.username} • ${getRoleText(user.user_type)}</div>
                                    <div class="user-stats">发帖: ${user.total_posts || 0} | 回复: ${user.total_replies || 0}</div>
                                </div>
                                <div class="user-score">${activityScore}</div>
                            </div>
                        </div>
                    `;
                });
            }
            
            document.getElementById('active-users').innerHTML = usersHtml;
        }
    } catch (error) {
        console.error('加载活跃用户错误:', error);
        document.getElementById('active-users').innerHTML = '<div class="text-center text-muted"><p>加载活跃用户失败</p></div>';
    }
}

// 显示用户详情
async function showUserDetail(userId) {
    try {
        // 切换到用户详情页面
        showSection('user-detail');
        
        // 显示加载状态
        document.getElementById('user-detail-content').innerHTML = `
            <div class="text-center">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
                <p class="mt-2">正在加载用户信息...</p>
            </div>
        `;
        
        // 获取用户详细信息
        const response = await fetch(`/api/users/${userId}`);
        const result = await response.json();
        
        if (result.success) {
            const user = result.data;
            
            // 获取用户统计信息
            const statsResponse = await fetch(`/api/statistics/user-activity`);
            const statsResult = await statsResponse.json();
            
            let userStats = null;
            if (statsResult.success) {
                userStats = statsResult.data.find(u => u.user_id === userId);
            }
            
            // 获取用户最近发布的帖子
            const postsResponse = await fetch(`/api/posts?author_id=${userId}&limit=5`);
            const postsResult = await postsResponse.json();
            
            const userPosts = postsResult.success ? postsResult.data : [];
            
            // 生成用户详情HTML
            const userDetailHtml = `
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <div class="d-flex align-items-center">
                            <div class="user-avatar-large me-3">${user.real_name.charAt(0)}</div>
                            <div>
                                <h4 class="mb-0">${user.real_name}</h4>
                                <p class="mb-0">${user.username} • ${getRoleText(user.user_type)}</p>
                            </div>
                        </div>
                    </div>
                    <div class="card-body">
                        <div class="row mb-4">
                            <div class="col-md-6">
                                <h5>基本信息</h5>
                                <table class="table table-borderless">
                                    <tr>
                                        <td width="30%"><strong>用户名:</strong></td>
                                        <td>${user.username}</td>
                                    </tr>
                                    <tr>
                                        <td><strong>真实姓名:</strong></td>
                                        <td>${user.real_name}</td>
                                    </tr>
                                    <tr>
                                        <td><strong>角色:</strong></td>
                                        <td><span class="badge ${getRoleBadgeClass(user.user_type)}">${getRoleText(user.user_type)}</span></td>
                                    </tr>
                                    <tr>
                                        <td><strong>邮箱:</strong></td>
                                        <td>${user.email || '未设置'}</td>
                                    </tr>
                                    <tr>
                                        <td><strong>最后登录:</strong></td>
                                        <td>${user.last_login ? new Date(user.last_login).toLocaleString() : '从未登录'}</td>
                                    </tr>
                                </table>
                            </div>
                            <div class="col-md-6">
                                <h5>活跃统计</h5>
                                <div class="row text-center">
                                    <div class="col-4">
                                        <div class="stat-box">
                                            <h3 class="text-primary">${userStats ? userStats.total_posts || 0 : 0}</h3>
                                            <small>发帖数</small>
                                        </div>
                                    </div>
                                    <div class="col-4">
                                        <div class="stat-box">
                                            <h3 class="text-success">${userStats ? userStats.total_replies || 0 : 0}</h3>
                                            <small>回复数</small>
                                        </div>
                                    </div>
                                    <div class="col-4">
                                        <div class="stat-box">
                                            <h3 class="text-info">${userStats ? userStats.total_views || 0 : 0}</h3>
                                            <small>浏览量</small>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        
                        <h5>最近发布的帖子</h5>
                        ${userPosts.length > 0 ? 
                            userPosts.map(post => `
                                <div class="card mb-2">
                                    <div class="card-body py-2">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <strong>${post.title}</strong>
                                                <br><small class="text-muted">${post.content.substring(0, 100)}...</small>
                                            </div>
                                            <div class="text-end">
                                                <small class="text-muted">${new Date(post.create_time).toLocaleDateString()}</small>
                                                <br>
                                                <span class="badge ${getPostTypeBadgeClass(post.post_type)}">${getPostTypeText(post.post_type)}</span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            `).join('') : 
                            '<p class="text-muted">该用户还没有发布过帖子</p>'
                        }
                    </div>
                </div>
            `;
            
            document.getElementById('user-detail-content').innerHTML = userDetailHtml;
        } else {
            document.getElementById('user-detail-content').innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle"></i> 加载用户信息失败: ${result.message}
                </div>
            `;
        }
    } catch (error) {
        console.error('加载用户详情错误:', error);
        document.getElementById('user-detail-content').innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle"></i> 加载用户详情时发生错误: ${error.message}
            </div>
        `;
    }
}

// 加载帖子列表
async function loadPosts(page = 1) {
    try {
        const response = await fetch(`/api/posts?page=${page}&per_page=10`);
        const result = await response.json();
        
        if (result.success) {
            const posts = result.data || [];
            const totalPages = Math.ceil(posts.length / 10) || 1;
            
            let postsHtml = '';
            posts.forEach(post => {
                // 检查当前用户是否有权限删除此帖子
                const canDelete = currentUser && 
                    (currentUser.role === 'admin' || currentUser.role === 'teacher' || currentUser.user_id === post.user_id);
                
                postsHtml += `
                    <div class="card post-card mb-3" data-post-id="${post.post_id}">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-start">
                                <div class="flex-grow-1">
                                    <div class="d-flex justify-content-between align-items-start mb-2">
                                        <h5 class="card-title mb-0">${post.title}</h5>
                                        <div>
                                            <button class="btn btn-sm btn-primary me-2" onclick="showPostDetail(${post.post_id})">
                                                <i class="fas fa-eye"></i> 查看详情
                                            </button>
                                            ${canDelete ? `
                                                <button class="btn btn-sm btn-outline-danger" onclick="deletePost(${post.post_id})">
                                                    <i class="fas fa-trash"></i> 删除
                                                </button>
                                            ` : ''}
                                        </div>
                                    </div>
                                    <p class="card-text">${post.content}</p>
                                    <div class="d-flex align-items-center">
                                        <span class="badge ${getPostTypeBadgeClass(post.post_type)}">${getPostTypeText(post.post_type)}</span>
                                        <small class="text-muted ms-2">
                                            浏览: ${post.view_count} | 回复: ${post.reply_count}
                                        </small>
                                    </div>
                                </div>
                                <div class="text-end">
                                    <small class="text-muted d-block">${post.real_name || post.username}</small>
                                    <small class="text-muted">${new Date(post.create_time).toLocaleString()}</small>
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            });
            
            document.getElementById('posts-list').innerHTML = postsHtml || '<p>暂无帖子</p>';
            
            // 生成分页
            generatePagination(totalPages, page, 'posts-pagination', loadPosts);
        }
    } catch (error) {
        console.error('加载帖子错误:', error);
    }
}

// 加载用户列表
async function loadUsers() {
    try {
        const response = await fetch('/api/users');
        const result = await response.json();
        
        if (result.success) {
            const users = result.data || [];
            let usersHtml = '';
            
            users.forEach(user => {
                // 检查当前用户是否有禁言权限
                const currentUser = getCurrentUser();
                const canBan = currentUser && 
                    ((currentUser.role === 'teacher' && user.role === 'student') || 
                     currentUser.role === 'admin');
                
                usersHtml += `
                    <div class="card mb-3">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-center">
                                <div class="d-flex align-items-center">
                                    <div class="user-avatar me-3 ${user.is_banned ? 'banned-user' : ''}">${user.real_name.charAt(0)}</div>
                                    <div>
                                        <h6 class="mb-0">${user.real_name} ${user.is_banned ? '<span class="badge bg-danger ms-2">已禁言</span>' : ''}</h6>
                                        <small class="text-muted">${user.username}</small>
                                        <br>
                                        <span class="badge ${getRoleBadgeClass(user.role)}">${getRoleText(user.role)}</span>
                                        ${user.status === 'banned' ? '<span class="badge bg-warning ms-1">状态: 禁言</span>' : ''}
                                    </div>
                                </div>
                                <div class="text-end">
                                    <div class="row text-center">
                                        <div class="col">
                                            <small class="text-muted">注册时间</small>
                                            <br>
                                            <small>${user.created_at ? new Date(user.created_at).toLocaleDateString() : '未知'}</small>
                                        </div>
                                        <div class="col">
                                            <small class="text-muted">最后登录</small>
                                            <br>
                                            <small>${user.last_login ? new Date(user.last_login).toLocaleDateString() : '从未登录'}</small>
                                        </div>
                                    </div>
                                    ${canBan ? `
                                        <div class="mt-2">
                                            ${user.is_banned ? `
                                                <button class="btn btn-sm btn-success" onclick="showUnbanModal(${user.user_id}, '${user.real_name}')">
                                                    <i class="fas fa-check"></i> 解除禁言
                                                </button>
                                            ` : `
                                                <button class="btn btn-sm btn-danger" onclick="showBanModal(${user.user_id}, '${user.real_name}')">
                                                    <i class="fas fa-ban"></i> 禁言
                                                </button>
                                            `}
                                        </div>
                                    ` : ''}
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            });
            
            document.getElementById('users-list').innerHTML = usersHtml || '<p>暂无用户数据</p>';
        }
    } catch (error) {
        console.error('加载用户错误:', error);
    }
}

// 加载统计信息
async function loadStatistics() {
    try {
        const [userStatsRes, postStatsRes, activeUsersRes] = await Promise.all([
            fetch('/api/statistics/user-activity'),
            fetch('/api/statistics/popular-posts?limit=10'),
            fetch('/api/statistics/active-users')
        ]);
        
        const userStats = await userStatsRes.json();
        const postStats = await postStatsRes.json();
        const activeUsers = await activeUsersRes.json();
        
        let statsHtml = '';
        
        if (userStats.success) {
            const users = userStats.data || [];
            const topUsers = users.slice(0, 5);
            
            statsHtml += `
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>用户贡献排名</h5>
                        </div>
                        <div class="card-body">
                            ${topUsers.map((user, index) => `
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <div>
                                        <span class="badge bg-primary me-2">${index + 1}</span>
                                        ${user.real_name} (${user.username})
                                    </div>
                                    <span class="text-muted">发帖: ${user.total_posts || 0} | 回复: ${user.total_replies || 0}</span>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>
            `;
        }
        
        if (postStats.success) {
            const posts = postStats.data || [];
            
            statsHtml += `
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>热门帖子</h5>
                        </div>
                        <div class="card-body">
                            ${posts.map(post => `
                                <div class="mb-2">
                                    <strong>
                                        <a href="javascript:void(0);" onclick="showPostDetail(${post.post_id})" class="text-decoration-none">
                                            ${post.title}
                                        </a>
                                    </strong>
                                    <br>
                                    <small class="text-muted">
                                        作者: ${post.author_name} | 
                                        浏览: ${post.view_count} | 
                                        回复: ${post.actual_reply_count || 0}
                                    </small>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>
            `;
        }
        
        document.getElementById('statistics-content').innerHTML = statsHtml;
    } catch (error) {
        console.error('加载统计信息错误:', error);
    }
}

// 执行搜索
async function performSearch() {
    const keyword = document.getElementById('search-keyword').value;
    const target = document.getElementById('search-target').value;
    const role = document.getElementById('search-role').value;
    const type = document.getElementById('search-type').value;
    const minReplies = document.getElementById('search-min-replies').value;
    
    if (!keyword.trim()) {
        alert('请输入搜索关键词');
        return;
    }
    
    try {
        const params = new URLSearchParams({
            keyword: keyword,
            type: target,
            min_replies: minReplies
        });
        
        if (role) params.append('user_role', role);
        if (type) params.append('post_type', type);
        
        const response = await fetch(`/api/search?${params}`);
        const result = await response.json();
        
        if (result.success) {
            const posts = result.data.posts || [];
            const users = result.data.users || [];
            let resultsHtml = '';
            
            // 显示搜索结果统计
            if (posts.length > 0 || users.length > 0) {
                resultsHtml += `<div class="alert alert-info">找到 ${posts.length} 个帖子，${users.length} 个用户</div>`;
            }
            
            // 显示帖子搜索结果
            if (posts.length > 0) {
                resultsHtml += '<h4>帖子搜索结果</h4>';
                posts.forEach(post => {
                    resultsHtml += `
                        <div class="card mb-3" onclick="showPostDetail(${post.post_id})" style="cursor: pointer;">
                            <div class="card-body">
                                <h5>${post.title}</h5>
                                <p>${post.content}</p>
                                <div class="d-flex justify-content-between align-items-center">
                                    <div>
                                        <span class="badge ${getRoleBadgeClass(post.user_type)}">${getRoleText(post.user_type)}</span>
                                        <span class="badge ${getPostTypeBadgeClass(post.post_type)} ms-1">${getPostTypeText(post.post_type)}</span>
                                    </div>
                                    <small class="text-muted">
                                        ${post.username} | ${new Date(post.created_at).toLocaleString()} | 
                                        回复: ${post.actual_reply_count}
                                    </small>
                                </div>
                            </div>
                        </div>
                    `;
                });
            }
            
            // 显示用户搜索结果
            if (users.length > 0) {
                resultsHtml += '<h4 class="mt-4">用户搜索结果</h4>';
                users.forEach(user => {
                    const isBanned = user.is_banned ? '是' : '否';
                    resultsHtml += `
                        <div class="card mb-3" onclick="showUserDetail(${user.user_id})" style="cursor: pointer;">
                            <div class="card-body">
                                <div class="d-flex justify-content-between align-items-center">
                                    <div>
                                        <h5>${user.username}</h5>
                                        <p class="mb-1">邮箱: ${user.email || '未设置'}</p>
                                        <p class="mb-1">学号: ${user.student_id || '未设置'}</p>
                                    </div>
                                    <div class="text-end">
                                        <span class="badge ${getRoleBadgeClass(user.role)}">${getRoleText(user.role)}</span>
                                        <br>
                                        <small class="text-muted">
                                            发帖: ${user.post_count} | 回复: ${user.reply_count}
                                            <br>封禁: ${isBanned}
                                        </small>
                                    </div>
                                </div>
                            </div>
                        </div>
                    `;
                });
            }
            
            if (posts.length === 0 && users.length === 0) {
                resultsHtml = '<p>未找到匹配的结果</p>';
            }
            
            document.getElementById('search-results').innerHTML = resultsHtml;
        }
    } catch (error) {
        console.error('搜索错误:', error);
        alert('搜索过程中发生错误');
    }
}

// 辅助函数：获取角色对应的徽章类
function getRoleBadgeClass(role) {
    switch (role) {
        case 'admin': return 'badge-admin';
        case 'teacher': return 'badge-teacher';
        case 'student': return 'badge-student';
        default: return 'badge-secondary';
    }
}

// 辅助函数：获取角色显示文本
function getRoleText(role) {
    switch (role) {
        case 'admin': return '管理员';
        case 'teacher': return '教师';
        case 'student': return '学生';
        default: return role;
    }
}

// 辅助函数：获取帖子类型对应的徽章类
function getPostTypeBadgeClass(type) {
    switch (type) {
        case 'discussion': return 'badge-primary';
        case 'question': return 'badge-warning';
        case 'announcement': return 'badge-danger';
        default: return 'badge-secondary';
    }
}

// 辅助函数：获取帖子类型显示文本
function getPostTypeText(type) {
    switch (type) {
        case 'discussion': return '讨论';
        case 'question': return '提问';
        case 'announcement': return '公告';
        default: return type;
    }
}

// 显示帖子详情页面
async function showPostDetail(postId) {
    try {
        // 先增加帖子浏览量
        await fetch(`/api/posts/${postId}/view`, {
            method: 'POST'
        });
        
        // 获取帖子详情
        const response = await fetch(`/api/posts/${postId}`);
        const result = await response.json();
        
        if (result.success) {
            const post = result.data;
            
            // 创建帖子详情页面HTML
            const postDetailHtml = `
                <div class="card">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h4>${post.title}</h4>
                        <button class="btn btn-outline-secondary btn-sm" id="back-to-posts-btn">
                            <i class="fas fa-arrow-left"></i> 返回帖子列表
                        </button>
                    </div>
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div class="d-flex align-items-center">
                                    <div class="user-avatar me-2">${post.username ? post.username.charAt(0) : 'U'}</div>
                                    <div>
                                        <strong>${post.username}</strong>
                                        <br>
                                        <small class="text-muted">${new Date(post.create_time).toLocaleString()}</small>
                                    </div>
                                </div>
                            <div>
                                <span class="badge ${getRoleBadgeClass(post.role || 'user')}">${getRoleText(post.role || 'user')}</span>
                                <span class="badge ${getPostTypeBadgeClass(post.post_type || 'discussion')}">${getPostTypeText(post.post_type || 'discussion')}</span>
                            </div>
                        </div>
                        
                        <div class="post-content mb-4">
                            <p style="white-space: pre-wrap;">${post.content}</p>
                        </div>
                        
                        <hr>
                        
                        <div class="replies-section">
                            <h5>回复列表</h5>
                            <div id="replies-list-${postId}" class="mb-3">
                                <!-- 回复列表将通过JavaScript动态加载 -->
                            </div>
                            
                            <div class="reply-form">
                                <h6>发表回复</h6>
                                <form id="reply-form-${postId}">
                                    <div class="mb-2">
                                        <textarea class="form-control" id="reply-content-${postId}" rows="3" placeholder="请输入回复内容..." required></textarea>
                                    </div>
                                    <button type="button" class="btn btn-primary btn-sm" onclick="createReply(${postId})">发表回复</button>
                                </form>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // 检查当前是否在仪表盘页面
            const dashboardSection = document.getElementById('dashboard-section');
            const postsSection = document.getElementById('posts-section');
            const searchSection = document.getElementById('search-section');
            
            if (dashboardSection && dashboardSection.style.display !== 'none') {
                // 在仪表盘页面：保存当前仪表盘内容，显示帖子详情
                const originalDashboardContent = dashboardSection.innerHTML;
                
                // 创建专门的帖子详情容器
                const postDetailContainer = document.createElement('div');
                postDetailContainer.id = 'post-detail-container';
                postDetailContainer.innerHTML = postDetailHtml;
                
                // 清空仪表盘内容并显示帖子详情
                dashboardSection.innerHTML = '';
                dashboardSection.appendChild(postDetailContainer);
                
                // 添加返回按钮事件监听器（返回仪表盘）
                document.getElementById('back-to-posts-btn').addEventListener('click', function() {
                    // 恢复原始仪表盘内容
                    dashboardSection.innerHTML = originalDashboardContent;
                    // 重新加载仪表盘数据
                    loadDashboardStats();
                    loadRecentPosts();
                    loadActiveUsers();
                });
            } else if (postsSection && postsSection.style.display !== 'none') {
                // 在帖子管理页面：使用原有逻辑
                const originalPostsContent = postsSection.innerHTML;
                postsSection.innerHTML = postDetailHtml;
                
                document.getElementById('back-to-posts-btn').addEventListener('click', function() {
                    postsSection.innerHTML = originalPostsContent;
                    loadPosts();
                });
            } else if (searchSection && searchSection.style.display !== 'none') {
                // 在高级搜索页面：保存当前搜索结果内容，显示帖子详情
                const originalSearchContent = searchSection.innerHTML;
                
                // 创建专门的帖子详情容器
                const postDetailContainer = document.createElement('div');
                postDetailContainer.id = 'post-detail-container';
                postDetailContainer.innerHTML = postDetailHtml;
                
                // 清空搜索结果内容并显示帖子详情
                searchSection.innerHTML = '';
                searchSection.appendChild(postDetailContainer);
                
                // 修改返回按钮文本为"返回搜索结果"
                const backButton = document.getElementById('back-to-posts-btn');
                backButton.innerHTML = '<i class="fas fa-arrow-left"></i> 返回搜索结果';
                
                // 添加返回按钮事件监听器（返回搜索结果）
                backButton.addEventListener('click', function() {
                    // 恢复原始搜索结果内容
                    searchSection.innerHTML = originalSearchContent;
                });
            } else {
                // 如果都不在，默认切换到帖子管理页面
                showSection('posts');
                setTimeout(() => showPostDetail(postId), 100);
                return;
            }
            
            // 加载回复列表
            await loadReplies(postId);
        } else {
            alert('获取帖子详情失败：' + result.message);
        }
    } catch (error) {
        console.error('加载帖子详情错误:', error);
        alert('加载帖子详情时发生错误');
    }
}

// 加载回复列表
async function loadReplies(postId) {
    try {
        const response = await fetch(`/api/posts/${postId}/replies`);
        const result = await response.json();
        
        if (result.success) {
            const replies = result.data || [];
            const repliesContainer = document.getElementById(`replies-list-${postId}`);
            
            if (replies.length === 0) {
                repliesContainer.innerHTML = '<p class="text-muted">暂无回复</p>';
            } else {
                let repliesHtml = '';
                replies.forEach(reply => {
                    repliesHtml += `
                        <div class="card mb-2">
                            <div class="card-body py-2">
                                <div class="d-flex justify-content-between align-items-center">
                                    <div class="d-flex align-items-center">
                                        <div class="user-avatar me-2" style="width: 30px; height: 30px; font-size: 12px;">
                                            ${reply.username ? reply.username.charAt(0) : 'U'}
                                        </div>
                                        <div>
                                            <strong>${reply.username}</strong>
                                            <br>
                                            <small class="text-muted">${new Date(reply.create_time).toLocaleString()}</small>
                                        </div>
                                    </div>
                                    <span class="badge ${getRoleBadgeClass(reply.role || 'user')}">${getRoleText(reply.role || 'user')}</span>
                                </div>
                                <div class="mt-2">
                                    <p class="mb-0" style="white-space: pre-wrap;">${reply.content}</p>
                                </div>
                            </div>
                        </div>
                    `;
                });
                repliesContainer.innerHTML = repliesHtml;
            }
        }
    } catch (error) {
        console.error('加载回复列表错误:', error);
    }
}

// 创建回复
async function createReply(postId) {
    const content = document.getElementById(`reply-content-${postId}`).value.trim();
    
    if (!content) {
        alert('请输入回复内容');
        return;
    }
    
    // 检查用户是否登录
    if (!currentUser) {
        alert('请先登录');
        showLoginModal();
        return;
    }
    
    try {
        const response = await fetch(`/api/posts/${postId}/replies`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUser.user_id,
                content: content
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // 清空回复框
            document.getElementById(`reply-content-${postId}`).value = '';
            
            // 重新加载回复列表
            await loadReplies(postId);
            
            alert('回复发表成功！');
        } else {
            alert('回复发表失败：' + result.message);
        }
    } catch (error) {
        console.error('发表回复错误:', error);
        alert('发表回复时发生错误');
    }
}

// 生成分页
function generatePagination(totalPages, currentPage, containerId, callback) {
    const container = document.getElementById(containerId);
    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    let paginationHtml = '';
    
    // 上一页
    if (currentPage > 1) {
        paginationHtml += `<li class="page-item"><a class="page-link" href="#" onclick="${callback.name}(${currentPage - 1})">上一页</a></li>`;
    }
    
    // 页码
    for (let i = 1; i <= totalPages; i++) {
        if (i === currentPage) {
            paginationHtml += `<li class="page-item active"><span class="page-link">${i}</span></li>`;
        } else {
            paginationHtml += `<li class="page-item"><a class="page-link" href="#" onclick="${callback.name}(${i})">${i}</a></li>`;
        }
    }
    
    // 下一页
    if (currentPage < totalPages) {
        paginationHtml += `<li class="page-item"><a class="page-link" href="#" onclick="${callback.name}(${currentPage + 1})">下一页</a></li>`;
    }
    
    container.innerHTML = paginationHtml;
}

// 禁言相关功能
let currentBanUserId = null;
let currentBanUserName = '';

// 显示禁言模态框
function showBanModal(userId, userName) {
    currentBanUserId = userId;
    currentBanUserName = userName;
    
    // 更新模态框标题
    document.querySelector('#banUserModal .modal-title').textContent = `禁言用户：${userName}`;
    
    // 重置表单
    document.getElementById('ban-type').value = 'temporary';
    document.getElementById('ban-hours').value = '24';
    document.getElementById('ban-reason').value = '';
    
    // 显示禁言时长输入框
    toggleBanTime();
    
    // 显示模态框
    const banModal = new bootstrap.Modal(document.getElementById('banUserModal'));
    banModal.show();
}

// 切换禁言时长显示
function toggleBanTime() {
    const banType = document.getElementById('ban-type').value;
    const banTimeSection = document.getElementById('ban-time-section');
    
    if (banType === 'temporary') {
        banTimeSection.style.display = 'block';
    } else {
        banTimeSection.style.display = 'none';
    }
}

// 执行禁言操作
async function banUser() {
    const banType = document.getElementById('ban-type').value;
    const banHours = parseInt(document.getElementById('ban-hours').value) || 24;
    const banReason = document.getElementById('ban-reason').value.trim();
    
    // 验证输入
    if (banType === 'temporary' && (banHours < 1 || banHours > 720)) {
        alert('请输入1-720小时之间的有效时长');
        return;
    }
    
    if (!banReason) {
        alert('请输入禁言原因');
        return;
    }
    
    // 检查当前用户
    const currentUser = getCurrentUser();
    if (!currentUser) {
        alert('请先登录');
        return;
    }
    
    try {
        const response = await fetch(`/api/users/${currentBanUserId}/ban`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                admin_id: currentUser.user_id,
                ban_type: banType,
                duration_hours: banHours,
                reason: banReason
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert(`用户 ${currentBanUserName} 已被成功禁言`);
            
            // 关闭模态框
            const banModal = bootstrap.Modal.getInstance(document.getElementById('banUserModal'));
            banModal.hide();
            
            // 刷新用户列表
            await loadUsers();
        } else {
            alert('禁言失败：' + result.message);
        }
    } catch (error) {
        console.error('禁言操作错误:', error);
        alert('禁言操作时发生错误');
    }
}

// 解除禁言相关功能
let currentUnbanUserId = null;
let currentUnbanUserName = '';

// 显示解除禁言模态框
function showUnbanModal(userId, userName) {
    currentUnbanUserId = userId;
    currentUnbanUserName = userName;
    
    // 更新模态框标题和内容
    document.querySelector('#unbanUserModal .modal-title').textContent = `解除禁言：${userName}`;
    document.getElementById('unban-user-name').textContent = userName;
    
    // 重置表单
    document.getElementById('unban-reason').value = '';
    
    // 显示模态框
    const unbanModal = new bootstrap.Modal(document.getElementById('unbanUserModal'));
    unbanModal.show();
}

// 执行解除禁言操作
async function unbanUser() {
    const unbanReason = document.getElementById('unban-reason').value.trim();
    
    // 检查当前用户
    const currentUser = getCurrentUser();
    if (!currentUser) {
        alert('请先登录');
        return;
    }
    
    try {
        const response = await fetch(`/api/users/${currentUnbanUserId}/unban`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                admin_id: currentUser.user_id,
                reason: unbanReason
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert(`用户 ${currentUnbanUserName} 已成功解除禁言`);
            
            // 关闭模态框
            const unbanModal = bootstrap.Modal.getInstance(document.getElementById('unbanUserModal'));
            unbanModal.hide();
            
            // 刷新用户列表
            await loadUsers();
        } else {
            alert('解除禁言失败：' + result.message);
        }
    } catch (error) {
        console.error('解除禁言操作错误:', error);
        alert('解除禁言操作时发生错误');
    }
}

// 获取当前登录用户信息
function getCurrentUser() {
    return currentUser;
}

// 显示用户详情页面
async function showUserDetail(userId) {
    try {
        // 获取用户详情
        const response = await fetch(`/api/users/${userId}`);
        const result = await response.json();
        
        if (result.success) {
            const user = result.data;
            
            // 创建用户详情页面HTML
            const userDetailHtml = `
                <div class="card">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h4>用户详情</h4>
                        <button class="btn btn-outline-secondary btn-sm" id="back-to-search-btn">
                            <i class="fas fa-arrow-left"></i> 返回搜索结果
                        </button>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-6">
                                <h5>基本信息</h5>
                                <table class="table table-bordered">
                                    <tr>
                                        <th width="30%">用户名</th>
                                        <td>${user.username}</td>
                                    </tr>
                                    <tr>
                                        <th>真实姓名</th>
                                        <td>
                                            ${currentUser && (currentUser.role === 'teacher' || currentUser.role === 'admin') ? 
                                                (user.real_name || '未设置') : 
                                                '<span class="text-muted">仅教师可见</span>'}
                                        </td>
                                    </tr>
                                    <tr>
                                        <th>邮箱</th>
                                        <td>${user.email || '未设置'}</td>
                                    </tr>
                                    <tr>
                                        <th>学号</th>
                                        <td>${user.student_id || '未设置'}</td>
                                    </tr>
                                    <tr>
                                        <th>注册时间</th>
                                        <td>${new Date(user.create_time).toLocaleString()}</td>
                                    </tr>
                                    <tr>
                                        <th>最后登录</th>
                                        <td>${user.last_login ? new Date(user.last_login).toLocaleString() : '从未登录'}</td>
                                    </tr>
                                    <tr>
                                        <th>封禁状态</th>
                                        <td>
                                            <span class="badge ${user.status === 'banned' ? 'badge-danger' : 'badge-success'}">
                                                ${user.status === 'banned' ? '已封禁' : '正常'}
                                            </span>
                                        </td>
                                    </tr>
                                </table>
                            </div>
                            <div class="col-md-6">
                                <h5>统计信息</h5>
                                <div class="row text-center">
                                    <div class="col-4">
                                        <div class="card bg-primary text-white">
                                            <div class="card-body">
                                                <h3>${user.post_count || 0}</h3>
                                                <p class="mb-0">发帖数</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-4">
                                        <div class="card bg-success text-white">
                                            <div class="card-body">
                                                <h3>${user.reply_count || 0}</h3>
                                                <p class="mb-0">回复数</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-4">
                                        <div class="card bg-info text-white">
                                            <div class="card-body">
                                                <h3>${user.view_count || 0}</h3>
                                                <p class="mb-0">浏览量</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                                
                                <h5 class="mt-4">用户操作</h5>
                                <div class="d-grid gap-2">
                                    ${currentUser && currentUser.role === 'admin' ? `
                                        <button class="btn btn-danger" onclick="showBanModal(${user.user_id}, '${user.username}')">
                                            <i class="fas fa-ban"></i> 禁言用户
                                        </button>
                                        ${user.status === 'banned' ? `
                                        <button class="btn btn-success" onclick="showUnbanModal(${user.user_id}, '${user.username}')">
                                            <i class="fas fa-check"></i> 解除禁言
                                        </button>
                                    ` : ''}
                                    ` : ''}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // 显示用户详情页面
            const searchSection = document.getElementById('search-section');
            const userDetailSection = document.getElementById('user-detail-section');
            
            if (searchSection && searchSection.style.display !== 'none') {
                // 保存当前搜索内容
                const originalSearchContent = searchSection.innerHTML;
                
                // 切换到用户详情页面
                searchSection.style.display = 'none';
                userDetailSection.style.display = 'block';
                
                // 显示用户详情内容
                document.getElementById('user-detail-content').innerHTML = userDetailHtml;
                
                // 添加返回按钮事件监听器
                document.getElementById('back-to-search-btn').addEventListener('click', function() {
                    // 返回搜索页面
                    userDetailSection.style.display = 'none';
                    searchSection.style.display = 'block';
                    
                    // 恢复搜索内容
                    searchSection.innerHTML = originalSearchContent;
                    
                    // 重新绑定搜索表单事件
                    document.getElementById('search-form').addEventListener('submit', function(e) {
                        e.preventDefault();
                        performSearch();
                    });
                });
            } else {
                // 如果不在搜索页面，默认切换到搜索页面
                showSection('search');
                setTimeout(() => showUserDetail(userId), 100);
                return;
            }
        } else {
            alert('获取用户详情失败：' + result.message);
        }
    } catch (error) {
        console.error('加载用户详情错误:', error);
        alert('加载用户详情时发生错误');
    }
}