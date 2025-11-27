#!/usr/bin/env python3
"""
LLM增强版GitHub分析器
集成大模型API进行智能分析
"""

import os
import json
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from openai import OpenAI
from github_analyzer import GitHubAnalyzer, RepositoryStats, UserStats

class LLMEnhancedAnalyzer(GitHubAnalyzer):
    """LLM增强版GitHub分析器"""

    def __init__(self, github_token: Optional[str] = None,
                 openrouter_key: Optional[str] = None):
        # 使用个人配置
        try:
            from config_personal import get_personal_config
            personal_config = get_personal_config()

            # 优先使用传入的参数，其次使用个人配置
            github_token = github_token or personal_config.get('github_token')
            openrouter_key = openrouter_key or personal_config.get('openrouter_key', '')

            # 模型配置
            self.default_model = personal_config.get('default_model', 'x-ai/grok-4.1-fast:free')
            self.reasoning_model = personal_config.get('reasoning_model', 'x-ai/grok-4.1-fast:free')

        except ImportError:
            # 如果没有个人配置文件，使用默认配置
            github_token = github_token
            openrouter_key = openrouter_key or ''
            self.default_model = 'x-ai/grok-4.1-fast:free'
            self.reasoning_model = 'x-ai/grok-4.1-fast:free'

        super().__init__(github_token)

        # 初始化OpenRouter客户端
        self.llm_client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=openrouter_key
        )

    def llm_analyze(self, prompt: str, use_reasoning: bool = False,
                   model: Optional[str] = None) -> str:
        """调用LLM进行分析"""
        try:
            messages = [{"role": "user", "content": prompt}]

            if use_reasoning:
                response = self.llm_client.chat.completions.create(
                    model=model or self.reasoning_model,
                    messages=messages,
                    extra_body={"reasoning": {"enabled": True}}
                )
                # 提取推理详情
                assistant_msg = response.choices[0].message
                if hasattr(assistant_msg, 'reasoning_details'):
                    return f"分析结果: {assistant_msg.content}\n\n推理过程: {assistant_msg.reasoning_details}"
                return assistant_msg.content
            else:
                response = self.llm_client.chat.completions.create(
                    model=model or self.default_model,
                    messages=messages,
                    temperature=0.3,  # 较低的temperature以获得更一致的结果
                    max_tokens=2000
                )
                return response.choices[0].message.content

        except Exception as e:
            print(f"LLM分析出错: {e}")
            return f"LLM分析失败: {str(e)}"

    def analyze_project_technology_stack(self, repo_data: Dict) -> Dict:
        """使用LLM分析项目技术栈"""
        repo_name = repo_data['name']
        language = repo_data.get('language', 'Unknown')
        description = repo_data.get('description', '')
        topics = repo_data.get('topics', [])

        prompt = f"""
        请分析以下GitHub项目的技术栈和架构特点：

        项目名称: {repo_name}
        主要语言: {language}
        项目描述: {description}
        主题标签: {', '.join(topics)}

        请提供详细的分析，包括：
1. 主要技术栈（前端、后端、数据库、工具等）
2. 项目架构类型（如MVC、微服务、单体应用等）
3. 开发工具和框架
4. 部署和运维技术
5. 项目的创新点和特色

        请以结构化的方式输出，便于程序解析。
        """

        analysis = self.llm_analyze(prompt)
        return {
            'repo_name': repo_name,
            'technology_analysis': analysis,
            'timestamp': datetime.now().isoformat()
        }

    def analyze_code_quality_and_maintainability(self, repo_stats: RepositoryStats) -> Dict:
        """分析代码质量和可维护性"""
        prompt = f"""
        基于以下GitHub项目统计信息，分析项目的代码质量和可维护性：

        项目统计：
        - Stars: {repo_stats.stars}
        - Forks: {repo_stats.forks}
        - Issues: {repo_stats.issues}
        - 贡献者数量: {repo_stats.contributor_count}
        - 提交次数: {repo_stats.commit_count}
        - 项目大小: {repo_stats.size_kb}KB
        - 最近更新: {repo_stats.updated_at}
        - 编程语言: {repo_stats.language}

        项目质量指标：
        - 有README文档: {'是' if repo_stats.has_readme else '否'}
        - 有许可证: {'是' if repo_stats.has_license else '否'}
        - 有测试: {'是' if repo_stats.has_tests else '否'}
        - 有CI/CD: {'是' if repo_stats.has_actions else '否'}

        请分析：
1. 代码质量水平（优秀/良好/一般/需改进）
2. 项目维护状况
3. 社区活跃度
4. 潜在问题和风险
5. 改进建议

        给出1-100的质量评分，并解释评分依据。
        """

        analysis = self.llm_analyze(prompt, use_reasoning=True)
        return {
            'quality_analysis': analysis,
            'quality_score': self._extract_quality_score(analysis),
            'timestamp': datetime.now().isoformat()
        }

    def generate_project_development_suggestions(self, repo_stats: RepositoryStats,
                                               current_score: float) -> List[str]:
        """生成项目发展建议"""
        prompt = f"""
        请为以下GitHub项目提供具体的发展建议：

        项目信息：
        - 名称: {repo_stats.name}
        - 当前评分: {current_score:.1f}/100
        - Stars: {repo_stats.stars}
        - Forks: {repo_stats.forks}
        - 语言: {repo_stats.language}
        - 贡献者: {repo_stats.contributor_count}

        项目现状：
        - 文档完整: {'是' if repo_stats.has_readme else '否'}
        - 许可证规范: {'是' if repo_stats.has_license else '否'}
        - 测试覆盖: {'是' if repo_stats.has_tests else '否'}
        - CI/CD集成: {'是' if repo_stats.has_actions else '否'}

        请提供：
1. 短期改进建议（1-3个月）
2. 中期发展规划（3-6个月）
3. 长期战略目标（6-12个月）
4. 具体的实施步骤
5. 预期的效果和影响

        建议要具体、可执行，适合项目当前的发展阶段。
        """

        suggestions = self.llm_analyze(prompt)
        return self._parse_suggestions(suggestions)

    def analyze_user_technical_level(self, user_analysis: Dict) -> Dict:
        """分析用户技术水平和发展潜力"""
        user_info = user_analysis['user_info']
        summary = user_analysis['summary']
        top_repos = sorted(user_analysis['repositories'],
                          key=lambda x: x['score'], reverse=True)[:5]

        # 构建项目信息摘要
        repos_summary = []
        for repo in top_repos:
            stats = repo['stats']
            repos_summary.append(f"""
            {stats.name}: {repo['score']:.1f}分
            - Stars: {stats.stars}, Forks: {stats.forks}
            - 语言: {stats.language}
            - 更新: {stats.updated_at[:10]}
            """)

        prompt = f"""
        请分析以下GitHub开发者的技术水平和发展潜力：

        基本信息：
        - 用户名: {user_info['login']}
        - 注册时间: {user_info.get('created_at', 'N/A')[:10]}
        - 个人简介: {user_info.get('bio', '暂无')}
        - 关注者: {user_info['followers']:,}
        - 项目数量: {summary['total_repos']}
        - 总Stars: {summary['total_stars']:,}
        - 平均评分: {summary['average_score']:.1f}/100

        主要项目：
        {chr(10).join(repos_summary)}

        技术栈：
        {', '.join([f"{lang}({count})" for lang, count in summary['top_languages']])}

        请提供：
1. 技术水平评估（初级/中级/高级/专家级）
2. 主要技术领域和专长
3. 代码质量和工程能力
4. 开源贡献和社区影响力
5. 发展潜力和建议方向
6. 适合的职位类型和发展路径

        给出综合的技术能力评分（1-100），并详细解释。
        """

        analysis = self.llm_analyze(prompt, use_reasoning=True)
        return {
            'technical_analysis': analysis,
            'technical_level': self._extract_technical_level(analysis),
            'potential_score': self._extract_potential_score(analysis),
            'timestamp': datetime.now().isoformat()
        }

    def predict_project_trends(self, repo_stats: RepositoryStats,
                             historical_data: Optional[List[Dict]] = None) -> Dict:
        """预测项目发展趋势"""
        prompt = f"""
        基于以下GitHub项目的数据，预测其未来发展趋势：

        当前状态：
        - 项目名称: {repo_stats.name}
        - Stars: {repo_stats.stars}
        - Forks: {repo_stats.forks}
        - 最近更新: {repo_stats.updated_at[:10]}
        - 提交频率: {repo_stats.commit_count}次提交
        - 贡献者数量: {repo_stats.contributor_count}
        - 编程语言: {repo_stats.language}

        项目质量：
        - 文档完整性: {'良好' if repo_stats.has_readme else '缺失'}
        - 许可证规范: {'规范' if repo_stats.has_license else '缺失'}
        - 测试覆盖: {'有测试' if repo_stats.has_tests else '无测试'}
        - CI/CD: {'已配置' if repo_stats.has_actions else '未配置'}

        请预测：
1. 未来3个月的发展趋势
2. 未来6个月可能达到的关键指标
3. 项目的生命周期阶段
4. 潜在的增长机会
5. 可能面临的风险和挑战
6. 建议的发展策略

        给出具体的数值预测（如stars增长数量）和时间节点。
        """

        trends = self.llm_analyze(prompt, use_reasoning=True)
        return {
            'trend_prediction': trends,
            'predicted_stars_3m': self._extract_predicted_stars(trends, 3),
            'predicted_stars_6m': self._extract_predicted_stars(trends, 6),
            'confidence_level': self._extract_confidence(trends),
            'timestamp': datetime.now().isoformat()
        }

    def analyze_project_community_health(self, repo_stats: RepositoryStats) -> Dict:
        """分析项目社区健康度"""
        prompt = f"""
        分析以下GitHub项目的社区健康度：

        项目指标：
        - 名称: {repo_stats.name}
        - Stars: {repo_stats.stars}
        - Forks: {repo_stats.forks}
        - 开放Issues: {repo_stats.issues}
        - 贡献者: {repo_stats.contributor_count}
        - 更新频率: {repo_stats.commit_count}次提交

        项目质量：
        - 文档: {'完整' if repo_stats.has_readme else '缺失'}
        - 许可证: {'有' if repo_stats.has_license else '无'}
        - 测试: {'覆盖' if repo_stats.has_tests else '缺失'}
        - CI/CD: {'自动化' if repo_stats.has_actions else '手动'}

        请评估：
1. 社区活跃度和参与度
2. 项目的受欢迎程度
3. 维护者的响应能力
4. 新贡献者的友好度
5. 社区的可持续发展能力
6. 社区健康度评分（1-100）

        识别潜在的问题并提供改进建议。
        """

        health_analysis = self.llm_analyze(prompt)
        return {
            'community_health': health_analysis,
            'health_score': self._extract_health_score(health_analysis),
            'timestamp': datetime.now().isoformat()
        }

    def generate_comprehensive_llm_report(self, user_analysis: Dict) -> str:
        """生成LLM增强的综合分析报告"""
        username = user_analysis['user_info']['login']

        print(f"正在使用LLM增强分析用户: {username}")

        # 1. 用户技术水平分析
        print("分析技术水平...")
        tech_analysis = self.analyze_user_technical_level(user_analysis)

        # 2. 最佳项目深度分析
        if user_analysis['repositories']:
            top_repo = max(user_analysis['repositories'], key=lambda x: x['score'])
            repo_stats = top_repo['stats']

            print(f"深度分析最佳项目: {repo_stats.name}")

            # 技术栈分析
            tech_stack = self.analyze_project_technology_stack({
                'name': repo_stats.name,
                'language': repo_stats.language,
                'description': f"项目评分: {top_repo['score']:.1f}/100",
                'topics': []
            })

            # 代码质量分析
            code_quality = self.analyze_code_quality_and_maintainability(repo_stats)

            # 发展建议
            suggestions = self.generate_project_development_suggestions(
                repo_stats, top_repo['score']
            )

            # 趋势预测
            trends = self.predict_project_trends(repo_stats)

            # 社区健康度
            community_health = self.analyze_project_community_health(repo_stats)
        else:
            tech_stack = code_quality = suggestions = trends = community_health = None

        # 生成增强报告
        enhanced_report = f"""
# 🤖 LLM增强版GitHub分析报告 - {username}

## 📊 传统分析结果
{self.generate_user_report(user_analysis)}

---

## 🧠 AI智能分析

### 🎯 技术水平评估
{tech_analysis.get('technical_analysis', '分析失败')}

**技术能力评分**: {tech_analysis.get('technical_level', 'N/A')}/100
**发展潜力评分**: {tech_analysis.get('potential_score', 'N/A')}/100

"""

        if tech_stack:
            enhanced_report += f"""
### 🔧 最佳项目技术深度分析

#### 项目: {repo_stats.name}

**技术栈分析**:
{tech_stack.get('technology_analysis', '分析失败')}

**代码质量评估**:
{code_quality.get('quality_analysis', '分析失败')}

**质量评分**: {code_quality.get('quality_score', 'N/A')}/100

**发展建议**:
"""
            for i, suggestion in enumerate(suggestions[:5], 1):
                enhanced_report += f"{i}. {suggestion}\n"

            enhanced_report += f"""

**趋势预测**:
{trends.get('trend_prediction', '预测失败')}

**3个月预测Stars**: +{trends.get('predicted_stars_3m', 0)}
**6个月预测Stars**: +{trends.get('predicted_stars_6m', 0)}
**预测置信度**: {trends.get('confidence_level', 'N/A')}%

**社区健康度**:
{community_health.get('community_health', '分析失败')}

**健康度评分**: {community_health.get('health_score', 'N/A')}/100

"""

        enhanced_report += f"""
---

## 🎭 AI洞察与建议

### 💡 关键发现
{self._generate_key_insights(user_analysis, tech_analysis)}

### 🚀 发展路径建议
{self._generate_career_suggestions(tech_analysis)}

### 📈 技能提升方向
{self._generate_skill_improvement_suggestions(user_analysis, tech_analysis)}

---

*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*AI模型: {self.default_model}*
"""

        return enhanced_report

    # 辅助方法
    def _extract_quality_score(self, analysis: str) -> float:
        """从分析文本中提取质量评分"""
        import re
        match = re.search(r'(\d{1,3})/100', analysis)
        return float(match.group(1)) if match else 0.0

    def _extract_technical_level(self, analysis: str) -> float:
        """提取技术水平评分"""
        import re
        match = re.search(r'(\d{1,3})/100', analysis)
        return float(match.group(1)) if match else 0.0

    def _extract_potential_score(self, analysis: str) -> float:
        """提取发展潜力评分"""
        import re
        matches = re.findall(r'(\d{1,3})/100', analysis)
        return float(matches[-1]) if matches else 0.0

    def _extract_predicted_stars(self, trends: str, months: int) -> int:
        """提取预测的stars增长数量"""
        import re
        pattern = rf'{months}个月.*?(\d+)'
        match = re.search(pattern, trends)
        return int(match.group(1)) if match else 0

    def _extract_confidence(self, trends: str) -> float:
        """提取预测置信度"""
        import re
        match = re.search(r'(\d{1,3})%', trends)
        return float(match.group(1)) if match else 0.0

    def _extract_health_score(self, health_analysis: str) -> float:
        """提取社区健康度评分"""
        import re
        match = re.search(r'(\d{1,3})/100', health_analysis)
        return float(match.group(1)) if match else 0.0

    def _parse_suggestions(self, suggestions: str) -> List[str]:
        """解析建议文本"""
        lines = suggestions.split('\n')
        parsed_suggestions = []
        for line in lines:
            line = line.strip()
            if line.startswith('-') or line.startswith('•') or line.startswith('1.'):
                parsed_suggestions.append(line.lstrip('- • 1234567890.'))
        return parsed_suggestions[:10]  # 限制数量

    def _generate_key_insights(self, user_analysis: Dict, tech_analysis: Dict) -> str:
        """生成关键洞察"""
        summary = user_analysis['summary']
        return f"""
基于AI分析，以下是关键洞察：

1. **项目质量**: 平均评分{summary['average_score']:.1f}分，{'高于' if summary['average_score'] > 70 else '低于'}行业平均水平
2. **技术多样性**: 掌握{len(summary['top_languages'])}种主要编程语言
3. **社区影响力**: 总计{summary['total_stars']}个stars，{'具有' if summary['total_stars'] > 100 else '需要提升'}一定的社区影响力
4. **发展潜力**: 根据AI评估，具有{tech_analysis.get('potential_score', 0):.0f}分的发展潜力
"""

    def _generate_career_suggestions(self, tech_analysis: Dict) -> str:
        """生成职业发展建议"""
        return """
根据技术能力分析，建议的职业发展路径：

1. **技术深化**: 继续在擅长的技术领域深耕
2. **全栈发展**: 扩展技术栈的广度和深度
3. **开源贡献**: 增加对知名开源项目的贡献
4. **社区建设**: 建立个人技术品牌和影响力
5. **知识分享**: 通过博客、演讲等方式分享经验
"""

    def _generate_skill_improvement_suggestions(self, user_analysis: Dict,
                                              tech_analysis: Dict) -> str:
        """生成技能提升建议"""
        summary = user_analysis['summary']
        languages = [lang for lang, _ in summary['top_languages']]

        return f"""
技能提升建议：

1. **巩固基础**: 加强{', '.join(languages)}等语言的深入学习
2. **学习新技术**: 关注行业前沿技术趋势
3. **项目实践**: 通过实际项目提升工程能力
4. **代码质量**: 注重代码规范性和可维护性
5. **团队协作**: 提升在团队中的协作能力

当前技术水平评分: {tech_analysis.get('technical_level', 0):.0f}/100
目标水平: 90/100
"""

