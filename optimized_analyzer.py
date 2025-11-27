#!/usr/bin/env python3
"""
优化的GitHub分析器 - 智能管理API限制
"""

import argparse
import time
from typing import List, Dict
from api_manager import create_optimized_analyzer, APIManager, RateLimitOptimizer
from config_personal import get_personal_config, setup_github_token, check_api_limits

def analyze_single_user_optimized(username: str, analyzer, api_manager) -> Dict:
    """优化版单个用户分析"""
    print(f"\n🎯 分析用户: {username}")

    # 检查API限制
    rate_info = api_manager.check_github_rate_limit()
    if not api_manager.can_make_github_request():
        print("⚠️  GitHub API配额不足，等待重置...")
        api_manager.wait_for_github_rate_limit()

    try:
        # 执行分析
        analysis = analyzer.analyze_user(username)
        if analysis:
            print(f"✅ {username} 分析完成")
            print(f"   项目数量: {analysis['summary']['total_repos']}")
            print(f"   平均评分: {analysis['summary']['average_score']:.1f}/100")
            return analysis
        else:
            print(f"❌ {username} 分析失败")
            return None

    except Exception as e:
        print(f"❌ {username} 分析出错: {e}")
        api_manager.record_github_request(success=False)
        return None

def batch_analysis_optimized(users: List[str], analyzer, api_manager,
                           batch_size: int = 3, delay_between_batches: int = 5) -> Dict:
    """优化版批量分析"""
    print(f"\n📊 批量分析 {len(users)} 个用户")

    # 使用优化器调整批次
    optimizer = RateLimitOptimizer(api_manager)
    optimized_users = optimizer.optimize_analysis_batch(users, batch_size)

    if len(optimized_users) < len(users):
        print(f"⚠️  由于API限制，调整为分析 {len(optimized_users)} 个用户")
        print(f"   跳过的用户: {set(users) - set(optimized_users)}")

    # 估算时间
    time_estimate = optimizer.estimate_analysis_time(len(optimized_users))
    print(f"⏱️  预计分析时间: {time_estimate['estimated_time_minutes']:.1f} 分钟")
    print(f"   GitHub API调用: {time_estimate['github_api_calls']} 次")
    print(f"   LLM API调用: {time_estimate['llm_api_calls']} 次")

    results = {}
    failed_users = []

    # 分批处理
    for i in range(0, len(optimized_users), batch_size):
        batch = optimized_users[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(optimized_users) + batch_size - 1) // batch_size

        print(f"\n📦 处理第 {batch_num}/{total_batches} 批: {batch}")

        for username in batch:
            # 检查API限制
            if not api_manager.can_make_github_request():
                print("⚠️  GitHub API配额不足，等待重置...")
                api_manager.wait_for_github_rate_limit()

            # 分析用户
            analysis = analyze_single_user_optimized(username, analyzer, api_manager)
            if analysis:
                results[username] = analysis
            else:
                failed_users.append(username)

            # 短暂延迟，避免过于频繁的API调用
            time.sleep(1)

        # 批次间等待
        if i + batch_size < len(optimized_users):
            print(f"⏳ 批次间等待 {delay_between_batches} 秒...")
            time.sleep(delay_between_batches)

            # 重新检查API限制
            api_manager.check_github_rate_limit()

    # 显示最终统计
    print(f"\n📈 批量分析完成:")
    print(f"   成功: {len(results)} 个用户")
    print(f"   失败: {len(failed_users)} 个用户")

    if failed_users:
        print(f"   失败用户: {failed_users}")

    return results

def generate_enhanced_reports(results: Dict, analyzer, use_llm: bool = True):
    """生成增强版报告"""
    print("\n📝 生成分析报告...")

    for username, analysis in results.items():
        try:
            if use_llm and hasattr(analyzer, 'generate_comprehensive_llm_report'):
                # LLM增强报告
                print(f"  生成 {username} 的AI增强报告...")
                report = analyzer.generate_comprehensive_llm_report(analysis)
                filename = f"optimized_llm_analysis_{username}.md"
            else:
                # 传统报告
                print(f"  生成 {username} 的传统报告...")
                report = analyzer.generate_user_report(analysis)
                filename = f"optimized_analysis_{username}.md"

            # 保存报告
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report)

            print(f"  ✅ {filename} 已保存")

        except Exception as e:
            print(f"  ❌ 生成 {username} 报告失败: {e}")

