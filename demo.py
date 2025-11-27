#!/usr/bin/env python3
"""
GitHub Analyzer 演示脚本
演示如何使用GitHub项目分析器
"""

import os
import sys
from github_analyzer import GitHubAnalyzer

def demo_single_user():
    """演示单个用户分析"""
    print("=== 单个用户分析演示 ===")

    # 创建分析器（无token，使用匿名访问）
    analyzer = GitHubAnalyzer()

    # 检查API限制
    rate_info = analyzer.check_rate_limit()
    print(f"API剩余调用次数: {rate_info['remaining']}")

    if rate_info['remaining'] < 10:
        print("API调用次数不足，演示可能受限")
        return

    # 分析示例用户（使用GitHub官方账号）
    username = "octocat"  # GitHub的吉祥物账号
    print(f"\n正在分析用户: {username}")

    analysis = analyzer.analyze_user(username)
    if analysis:
        # 生成报告
        report = analyzer.generate_user_report(analysis)

        # 保存报告
        output_file = f"demo_analysis_{username}.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)

        print(f"分析完成！报告已保存到: {output_file}")

        # 显示简要信息
        summary = analysis['summary']
        print(f"\n简要统计:")
        print(f"- 项目数量: {summary['total_repos']}")
        print(f"- 总Stars: {summary['total_stars']:,}")
        print(f"- 平均评分: {summary['average_score']:.1f}/100")

        # 显示前几名项目
        top_repos = sorted(analysis['repositories'], key=lambda x: x['score'], reverse=True)[:3]
        print(f"\n评分最高的3个项目:")
        for i, repo in enumerate(top_repos, 1):
            print(f"{i}. {repo['stats'].name}: {repo['score']:.1f}分")
    else:
        print(f"分析用户 {username} 失败")

def demo_multiple_users():
    """演示多用户分析和排行榜"""
    print("\n=== 多用户分析和排行榜演示 ===")

    # 使用一些知名的开源项目维护者
    demo_users = ["torvalds", "gaearon", "mjmahone"]  # Linux、React、GitHub员工

    analyzer = GitHubAnalyzer()

    # 检查API限制
    rate_info = analyzer.check_rate_limit()
    print(f"API剩余调用次数: {rate_info['remaining']}")

    if rate_info['remaining'] < len(demo_users) * 10:
        print("API调用次数不足，演示受限")
        demo_users = demo_users[:2]  # 减少用户数量

    user_analyses = {}

    for username in demo_users:
        print(f"\n分析用户: {username}")
        try:
            analysis = analyzer.analyze_user(username)
            if analysis:
                user_analyses[username] = analysis

                # 生成个人报告
                report = analyzer.generate_user_report(analysis)
                with open(f"demo_analysis_{username}.md", 'w', encoding='utf-8') as f:
                    f.write(report)

                print(f"✓ {username} 分析完成")
            else:
                print(f"✗ {username} 分析失败")

        except Exception as e:
            print(f"✗ {username} 分析出错: {e}")
            continue

    # 生成排行榜
    if len(user_analyses) >= 2:
        print(f"\n生成排行榜 ({len(user_analyses)} 个用户)")
        ranking_report = analyzer.generate_ranking_report(user_analyses)

        with open("demo_ranking.md", 'w', encoding='utf-8') as f:
            f.write(ranking_report)

        print("排行榜已保存到: demo_ranking.md")

        # 显示排行榜简要信息
        print(f"\n排行榜简要信息:")
        sorted_users = sorted(
            user_analyses.items(),
            key=lambda x: x[1]['summary']['average_score'],
            reverse=True
        )

        for i, (username, analysis) in enumerate(sorted_users, 1):
            summary = analysis['summary']
            print(f"{i}. {username}: {summary['average_score']:.1f}分 "
                  f"({summary['total_repos']}项目, {summary['total_stars']}stars)")
    else:
        print("用户数量不足，无法生成排行榜")

def demo_with_token():
    """演示使用GitHub Token的高级功能"""
    print("\n=== 使用GitHub Token演示 ===")

    # 从环境变量获取token
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("未找到GITHUB_TOKEN环境变量，跳过token演示")
        print("可以设置环境变量: export GITHUB_TOKEN='your_token_here'")
        return

    analyzer = GitHubAnalyzer(token=token)

    # 检查API限制（应该显示更高的限制）
    rate_info = analyzer.check_rate_limit()
    print(f"使用Token的API限制: {rate_info['remaining']}/5000")

    # 分析一个用户
    username = "microsoft"  # 一个项目较多的组织
    print(f"\n分析组织: {username}")

    analysis = analyzer.analyze_user(username)
    if analysis:
        summary = analysis['summary']
        print(f"分析完成！")
        print(f"- 项目数量: {summary['total_repos']}")
        print(f"- 总Stars: {summary['total_stars']:,}")
        print(f"- 平均评分: {summary['average_score']:.1f}/100")

        # 由于微软项目很多，这里只显示统计信息
        print(f"\n主要编程语言:")
        for lang, count in summary['top_languages'][:5]:
            print(f"- {lang}: {count} 个项目")

def show_help():
    """显示使用帮助"""
    help_text = """
GitHub Analyzer 演示脚本

可用演示:
1. 单个用户分析 - 分析GitHub官方账号
2. 多用户排行榜 - 分析多个知名开发者
3. Token使用演示 - 展示使用GitHub Token的优势

使用方法:
    python demo.py [演示编号]

演示编号:
    1 - 单个用户分析
    2 - 多用户排行榜
    3 - Token使用演示
    all - 运行所有演示
    help - 显示帮助信息

环境变量:
    GITHUB_TOKEN - GitHub API Token (可选，但推荐使用)

示例:
    python demo.py 1          # 运行单个用户分析
    python demo.py all        # 运行所有演示
    python demo.py help       # 显示帮助信息
"""
    print(help_text)

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("请提供演示编号")
        show_help()
        return

    demo_type = sys.argv[1]

    if demo_type == "help":
        show_help()
        return

    if demo_type == "1":
        demo_single_user()
    elif demo_type == "2":
        demo_multiple_users()
    elif demo_type == "3":
        demo_with_token()
    elif demo_type == "all":
        print("运行所有演示...")
        demo_single_user()
        demo_multiple_users()
        demo_with_token()
    else:
        print(f"未知的演示类型: {demo_type}")
        show_help()

    print("\n演示完成！")
    print("生成的文件:")
    print("- demo_analysis_*.md - 个人分析报告")
    print("- demo_ranking.md - 排行榜报告")

if __name__ == "__main__":
    main()