# 增强版命令行接口
def main():
    """LLM增强版主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='LLM增强版GitHub分析工具')
    parser.add_argument('users', nargs='+', help='要分析的GitHub用户名')
    parser.add_argument('--token', help='GitHub API Token (可选)')
    parser.add_argument('--openrouter-key',
                       default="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",
                       help='OpenRouter API Key')
    parser.add_argument('--model', default="x-ai/grok-4.1-fast:free",
                       help='使用的LLM模型')
    parser.add_argument('--output', '-o', help='输出文件名前缀')
    parser.add_argument('--no-llm', action='store_true',
                       help='不使用LLM增强分析')
    parser.add_argument('--ranking', action='store_true',
                       help='生成排行榜')

    args = parser.parse_args()

    # 创建增强版分析器
    if args.no_llm:
        # 使用普通版本
        analyzer = GitHubAnalyzer(token=args.token)
    else:
        analyzer = LLMEnhancedAnalyzer(
            github_token=args.token,
            openrouter_key=args.openrouter_key
        )
        if args.model:
            analyzer.default_model = args.model

    # 分析用户
    user_analyses = {}

    for username in args.users:
        try:
            print(f"\n分析用户: {username}")

            # 基础分析
            analysis = analyzer.analyze_user(username)
            if analysis:
                user_analyses[username] = analysis

                if not args.no_llm and isinstance(analyzer, LLMEnhancedAnalyzer):
                    # LLM增强分析
                    print("正在进行AI增强分析...")
                    enhanced_report = analyzer.generate_comprehensive_llm_report(analysis)

                    # 保存增强报告
                    output_file = f"{args.output or 'llm_enhanced'}_{username}.md"
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(enhanced_report)

                    print(f"AI增强分析报告已保存到: {output_file}")
                else:
                    # 普通报告
                    report = analyzer.generate_user_report(analysis)
                    output_file = f"{args.output or 'analysis'}_{username}.md"
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(report)
                    print(f"分析报告已保存到: {output_file}")

        except Exception as e:
            print(f"分析用户 {username} 时出错: {e}")
            continue

    # 生成排行榜
    if args.ranking and len(user_analyses) > 1:
        ranking_report = analyzer.generate_ranking_report(user_analyses)
        ranking_file = f"{args.output or 'ranking'}.md"
        with open(ranking_file, 'w', encoding='utf-8') as f:
            f.write(ranking_report)
        print(f"排行榜已保存到: {ranking_file}")

    print("\n分析完成！")

if __name__ == '__main__':
    main()