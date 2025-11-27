#!/usr/bin/env python3
"""
GitHub Analyzer 使用示例
展示各种使用场景和最佳实践
"""

from github_analyzer import GitHubAnalyzer
import json

def example_basic_analysis():
    """基础分析示例"""
    print("=== 基础分析示例 ===")

    # 创建分析器
    analyzer = GitHubAnalyzer()

    # 要分析的用户
    username = "octocat"

    print(f"正在分析用户: {username}")

    # 执行分析
    analysis = analyzer.analyze_user(username)

    if analysis:
        # 获取基本信息
        user_info = analysis['user_info']
        summary = analysis['summary']

        print(f"用户: {user_info['login']}")
        print(f"项目数量: {summary['total_repos']}")
        print(f"总Stars: {summary['total_stars']}")
        print(f"平均评分: {summary['average_score']:.1f}/100")

        # 显示主要语言
        if summary['top_languages']:
            print("主要编程语言:")
            for lang, count in summary['top_languages']:
                print(f"  - {lang}: {count} 个项目")

        # 显示最佳项目
        top_repo = max(analysis['repositories'], key=lambda x: x['score'])
        print(f"最佳项目: {top_repo['stats'].name} ({top_repo['score']:.1f}分)")

def example_multiple_users():
    """多用户分析示例"""
    print("\n=== 多用户分析示例 ===")

    analyzer = GitHubAnalyzer()

    # 分析多个用户
    users = ["octocat", "github"]
    results = {}

    for username in users:
        print(f"\n分析用户: {username}")
        analysis = analyzer.analyze_user(username)
        if analysis:
            results[username] = analysis
            print(f"✓ 完成 - 评分: {analysis['summary']['average_score']:.1f}")
        else:
            print(f"✗ 失败")

    # 显示对比结果
    if results:
        print("\n=== 用户对比 ===")
        for username, analysis in results.items():
            summary = analysis['summary']
            print(f"{username}:")
            print(f"  - 项目数: {summary['total_repos']}")
            print(f"  - 总Stars: {summary['total_stars']}")
            print(f"  - 平均分: {summary['average_score']:.1f}")

def example_custom_scoring():
    """自定义评分示例"""
    print("\n=== 自定义评分示例 ===")

    analyzer = GitHubAnalyzer()

    # 分析用户
    username = "octocat"
    analysis = analyzer.analyze_user(username)

    if analysis:
        # 自定义评分逻辑
        repositories = analysis['repositories']

        print(f"{username} 的项目评分详情:")
        print("-" * 50)

        for repo in repositories:
            stats = repo['stats']
            score = repo['score']

            # 显示评分组成
            print(f"项目: {stats.name}")
            print(f"  总分: {score:.1f}/100")
            print(f"  Stars: {stats.stars}")
            print(f"  Forks: {stats.forks}")
            print(f"  语言: {stats.language}")
            print(f"  文档: {'✅' if stats.has_readme else '❌'}")
            print(f"  许可证: {'✅' if stats.has_license else '❌'}")
            print(f"  测试: {'✅' if stats.has_tests else '❌'}")
            print(f"  CI/CD: {'✅' if stats.has_actions else '❌'}")
            print()

def example_export_data():
    """数据导出示例"""
    print("\n=== 数据导出示例 ===")

    analyzer = GitHubAnalyzer()

    # 分析用户
    username = "octocat"
    analysis = analyzer.analyze_user(username)

    if analysis:
        # 导出为简化JSON格式
        export_data = {
            'username': username,
            'summary': analysis['summary'],
            'repositories': []
        }

        # 简化仓库数据
        for repo in analysis['repositories']:
            stats = repo['stats']
            export_data['repositories'].append({
                'name': stats.name,
                'score': repo['score'],
                'stars': stats.stars,
                'forks': stats.forks,
                'language': stats.language,
                'has_readme': stats.has_readme,
                'has_license': stats.has_license,
                'has_tests': stats.has_tests,
                'updated_at': stats.updated_at
            })

        # 保存到文件
        output_file = f"{username}_export.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)

        print(f"数据已导出到: {output_file}")

