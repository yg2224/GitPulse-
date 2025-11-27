"""
API管理器 - 优化GitHub和LLM API的使用
"""

import time
import requests
from typing import Dict, Optional
from datetime import datetime, timezone

class APIManager:
    """API限制管理器"""

    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token
        self.github_limit = 5000 if github_token else 60  # 认证用户 vs 匿名用户
        self.github_remaining = self.github_limit
        self.github_reset_time = time.time() + 3600

        # 请求统计
        self.stats = {
            'github_requests': 0,
            'github_errors': 0,
            'llm_requests': 0,
            'llm_errors': 0,
            'start_time': time.time()
        }

    def check_github_rate_limit(self) -> Dict:
        """检查GitHub API限制状态"""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'GitHub-Analyzer'
        }

        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'

        try:
            response = requests.get('https://api.github.com/rate_limit', headers=headers)
            if response.status_code == 200:
                data = response.json()
                self.github_remaining = data['rate']['remaining']
                self.github_reset_time = data['rate']['reset']
                return data['rate']
            else:
                print(f"检查GitHub API限制失败: {response.status_code}")
                return {'remaining': self.github_remaining, 'reset': self.github_reset_time}

        except Exception as e:
            print(f"检查GitHub API限制出错: {e}")
            return {'remaining': self.github_remaining, 'reset': self.github_reset_time}

    def wait_for_github_rate_limit(self, buffer: int = 10):
        """等待GitHub API限制重置"""
        if self.github_remaining < buffer:
            current_time = time.time()
            wait_time = max(0, self.github_reset_time - current_time)

            if wait_time > 0:
                print(f"⏰ GitHub API限制接近，等待 {wait_time:.0f} 秒...")
                time.sleep(wait_time + 1)

                # 重新检查限制
                rate_info = self.check_github_rate_limit()
                self.github_remaining = rate_info['remaining']

    def can_make_github_request(self) -> bool:
        """检查是否可以发起GitHub API请求"""
        return self.github_remaining > 0

    def record_github_request(self, success: bool = True):
        """记录GitHub API请求"""
        self.stats['github_requests'] += 1
        self.github_remaining -= 1

        if not success:
            self.stats['github_errors'] += 1

    def record_llm_request(self, success: bool = True):
        """记录LLM API请求"""
        self.stats['llm_requests'] += 1

        if not success:
            self.stats['llm_errors'] += 1

    def get_usage_stats(self) -> Dict:
        """获取使用统计"""
        current_time = time.time()
        elapsed_time = current_time - self.stats['start_time']

        return {
            'github': {
                'total_requests': self.stats['github_requests'],
                'errors': self.stats['github_errors'],
                'remaining': self.github_remaining,
                'limit': self.github_limit,
                'reset_time': datetime.fromtimestamp(self.github_reset_time).strftime('%Y-%m-%d %H:%M:%S')
            },
            'llm': {
                'total_requests': self.stats['llm_requests'],
                'errors': self.stats['llm_errors']
            },
            'session': {
                'elapsed_time': elapsed_time,
                'requests_per_minute': (self.stats['github_requests'] + self.stats['llm_requests']) / max(elapsed_time / 60, 1)
            }
        }

    def print_usage_report(self):
        """打印使用报告"""
        stats = self.get_usage_stats()

        print("\n📊 API使用报告:")
        print("=" * 50)

        # GitHub API统计
        print("GitHub API:")
        print(f"  总请求数: {stats['github']['total_requests']}")
        print(f"  成功请求: {stats['github']['total_requests'] - stats['github']['errors']}")
        print(f"  失败请求: {stats['github']['errors']}")
        print(f"  剩余配额: {stats['github']['remaining']}/{stats['github']['limit']}")
        print(f"  重置时间: {stats['github']['reset_time']}")

        # LLM API统计
        print("\nLLM API:")
        print(f"  总请求数: {stats['llm']['total_requests']}")
        print(f"  成功请求: {stats['llm']['total_requests'] - stats['llm']['errors']}")
        print(f"  失败请求: {stats['llm']['errors']}")

        # 会话统计
        print(f"\n会话统计:")
        print(f"  运行时间: {stats['session']['elapsed_time']:.1f} 秒")
        print(f"  平均请求频率: {stats['session']['requests_per_minute']:.1f} 次/分钟")

        # 状态评估
        github_usage_percent = (stats['github']['total_requests'] / max(stats['github']['limit'], 1)) * 100
        if github_usage_percent > 80:
            print("⚠️  GitHub API使用率较高，建议稍后继续使用")
        elif stats['github']['remaining'] < 100:
            print("⚠️  GitHub API剩余配额较少")
        else:
            print("✅ API使用状态良好")

