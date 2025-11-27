#!/usr/bin/env python3
"""
LLM增强版GitHub分析器演示
展示AI智能分析功能
"""

import os
import time
from llm_enhanced_analyzer import LLMEnhancedAnalyzer

def demo_llm_analysis():
    """演示LLM增强分析"""
    print("=== 🤖 LLM增强版GitHub分析器演示 ===")
    print("使用模型: x-ai/grok-4.1-fast:free")
    print("=" * 60)

    # 创建增强版分析器
    analyzer = LLMEnhancedAnalyzer(
        openrouter_key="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"
    )

    # 测试用户
    test_users = ["octocat", "github"]

    for username in test_users:
        print(f"\n🎯 开始分析用户: {username}")
        print("-" * 40)

        try:
            # 基础分析
            print("📊 执行基础分析...")
            analysis = analyzer.analyze_user(username)

            if not analysis:
                print(f"❌ 无法获取用户 {username} 的数据")
                continue

            print(f"✅ 基础分析完成 - 找到 {analysis['summary']['total_repos']} 个项目")

            # LLM增强分析
            print("🧠 执行AI增强分析...")
            print("这可能需要一些时间，请耐心等待...")

            # 1. 技术水平分析
            print("  └─ 分析技术水平...")
            tech_analysis = analyzer.analyze_user_technical_level(analysis)

            # 2. 最佳项目深度分析
            if analysis['repositories']:
                top_repo = max(analysis['repositories'], key=lambda x: x['score'])
                repo_stats = top_repo['stats']

                print(f"  └─ 深度分析最佳项目: {repo_stats.name}")

                # 技术栈分析
                print("    ├─ 技术栈分析...")
                tech_stack = analyzer.analyze_project_technology_stack({
                    'name': repo_stats.name,
                    'language': repo_stats.language,
                    'description': f"项目评分: {top_repo['score']:.1f}/100",
                    'topics': []
                })

                # 代码质量分析
                print("    ├─ 代码质量评估...")
                code_quality = analyzer.analyze_code_quality_and_maintainability(repo_stats)

                # 发展建议
                print("    ├─ 生成发展建议...")
                suggestions = analyzer.generate_project_development_suggestions(
                    repo_stats, top_repo['score']
                )

                # 趋势预测
                print("    └─ 预测发展趋势...")
                trends = analyzer.predict_project_trends(repo_stats)

            # 显示分析结果摘要
            print(f"\n📈 分析结果摘要 for {username}:")
            print(f"  技术能力评分: {tech_analysis.get('technical_level', 0):.0f}/100")
            print(f"  发展潜力评分: {tech_analysis.get('potential_score', 0):.0f}/100")

            if analysis['repositories']:
                print(f"  代码质量评分: {code_quality.get('quality_score', 0):.0f}/100")
                print(f"  社区健康评分: {analyzer._extract_health_score(code_quality.get('quality_analysis', '')):.0f}/100")
                print(f"  3个月预测增长: +{trends.get('predicted_stars_3m', 0)} stars")

            # 生成完整报告
            print(f"\n📝 生成完整报告...")
            enhanced_report = analyzer.generate_comprehensive_llm_report(analysis)

            # 保存报告
            output_file = f"llm_enhanced_analysis_{username}.md"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(enhanced_report)

            print(f"✅ LLM增强分析报告已保存: {output_file}")

            # 显示报告亮点
            print(f"\n🌟 报告亮点:")
            print(f"  - 包含AI技术深度分析")
            print(f"  - 代码质量智能评估")
            print(f"  - 发展趋势预测")
            print(f"  - 个性化改进建议")
            print(f"  - 职业发展路径规划")

        except Exception as e:
            print(f"❌ 分析用户 {username} 时出错: {e}")
            continue