def smart_ranking_generation(results: Dict, analyzer, api_manager):
    """智能排行榜生成"""
    if len(results) < 2:
        print("⚠️  用户数量不足，无法生成排行榜")
        return

    print("\n🏆 生成智能排行榜...")

    try:
        # 生成排行榜
        ranking_report = analyzer.generate_ranking_report(results)

        # 添加API使用统计
        api_stats = api_manager.get_usage_stats()
        enhanced_ranking = f"""# 🤖 AI增强版排行榜

{ranking_report}

---

## 📊 API使用统计

### GitHub API使用情况
- 总请求数: {api_stats['github']['total_requests']}
- 成功请求: {api_stats['github']['total_requests'] - api_stats['github']['errors']}
- 剩余配额: {api_stats['github']['remaining']}/{api_stats['github']['limit']}

### LLM API使用情况
- 总请求数: {api_stats['llm']['total_requests']}
- 成功请求: {api_stats['llm']['total_requests'] - api_stats['llm']['errors']}

### 分析效率
- 分析用户数: {len(results)}
- 平均分析时间: {api_stats['session']['elapsed_time']/len(results):.1f}秒/用户
- 请求频率: {api_stats['session']['requests_per_minute']:.1f}次/分钟

*生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}*
"""

        # 保存增强排行榜
        with open("optimized_llm_ranking.md", 'w', encoding='utf-8') as f:
            f.write(enhanced_ranking)

        print("✅ 智能排行榜已保存: optimized_llm_ranking.md")

    except Exception as e:
        print(f"❌ 生成排行榜失败: {e}")

def main():
    """优化版主函数"""
    parser = argparse.ArgumentParser(description='优化版GitHub分析器 - 智能API管理')
    parser.add_argument('users', nargs='+', help='要分析的GitHub用户名')
    parser.add_argument('--token', help='GitHub API Token (可选，建议配置)')
    parser.add_argument('--openrouter-key', help='OpenRouter API Key (可选)')
    parser.add_argument('--batch-size', type=int, default=3, help='批次大小 (默认: 3)')
    parser.add_argument('--delay', type=int, default=5, help='批次间延迟秒数 (默认: 5)')
    parser.add_argument('--no-llm', action='store_true', help='不使用LLM增强分析')
    parser.add_argument('--no-ranking', action='store_true', help='不生成排行榜')
    parser.add_argument('--check-config', action='store_true', help='检查配置并退出')

    args = parser.parse_args()

    # 检查配置
    if args.check_config:
        check_api_limits()
        return

    # 获取个人配置
    personal_config = get_personal_config()

    # 使用传入的参数或配置
    github_token = args.token or personal_config.get('github_token')
    openrouter_key = args.openrouter_key or personal_config.get('openrouter_key')

    # 创建优化版分析器
    print("🔧 初始化优化版分析器...")
    analyzer, api_manager = create_optimized_analyzer(github_token, openrouter_key)

    # 显示初始状态
    print("\n📊 初始API状态:")
    api_manager.print_usage_report()

    # 优化建议
    optimizer = RateLimitOptimizer(api_manager)
    strategy = optimizer.suggest_optimization_strategy(len(args.users))
    print(f"\n💡 优化建议:{strategy}")

    # 分析用户
    if len(args.users) == 1:
        # 单个用户分析
        analysis = analyze_single_user_optimized(args.users[0], analyzer, api_manager)
        results = {args.users[0]: analysis} if analysis else {}
    else:
        # 批量分析
        results = batch_analysis_optimized(
            args.users, analyzer, api_manager,
            batch_size=args.batch_size,
            delay_between_batches=args.delay
        )

    # 生成报告
    if results:
        generate_enhanced_reports(results, analyzer, use_llm=not args.no_llm)

        # 生成排行榜
        if not args.no_ranking and len(results) > 1:
            smart_ranking_generation(results, analyzer, api_manager)

    # 显示最终统计
    print("\n🎯 分析完成！")
    api_manager.print_usage_report()

    print(f"\n📁 生成的文件:")
    if results:
        for username in results.keys():
            if not args.no_llm and hasattr(analyzer, 'generate_comprehensive_llm_report'):
                print(f"  - optimized_llm_analysis_{username}.md")
            else:
                print(f"  - optimized_analysis_{username}.md")

        if not args.no_ranking and len(results) > 1:
            print(f"  - optimized_llm_ranking.md")

if __name__ == '__main__':
    main()