class RateLimitOptimizer:
    """API限制优化器"""

    def __init__(self, api_manager: APIManager):
        self.api_manager = api_manager

    def optimize_analysis_batch(self, users: list, max_concurrent: int = 3) -> list:
        """优化批量分析顺序"""
        # 根据API剩余配额调整批次大小
        remaining = self.api_manager.github_remaining

        if remaining < 100:
            # 配额紧张时，减少用户数
            batch_size = min(len(users), max_concurrent // 2)
            print(f"⚠️  API配额紧张，调整分析批次大小为: {batch_size}")
            return users[:batch_size]
        elif remaining < 500:
            # 配额一般时，正常处理
            batch_size = min(len(users), max_concurrent)
            print(f"ℹ️  API配额一般，批次大小: {batch_size}")
            return users[:batch_size]
        else:
            # 配额充足时，可以处理更多用户
            batch_size = min(len(users), max_concurrent * 2)
            print(f"✅ API配额充足，批次大小: {batch_size}")
            return users[:batch_size]

    def estimate_analysis_time(self, user_count: int, avg_repos: int = 10) -> Dict:
        """估算分析所需时间"""
        # GitHub API调用估算
        # 每个用户: 1(用户信息) + 1(仓库列表) + avg_repos(仓库详情) + avg_repos/2(其他信息)
        github_calls = user_count * (2 + avg_repos + avg_repos // 2)

        # LLM API调用估算
        # 每个用户: 1(技术评估) + 1(项目分析) + 1(建议生成)
        llm_calls = user_count * 3

        # 时间估算（考虑API延迟和限制）
        github_time = github_calls * 0.5  # 每次调用平均0.5秒
        llm_time = llm_calls * 3  # 每次LLM调用平均3秒
        total_time = github_time + llm_time

        return {
            'github_api_calls': github_calls,
            'llm_api_calls': llm_calls,
            'estimated_time_seconds': total_time,
            'estimated_time_minutes': total_time / 60,
            'recommended_batch_size': min(user_count, 5 if github_calls > 1000 else 10)
        }

    def suggest_optimization_strategy(self, user_count: int) -> str:
        """建议优化策略"""
        stats = self.api_manager.get_usage_stats()
        remaining = stats['github']['remaining']

        if remaining < 50:
            return """
            ⚠️  API配额严重不足建议：
            1. 立即停止批量分析
            2. 等待API限制重置（约1小时）
            3. 优先分析最重要的用户
            4. 考虑使用GitHub Enterprise或增加Token
            """
        elif remaining < 200:
            return """
            ⚠️  API配额紧张建议：
            1. 减少同时分析的用户数量
            2. 优先分析高分用户
            3. 缓存已分析的结果
            4. 延长分析间隔时间
            """
        elif user_count > 10:
            return """
            ℹ️  大批量分析建议：
            1. 分批进行分析（每批5-10个用户）
            2. 在批次间等待API恢复
            3. 优先分析活跃用户
            4. 保存中间结果防止中断
            """
        else:
            return """
            ✅ 当前配置合理：
            1. 可以正常进行分析
            2. 建议监控API使用情况
            3. 如有需要可调整批次大小
            """

def create_optimized_analyzer(github_token: str = None, openrouter_key: str = None):
    """创建优化版的分析器"""
    from llm_enhanced_analyzer import LLMEnhancedAnalyzer

    # 创建API管理器
    api_manager = APIManager(github_token)

    # 创建分析器并传入API管理器
    analyzer = LLMEnhancedAnalyzer(
        github_token=github_token,
        openrouter_key=openrouter_key
    )

    # 将API管理器附加到分析器
    analyzer.api_manager = api_manager

    return analyzer, api_manager

# 使用示例
if __name__ == '__main__':
    # 创建API管理器
    api_manager = APIManager()

    # 检查初始状态
    api_manager.check_github_rate_limit()
    api_manager.print_usage_report()

    # 创建优化器
    optimizer = RateLimitOptimizer(api_manager)

    # 演示优化建议
    users = ['user1', 'user2', 'user3', 'user4', 'user5']
    optimized_users = optimizer.optimize_analysis_batch(users)
    print(f"\n优化后的分析列表: {optimized_users}")

    # 估算时间
    time_estimate = optimizer.estimate_analysis_time(len(optimized_users))
    print(f"\n时间估算: {time_estimate['estimated_time_minutes']:.1f} 分钟")

    # 优化建议
    strategy = optimizer.suggest_optimization_strategy(len(optimized_users))
    print(f"\n优化建议: {strategy}")