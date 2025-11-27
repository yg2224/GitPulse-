#!/usr/bin/env python3
"""
GitHub Project Analyzer
分析GitHub用户项目并生成评分、排行榜和综合分析报告
"""

import requests
import json
import time
import statistics
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import os

@dataclass
class RepositoryStats:
    """仓库统计信息"""
    name: str
    stars: int
    forks: int
    watchers: int
    issues: int
    language: str
    size_kb: int
    created_at: str
    updated_at: str
    has_readme: bool
    has_license: bool
    has_tests: bool
    has_actions: bool
    commit_count: int
    contributor_count: int

@dataclass
class UserStats:
    """用户统计信息"""
    username: str
    followers: int
    following: int
    public_repos: int
    created_at: str
    bio: str
    location: str
    company: str
    total_stars: int
    total_forks: int
    avg_repo_score: float
    top_languages: List[Tuple[str, int]]

class GitHubAnalyzer:
    """GitHub分析器主类"""

    def __init__(self, token: Optional[str] = None):
        self.token = token or os.getenv('GITHUB_TOKEN')
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'GitHub-Analyzer'
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'

        self.base_url = 'https://api.github.com'
        self.rate_limit_remaining = 60  # 默认匿名用户限制

    def check_rate_limit(self) -> Dict:
        """检查API限制"""
        response = requests.get(f'{self.base_url}/rate_limit', headers=self.headers)
        if response.status_code == 200:
            data = response.json()
            self.rate_limit_remaining = data['rate']['remaining']
            return data['rate']
        return {'remaining': 0, 'reset': time.time() + 3600}

    def wait_for_rate_limit(self):
        """等待API限制重置"""
        rate_info = self.check_rate_limit()
        if rate_info['remaining'] < 5:
            reset_time = rate_info['reset']
            wait_time = max(0, reset_time - time.time())
            if wait_time > 0:
                print(f"等待 {wait_time} 秒以重置API限制...")
                time.sleep(wait_time + 1)

    def get_user_info(self, username: str) -> Optional[Dict]:
        """获取用户信息"""
        self.wait_for_rate_limit()
        response = requests.get(f'{self.base_url}/users/{username}', headers=self.headers)

        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            print(f"用户 {username} 未找到")
            return None
        else:
            print(f"获取用户 {username} 信息失败: {response.status_code}")
            return None

    def get_user_repositories(self, username: str, per_page: int = 100) -> List[Dict]:
        """获取用户的所有仓库"""
        repos = []
        page = 1

        while True:
            self.wait_for_rate_limit()
            response = requests.get(
                f'{self.base_url}/users/{username}/repos',
                headers=self.headers,
                params={'per_page': per_page, 'page': page, 'type': 'owner'}
            )

            if response.status_code != 200:
                print(f"获取仓库失败: {response.status_code}")
                break

            page_repos = response.json()
            if not page_repos:
                break

            repos.extend(page_repos)
            page += 1

            # 限制获取的仓库数量，避免API限制
            if len(repos) >= 100:
                break

        return repos

    def get_repository_details(self, owner: str, repo: str) -> Optional[Dict]:
        """获取仓库详细信息"""
        self.wait_for_rate_limit()
        response = requests.get(f'{self.base_url}/repos/{owner}/{repo}', headers=self.headers)

        if response.status_code == 200:
            return response.json()
        return None

    def get_repository_commits(self, owner: str, repo: str, limit: int = 100) -> List[Dict]:
        """获取仓库提交记录"""
        self.wait_for_rate_limit()
        response = requests.get(
            f'{self.base_url}/repos/{owner}/{repo}/commits',
            headers=self.headers,
            params={'per_page': min(limit, 100)}
        )

        if response.status_code == 200:
            return response.json()
        return []

    def get_repository_contributors(self, owner: str, repo: str) -> List[Dict]:
        """获取仓库贡献者"""
        self.wait_for_rate_limit()
        response = requests.get(
            f'{self.base_url}/repos/{owner}/{repo}/contributors',
            headers=self.headers,
            params={'per_page': 100}
        )

        if response.status_code == 200:
            return response.json()
        return []

    def check_file_exists(self, owner: str, repo: str, file_path: str) -> bool:
        """检查文件是否存在"""
        self.wait_for_rate_limit()
        response = requests.get(
            f'{self.base_url}/repos/{owner}/{repo}/contents/{file_path}',
            headers=self.headers
        )
        return response.status_code == 200

    def analyze_repository(self, repo_data: Dict) -> RepositoryStats:
        """分析单个仓库"""
        owner = repo_data['owner']['login']
        repo_name = repo_data['name']

        # 获取额外信息
        commits = self.get_repository_commits(owner, repo_name, limit=50)
        contributors = self.get_repository_contributors(owner, repo_name)

        # 检查关键文件
        has_readme = self.check_file_exists(owner, repo_name, 'README.md')
        has_license = (
            self.check_file_exists(owner, repo_name, 'LICENSE') or
            self.check_file_exists(owner, repo_name, 'LICENSE.md') or
            self.check_file_exists(owner, repo_name, 'LICENSE.txt')
        )
        has_tests = (
            self.check_file_exists(owner, repo_name, 'tests') or
            self.check_file_exists(owner, repo_name, 'test') or
            self.check_file_exists(owner, repo_name, 'spec')
        )
        has_actions = self.check_file_exists(owner, repo_name, '.github/workflows')

        return RepositoryStats(
            name=repo_name,
            stars=repo_data.get('stargazers_count', 0),
            forks=repo_data.get('forks_count', 0),
            watchers=repo_data.get('watchers_count', 0),
            issues=repo_data.get('open_issues_count', 0),
            language=repo_data.get('language', 'Unknown'),
            size_kb=repo_data.get('size', 0),
            created_at=repo_data.get('created_at', ''),
            updated_at=repo_data.get('updated_at', ''),
            has_readme=has_readme,
            has_license=has_license,
            has_tests=has_tests,
            has_actions=has_actions,
            commit_count=len(commits),
            contributor_count=len(contributors)
        )

    def calculate_repository_score(self, stats: RepositoryStats) -> float:
        """计算仓库评分"""
        score = 0.0

        # 基础评分 (40分)
        # Stars评分 (15分)
        if stats.stars >= 1000:
            score += 15
        elif stats.stars >= 500:
            score += 12
        elif stats.stars >= 100:
            score += 8
        elif stats.stars >= 50:
            score += 5
        elif stats.stars >= 10:
            score += 3
        else:
            score += 1

        # Forks评分 (10分)
        if stats.forks >= 100:
            score += 10
        elif stats.forks >= 50:
            score += 7
        elif stats.forks >= 20:
            score += 5
        elif stats.forks >= 5:
            score += 3
        else:
            score += 1

        # 活跃度评分 (15分)
        # 最近更新 (8分)
        try:
            updated_date = datetime.fromisoformat(stats.updated_at.replace('Z', '+00:00'))
            days_since_update = (datetime.now(timezone.utc) - updated_date).days
            if days_since_update <= 7:
                score += 8
            elif days_since_update <= 30:
                score += 6
            elif days_since_update <= 90:
                score += 4
            elif days_since_update <= 365:
                score += 2
        except:
            score += 2

        # 提交频率 (7分)
        if stats.commit_count >= 50:
            score += 7
        elif stats.commit_count >= 20:
            score += 5
        elif stats.commit_count >= 10:
            score += 3
        elif stats.commit_count >= 5:
            score += 2
        else:
            score += 1

        # 质量评分 (35分)
        # 文档完整性 (10分)
        if stats.has_readme:
            score += 10

        # 许可证 (8分)
        if stats.has_license:
            score += 8

        # 测试覆盖 (7分)
        if stats.has_tests:
            score += 7

        # CI/CD (5分)
        if stats.has_actions:
            score += 5

        # 贡献者数量 (5分)
        if stats.contributor_count >= 10:
            score += 5
        elif stats.contributor_count >= 5:
            score += 3
        elif stats.contributor_count >= 2:
            score += 2
        else:
            score += 1

        # 规模评分 (15分)
        if stats.size_kb >= 10000:  # 10MB
            score += 15
        elif stats.size_kb >= 5000:
            score += 12
        elif stats.size_kb >= 1000:
            score += 8
        elif stats.size_kb >= 500:
            score += 5
        elif stats.size_kb >= 100:
            score += 3
        else:
            score += 1

        # 语言加分 (10分)
        popular_languages = ['Python', 'JavaScript', 'TypeScript', 'Java', 'Go', 'Rust', 'C++', 'C#']
        if stats.language in popular_languages:
            score += 10
        elif stats.language and stats.language != 'Unknown':
            score += 5

        return min(100.0, score)  # 最高100分

    def analyze_user(self, username: str) -> Optional[Dict]:
        """分析用户整体情况"""
        print(f"正在分析用户: {username}")

        # 获取用户信息
        user_info = self.get_user_info(username)
        if not user_info:
            return None

        # 获取用户仓库
        repos = self.get_user_repositories(username)
        if not repos:
            print(f"用户 {username} 没有公开仓库")
            return None

        print(f"找到 {len(repos)} 个仓库，开始分析...")

        # 分析每个仓库
        repo_analyses = []
        total_stars = 0
        total_forks = 0
        language_stats = {}

        for i, repo in enumerate(repos, 1):
            if repo.get('fork', False):  # 跳过fork的仓库
                continue

            print(f"分析仓库 {i}/{len(repos)}: {repo['name']}")

            try:
                stats = self.analyze_repository(repo)
                score = self.calculate_repository_score(stats)

                repo_analyses.append({
                    'stats': stats,
                    'score': score
                })

                total_stars += stats.stars
                total_forks += stats.forks

                # 统计语言
                if stats.language and stats.language != 'Unknown':
                    language_stats[stats.language] = language_stats.get(stats.language, 0) + 1

            except Exception as e:
                print(f"分析仓库 {repo['name']} 时出错: {e}")
                continue

        if not repo_analyses:
            print(f"用户 {username} 没有有效的仓库用于分析")
            return None

        # 计算平均分
        scores = [analysis['score'] for analysis in repo_analyses]
        avg_score = statistics.mean(scores)
        median_score = statistics.median(scores)

        # 获取主要语言
        top_languages = sorted(language_stats.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            'user_info': user_info,
            'repositories': repo_analyses,
            'summary': {
                'total_repos': len(repo_analyses),
                'total_stars': total_stars,
                'total_forks': total_forks,
                'average_score': avg_score,
                'median_score': median_score,
                'highest_score': max(scores),
                'lowest_score': min(scores),
                'top_languages': top_languages
            }
        }

    def generate_user_report(self, analysis: Dict) -> str:
        """生成用户分析报告"""
        user_info = analysis['user_info']
        summary = analysis['summary']

        report = f"""
# GitHub 用户分析报告 - {user_info['login']}

## 基本信息
- **用户名**: {user_info['login']}
- **注册时间**: {user_info.get('created_at', 'N/A')[:10]}
- **个人简介**: {user_info.get('bio', '暂无')}
- **所在地**: {user_info.get('location', '未填写')}
- **公司**: {user_info.get('company', '未填写')}
- **关注者**: {user_info['followers']:,} | 关注中: {user_info['following']:,}

## 项目统计
- **公开项目**: {summary['total_repos']} 个
- **总 Star 数**: {summary['total_stars']:,}
- **总 Fork 数**: {summary['total_forks']:,}
- **平均评分**: {summary['average_score']:.1f}/100
- **中位数评分**: {summary['median_score']:.1f}/100
- **最高评分**: {summary['highest_score']:.1f}/100
- **最低评分**: {summary['lowest_score']:.1f}/100

## 技术栈分析
"""

        if summary['top_languages']:
            report += "主要编程语言:\n"
            for lang, count in summary['top_languages']:
                report += f"- {lang}: {count} 个项目\n"
        else:
            report += "暂无可识别的编程语言信息\n"

        # 项目质量分析
        quality_analysis = self._analyze_quality(analysis['repositories'])
        report += f"""
## 项目质量分析
{quality_analysis}

## 综合评分
**总体得分: {summary['average_score']:.1f}/100**

"""

        # 等级评定
        score = summary['average_score']
        if score >= 90:
            level = "S级 (卓越)"
            description = "项目质量极高，在GitHub社区具有重要影响力"
        elif score >= 80:
            level = "A级 (优秀)"
            description = "项目质量优秀，具有良好的开发实践"
        elif score >= 70:
            level = "B级 (良好)"
            description = "项目质量良好，有一定的技术深度"
        elif score >= 60:
            level = "C级 (及格)"
            description = "项目质量一般，需要改进的地方较多"
        else:
            level = "D级 (需改进)"
            description = "项目质量需要大幅提升"

        report += f"""
## 等级评定
- **等级**: {level}
- **评价**: {description}

## 改进建议
{self._generate_suggestions(analysis)}

## 项目详情
"""

        # 显示前10个项目
        top_repos = sorted(analysis['repositories'], key=lambda x: x['score'], reverse=True)[:10]
        for i, repo in enumerate(top_repos, 1):
            stats = repo['stats']
            report += f"""
### {i}. {stats.name} - {repo['score']:.1f}分
- ⭐ Stars: {stats.stars:,} | 🍴 Forks: {stats.forks:,}
- 📊 大小: {stats.size_kb:,}KB | 💻 语言: {stats.language}
- 📅 创建: {stats.created_at[:10]} | 更新: {stats.updated_at[:10]}
- 📋 Issues: {stats.issues} | 👥 贡献者: {stats.contributor_count}
- 📚 文档: {'✅' if stats.has_readme else '❌'} | 📄 许可证: {'✅' if stats.has_license else '❌'}
- 🧪 测试: {'✅' if stats.has_tests else '❌'} | 🚀 CI/CD: {'✅' if stats.has_actions else '❌'}
"""

        return report

    def _analyze_quality(self, repositories: List[Dict]) -> str:
        """分析项目质量"""
        total_repos = len(repositories)

        # 统计各项质量指标
        has_readme = sum(1 for repo in repositories if repo['stats'].has_readme)
        has_license = sum(1 for repo in repositories if repo['stats'].has_license)
        has_tests = sum(1 for repo in repositories if repo['stats'].has_tests)
        has_actions = sum(1 for repo in repositories if repo['stats'].has_actions)

        recent_updates = 0
        for repo in repositories:
            try:
                updated_date = datetime.fromisoformat(repo['stats'].updated_at.replace('Z', '+00:00'))
                days_since_update = (datetime.now(timezone.utc) - updated_date).days
                if days_since_update <= 30:
                    recent_updates += 1
            except:
                pass

        report = f"""
- **文档完整性**: {has_readme}/{total_repos} 个项目有README ({has_readme/total_repos*100:.1f}%)
- **许可证规范**: {has_license}/{total_repos} 个项目有许可证 ({has_license/total_repos*100:.1f}%)
- **测试覆盖**: {has_tests}/{total_repos} 个项目有测试 ({has_tests/total_repos*100:.1f}%)
- **CI/CD集成**: {has_actions}/{total_repos} 个项目有Actions ({has_actions/total_repos*100:.1f}%)
- **近期活跃**: {recent_updates}/{total_repos} 个项目30天内有更新 ({recent_updates/total_repos*100:.1f}%)
"""
        return report

    def _generate_suggestions(self, analysis: Dict) -> str:
        """生成改进建议"""
        suggestions = []
        summary = analysis['summary']
        repositories = analysis['repositories']

        # 基于平均分给出建议
        avg_score = summary['average_score']

        if avg_score < 60:
            suggestions.append("- 🎯 建议从基础开始完善项目文档和许可证")
            suggestions.append("- 📚 为所有项目添加README文档")
            suggestions.append("- 📄 添加合适的开源许可证")

        if avg_score < 80:
            suggestions.append("- 🧪 增加单元测试和集成测试")
            suggestions.append("- 🚀 配置CI/CD自动化流程")
            suggestions.append("- 📝 定期更新项目文档")

        # 检查低分项目
        low_score_repos = [repo for repo in repositories if repo['score'] < 60]
        if low_score_repos:
            suggestions.append(f"- 🔧 重点关注评分较低的 {len(low_score_repos)} 个项目")

        # 检查活跃度
        inactive_repos = []
        for repo in repositories:
            try:
                updated_date = datetime.fromisoformat(repo['stats'].updated_at.replace('Z', '+00:00'))
                days_since_update = (datetime.now(timezone.utc) - updated_date).days
                if days_since_update > 180:  # 超过半年未更新
                    inactive_repos.append(repo['stats'].name)
            except:
                pass

        if inactive_repos:
            suggestions.append(f"- ⏰ 考虑更新 {len(inactive_repos)} 个长期未维护的项目")

        # 检查star增长
        low_star_repos = [repo for repo in repositories if repo['stats'].stars < 5]
        if low_star_repos:
            suggestions.append(f"- 🌟 推广宣传 {len(low_star_repos)} 个star较少的项目")

        if not suggestions:
            suggestions.append("- 🎉 项目整体质量良好，继续保持！")
            suggestions.append("- 💡 可以考虑开源贡献和社区建设")

        return "\n".join(suggestions)

    def generate_ranking_report(self, user_analyses: Dict[str, Dict]) -> str:
        """生成排行榜报告"""
        if not user_analyses:
            return "暂无用户数据"

        # 按平均分排序
        sorted_users = sorted(
            user_analyses.items(),
            key=lambda x: x[1]['summary']['average_score'],
            reverse=True
        )

        report = """
# GitHub 用户排行榜

## 排名统计
"""

        for i, (username, analysis) in enumerate(sorted_users, 1):
            summary = analysis['summary']
            user_info = analysis['user_info']

            # 等级评定
            score = summary['average_score']
            if score >= 90:
                level = "🥇 S级"
            elif score >= 80:
                level = "🥈 A级"
            elif score >= 70:
                level = "🥉 B级"
            elif score >= 60:
                level = "📈 C级"
            else:
                level = "📉 D级"

            report += f"""
### 第{i}名 - {username}
- **综合评分**: {score:.1f}/100 ({level})
- **项目数量**: {summary['total_repos']} 个
- **总 Stars**: {summary['total_stars']:,}
- **主要语言**: {', '.join([lang for lang, _ in summary['top_languages'][:3]])}
- **GitHub**: https://github.com/{username}
"""

        # 统计信息
        total_users = len(sorted_users)
        total_repos = sum(analysis['summary']['total_repos'] for _, analysis in sorted_users)
        total_stars = sum(analysis['summary']['total_stars'] for _, analysis in sorted_users)
        avg_score = statistics.mean([analysis['summary']['average_score'] for _, analysis in sorted_users])

        report += f"""
## 总体统计
- **参与用户**: {total_users} 人
- **总项目数**: {total_repos} 个
- **总 Stars**: {total_stars:,}
- **平均评分**: {avg_score:.1f}/100

## 评分标准说明
- **S级 (90-100分)**: 项目质量极高，在GitHub社区具有重要影响力
- **A级 (80-89分)**: 项目质量优秀，具有良好的开发实践
- **B级 (70-79分)**: 项目质量良好，有一定的技术深度
- **C级 (60-69分)**: 项目质量一般，需要改进的地方较多
- **D级 (0-59分)**: 项目质量需要大幅提升

*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

        return report

def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='GitHub 项目分析工具')
    parser.add_argument('users', nargs='+', help='要分析的GitHub用户名')
    parser.add_argument('--token', help='GitHub API Token (可选，但建议使用)')
    parser.add_argument('--output', '-o', help='输出文件名 (默认: 自动生成)')
    parser.add_argument('--format', choices=['text', 'json'], default='text', help='输出格式')
    parser.add_argument('--ranking', action='store_true', help='生成排行榜')

    args = parser.parse_args()

    # 创建分析器
    analyzer = GitHubAnalyzer(token=args.token)

    # 检查API限制
    rate_info = analyzer.check_rate_limit()
    print(f"API剩余调用次数: {rate_info['remaining']}")

    if rate_info['remaining'] < len(args.users) * 2:
        print("警告: API调用次数可能不足，建议使用GitHub Token")

    # 分析用户
    user_analyses = {}

    for username in args.users:
        try:
            analysis = analyzer.analyze_user(username)
            if analysis:
                user_analyses[username] = analysis

                # 生成个人报告
                report = analyzer.generate_user_report(analysis)

                if args.output:
                    output_file = f"{args.output}_{username}.md"
                else:
                    output_file = f"github_analysis_{username}.md"

                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(report)

                print(f"用户 {username} 的分析报告已保存到: {output_file}")

        except Exception as e:
            print(f"分析用户 {username} 时出错: {e}")
            continue

    # 生成排行榜
    if args.ranking and len(user_analyses) > 1:
        ranking_report = analyzer.generate_ranking_report(user_analyses)

        if args.output:
            ranking_file = f"{args.output}_ranking.md"
        else:
            ranking_file = "github_ranking.md"

        with open(ranking_file, 'w', encoding='utf-8') as f:
            f.write(ranking_report)

        print(f"排行榜已保存到: {ranking_file}")

    # 生成JSON格式数据
    if args.format == 'json' and user_analyses:
        json_data = {}
        for username, analysis in user_analyses.items():
            json_data[username] = {
                'user_info': analysis['user_info'],
                'summary': analysis['summary'],
                'repositories': [
                    {
                        'name': repo['stats'].name,
                        'score': repo['score'],
                        'stars': repo['stats'].stars,
                        'forks': repo['stats'].forks,
                        'language': repo['stats'].language
                    }
                    for repo in analysis['repositories']
                ]
            }

        json_file = args.output or "github_analysis"
        with open(f"{json_file}.json", 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        print(f"JSON数据已保存到: {json_file}.json")

    print("分析完成！")

if __name__ == '__main__':
    main()