def demo_single_repo_analysis():
    """演示单个项目的LLM分析"""
    print("\n=== 🔍 单个项目深度分析演示 ===")

    analyzer = LLMEnhancedAnalyzer(
        openrouter_key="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"
    )

    # 模拟项目数据
    mock_repo = {
        'name': 'awesome-project',
        'language': 'Python',
        'description': '一个 awesome 的全栈Web应用项目',
        'topics': ['web', 'python', 'django', 'react', 'fullstack']
    }

    print("分析项目技术栈...")
    tech_analysis = analyzer.analyze_project_technology_stack(mock_repo)

    print("项目技术栈分析结果:")
    print(tech_analysis['technology_analysis'])

    # 模拟RepositoryStats
    from github_analyzer import RepositoryStats
    mock_stats = RepositoryStats(
        name="awesome-project",
        stars=1250,
        forks=234,
        watchers=89,
        issues=12,
        language="Python",
        size_kb=5240,
        created_at="2023-01-15T00:00:00Z",
        updated_at="2024-12-01T00:00:00Z",
        has_readme=True,
        has_license=True,
        has_tests=True,
        has_actions=True,
        commit_count=156,
        contributor_count=23
    )

    print("\n进行代码质量分析...")
    quality_analysis = analyzer.analyze_code_quality_and_maintainability(mock_stats)

    print("代码质量评估:")
    print(f"质量评分: {quality_analysis.get('quality_score', 0):.1f}/100")
    print(quality_analysis['quality_analysis'])

    print("\n生成发展建议...")
    suggestions = analyzer.generate_project_development_suggestions(mock_stats, 85.5)

    print("发展建议:")
    for i, suggestion in enumerate(suggestions[:3], 1):
        print(f"{i}. {suggestion}")

def demo_batch_comparison():
    """演示批量用户对比分析"""
    print("\n=== 📊 批量用户对比分析演示 ===")

    analyzer = LLMEnhancedAnalyzer(
        openrouter_key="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"
    )

    # 多个用户对比
    users = ["octocat", "github"]
    user_analyses = {}

    print(f"开始分析 {len(users)} 个用户...")

    for username in users:
        print(f"\n分析用户: {username}")
        try:
            analysis = analyzer.analyze_user(username)
            if analysis:
                user_analyses[username] = analysis
                print(f"✅ {username} 分析完成")
            else:
                print(f"❌ {username} 分析失败")
        except Exception as e:
            print(f"❌ {username} 出错: {e}")

    if len(user_analyses) >= 2:
        print(f"\n生成AI增强排行榜...")
        ranking_report = analyzer.generate_ranking_report(user_analyses)

        # 保存排行榜
        with open("llm_enhanced_ranking.md", 'w', encoding='utf-8') as f:
            f.write("# 🤖 AI增强版排行榜\n\n")
            f.write(ranking_report)

        print("✅ AI增强排行榜已保存: llm_enhanced_ranking.md")

        # 显示对比摘要
        print(f"\n📊 用户对比摘要:")
        for username, analysis in user_analyses.items():
            summary = analysis['summary']
            print(f"\n{username}:")
            print(f"  - 项目数量: {summary['total_repos']}")
            print(f"  - 总Stars: {summary['total_stars']:,}")
            print(f"  - 平均评分: {summary['average_score']:.1f}/100")

def show_api_usage():
    """显示API使用情况"""
    print("\n=== 💰 API使用情况说明 ===")
    print("""
当前使用的API: OpenRouter (x-ai/grok-4.1-fast:free)

API限制:
- 免费模型有使用限制
- 建议单次分析用户数不要超过3个
- 分析间隔建议保持在合理范围

成本估算:
- 当前使用免费模型，无直接成本
- 但请注意API调用频率限制

优化建议:
1. 批量分析时适当降低频率
2. 缓存分析结果避免重复调用
3. 优先分析最有价值的项目
4. 关注API使用配额
""")

def main():
    """主演示函数"""
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == 'help':
        print("""
LLM增强版GitHub分析器演示

使用方法:
    python llm_demo.py [演示类型]

演示类型:
    user        - 单个用户AI增强分析 (默认)
    repo        - 单个项目深度分析
    batch       - 批量用户对比分析
    all         - 运行所有演示
    help        - 显示帮助信息

示例:
    python llm_demo.py           # 运行用户分析演示
    python llm_demo.py repo      # 运行项目分析演示
    python llm_demo.py all       # 运行所有演示
""")
        return

    demo_type = sys.argv[1] if len(sys.argv) > 1 else 'user'

    print("🚀 开始LLM增强版GitHub分析演示")
    show_api_usage()

    if demo_type == 'user' or demo_type == 'all':
        demo_llm_analysis()

    if demo_type == 'repo' or demo_type == 'all':
        demo_single_repo_analysis()

    if demo_type == 'batch' or demo_type == 'all':
        demo_batch_comparison()

    print("\n🎉 LLM增强分析演示完成！")
    print("\n生成的文件:")
    print("- llm_enhanced_analysis_*.md - AI增强个人分析报告")
    print("- llm_enhanced_ranking.md - AI增强排行榜")

if __name__ == "__main__":
    main()