def example_ranking_system():
    """排行榜系统示例"""
    print("\n=== 排行榜系统示例 ===")

    analyzer = GitHubAnalyzer()

    # 分析多个用户
    users = ["octocat", "github"]
    user_data = {}

    for username in users:
        analysis = analyzer.analyze_user(username)
        if analysis:
            user_data[username] = analysis

    # 生成排行榜
    if len(user_data) >= 2:
        ranking_report = analyzer.generate_ranking_report(user_data)
        print(ranking_report)
    else:
        print("需要至少2个用户才能生成排行榜")

def example_improvement_suggestions():
    """改进建议示例"""
    print("\n=== 改进建议示例 ===")

    analyzer = GitHubAnalyzer()

    # 分析一个项目较少的用户
    username = "octocat"
    analysis = analyzer.analyze_user(username)

    if analysis:
        # 生成详细报告（包含改进建议）
        report = analyzer.generate_user_report(analysis)

        # 提取建议部分
        lines = report.split('\n')
        in_suggestions = False
        suggestions = []

        for line in lines:
            if '## 改进建议' in line:
                in_suggestions = True
                continue
            elif in_suggestions and line.startswith('##'):
                break
            elif in_suggestions and line.strip():
                suggestions.append(line.strip())

        if suggestions:
            print("改进建议:")
            for suggestion in suggestions:
                if suggestion.startswith('-'):
                    print(f"  {suggestion}")

def example_batch_analysis():
    """批量分析示例"""
    print("\n=== 批量分析示例 ===")

    analyzer = GitHubAnalyzer()

    # 一批用户列表
    users = ["octocat", "github"]

    print(f"批量分析 {len(users)} 个用户...")

    results = {}
    failed_users = []

    for username in users:
        print(f"正在分析: {username}")
        try:
            analysis = analyzer.analyze_user(username)
            if analysis:
                results[username] = analysis
                print(f"✓ {username} 成功")
            else:
                failed_users.append(username)
                print(f"✗ {username} 失败")
        except Exception as e:
            failed_users.append(username)
            print(f"✗ {username} 错误: {e}")

    # 统计结果
    print(f"\n=== 批量分析结果 ===")
    print(f"成功: {len(results)} 个用户")
    print(f"失败: {len(failed_users)} 个用户")

    if results:
        # 计算总体统计
        total_repos = sum(analysis['summary']['total_repos'] for analysis in results.values())
        total_stars = sum(analysis['summary']['total_stars'] for analysis in results.values())
        avg_scores = [analysis['summary']['average_score'] for analysis in results.values()]
        overall_avg = sum(avg_scores) / len(avg_scores)

        print(f"总体统计:")
        print(f"- 总项目数: {total_repos}")
        print(f"- 总Stars: {total_stars:,}")
        print(f"- 平均评分: {overall_avg:.1f}/100")

def main():
    """运行所有示例"""
    examples = [
        ("基础分析", example_basic_analysis),
        ("多用户分析", example_multiple_users),
        ("自定义评分", example_custom_scoring),
        ("数据导出", example_export_data),
        ("排行榜系统", example_ranking_system),
        ("改进建议", example_improvement_suggestions),
        ("批量分析", example_batch_analysis),
    ]

    print("GitHub Analyzer 使用示例")
    print("=" * 50)

    # 运行所有示例
    for name, func in examples:
        try:
            func()
            print("\n" + "=" * 50)
        except Exception as e:
            print(f"示例 '{name}' 运行出错: {e}")
            print("\n" + "=" * 50)

    print("\n所有示例运行完成！")
    print("\n生成的文件:")
    print("- *_export.json - 导出的数据文件")
    print("- demo_analysis_*.md - 分析报告")

if __name__ == "__main__":
    main()