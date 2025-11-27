# 🚀 GitHub Analyzer

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/your-username/github-analyzer.svg)](https://github.com/your-username/github-analyzer)

A powerful GitHub user and repository analysis tool with AI enhancement. Analyze any GitHub user's public repositories, generate detailed reports with scoring, rankings, and AI-powered insights.

[**English**](./README.md) | [**中文**](./README.zh-CN.md)

## 🌟 Features

### 🔍 Core Analysis
- **Multi-dimensional Scoring**: Comprehensive repository scoring system (100-point scale)
- **User Profiling**: Detailed analysis of user technical capabilities
- **Ranking System**: Multi-user comparison and leaderboards
- **Multiple Formats**: Text reports and JSON data export

### 🤖 AI Enhancement (NEW!)
- **Intelligent Assessment**: AI-powered technical capability evaluation
- **Deep Project Analysis**: Smart technology stack and architecture analysis
- **Trend Prediction**: Project development direction forecasting
- **Personalized Suggestions**: Targeted improvement recommendations
- **Career Guidance**: Technology development path planning

### ⚡ Optimized Features
- **API Limit Management**: Smart GitHub API rate limit handling (60 → 5000/hour)
- **Batch Analysis**: Efficient large-scale user analysis
- **Error Recovery**: Automatic retry and failure recovery
- **Usage Analytics**: Detailed API usage statistics

## 📊 Scoring Criteria

Based on multiple dimensions (Total: 100 points):

### Basic Metrics (40 points)
- **Stars** (15 points): Based on star count
- **Forks** (10 points): Based on fork count
- **Activity** (15 points): Recent updates and commit frequency

### Quality Metrics (35 points)
- **Documentation** (10 points): README completeness
- **License** (8 points): Open source license presence
- **Testing** (7 points): Test coverage
- **CI/CD** (5 points): GitHub Actions configuration
- **Contributors** (5 points): Number of contributors

### Scale Metrics (15 points)
- **Project Size**: Based on repository size

### Technology Metrics (10 points)
- **Programming Languages**: Bonus for popular languages

## 🚀 Quick Start

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Get GitHub Token (Recommended)
To unlock API limits (60 → 5000/hour), get a GitHub Personal Access Token:

**Quick Method:**
1. Visit: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `public_repo`, `read:user`
4. Generate and copy token

**Setup:**
```bash
# Option 1: Environment variable
export GITHUB_TOKEN="your_token_here"

# Option 2: Configuration file
cp config_personal.py.template config_personal.py
# Edit config_personal.py with your token
```

### 3. Basic Usage

#### Traditional Analyzer
```bash
# Single user analysis
python github_analyzer.py username

# Multiple users with ranking
python github_analyzer.py user1 user2 user3 --ranking

# With GitHub Token
python github_analyzer.py username --token YOUR_GITHUB_TOKEN
```

#### AI Enhanced Analyzer (Recommended!)
```bash
# AI enhanced analysis
python llm_enhanced_analyzer.py username

# Batch AI analysis
python llm_enhanced_analyzer.py user1 user2 user3 --ranking
```

#### Optimized Analyzer (Smart API Management)
```bash
# Smart batch analysis
python optimized_analyzer.py username

# Large scale analysis (20+ users)
python optimized_analyzer.py user1 user2 ... user20 --batch-size 3
```

### 4. Advanced Options

```bash
# Custom output filename
python github_analyzer.py username --output my_report

# Export JSON format
python github_analyzer.py username --format json

# Use different LLM model
python llm_enhanced_analyzer.py username --model "x-ai/grok-4.1-fast:free"

# Combined usage
python github_analyzer.py user1 user2 user3 --token YOUR_TOKEN --ranking --format json --output analysis
```

## 📋 Output Files

### Personal Analysis Report
- Filename: `github_analysis_{username}.md`
- Content: User info, project statistics, quality analysis, improvement suggestions

### Ranking Report
- Filename: `github_ranking.md`
- Content: Multi-user comparison, grade evaluation, statistics

### JSON Data
- Filename: `github_analysis.json`
- Content: Structured analysis data for further processing

### AI Enhanced Reports
- Filename: `llm_enhanced_analysis_{username}.md`
- Content: Traditional analysis + AI insights, trend predictions, career guidance

## 📈 Grade Levels

- **🥇 S Grade (90-100)**: Exceptional quality, major community influence
- **🥈 A Grade (80-89)**: Excellent quality, good development practices
- **🥉 B Grade (70-79)**: Good quality, solid technical depth
- **📈 C Grade (60-69)**: Average quality, room for improvement
- **📉 D Grade (0-59)**: Needs significant improvement

## 🏆 Performance Comparison

| Feature | Anonymous | Authenticated (with Token) | Improvement |
|---------|-----------|---------------------------|-------------|
| API Limit | 60/hour | 5000/hour | **83x** ⬆️ |
| Users Analyzed | 1-2 | 50+ | **25x** ⬆️ |
| Wait Time | Required | Minimal | **Drastically Reduced** ⬇️ |
| Report Detail | Basic | AI Enhanced | **Qualitative Leap** ⬆️ |

## 🔧 Technical Stack

- **Python 3.7+**: Main programming language
- **requests**: HTTP request library
- **GitHub API v3**: Data source
- **OpenAI API**: LLM enhancement
- **OpenRouter**: Large model API access

## 📊 Analysis Metrics

### Project Level
- Stars, Forks, Watchers count
- Issues and Pull Requests activity
- Code commit frequency and contributor count
- Documentation completeness (README, license)
- Test coverage and CI/CD configuration
- Project size and programming languages

### User Level
- Project quantity and diversity
- Total stars and average scores
- Technology stack distribution
- Community activity
- Project maintenance status

## 💡 Usage Recommendations

### Individual Use
1. **Configure Token**: Immediately get GitHub Token for enhanced experience
2. **Regular Analysis**: Monthly analysis to track progress
3. **Comparative Learning**: Compare with high-scoring users
4. **AI Suggestions**: Follow AI-powered improvement recommendations

### Team Management
1. **Batch Analysis**: Use optimized version for team member analysis
2. **Leaderboards**: Generate team technical capability rankings
3. **Training Planning**: Develop training based on analysis results
4. **Project Optimization**: Improve overall team project quality

## ⚠️ Important Notes

- Analysis based only on public repository information
- API calls subject to GitHub limits, Token recommended
- Analysis time depends on user project count and API limits
- Scoring algorithm may adjust based on community standards

## 🎯 Improvement Directions

Based on analysis reports, focus on:
1. Complete project documentation
2. Add appropriate open source licenses
3. Increase test coverage
4. Configure automated CI/CD
5. Regular maintenance and updates
6. Active community participation

## 🔐 Security Notes

1. **Token Safety**: Never share your GitHub Token
2. **Permission Control**: Only necessary permissions
3. **Regular Updates**: Update Token periodically
4. **Environment Variables**: Prefer env vars for storage

## 📞 Support

- 📖 **Documentation**: Check project `.md` files
- 🔧 **Troubleshooting**: Run `python verify_token.py YOUR_TOKEN`
- 💬 **Issues**: Submit GitHub issues
- 📧 **Contact**: Create GitHub issue for support

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- GitHub for providing the excellent API
- OpenRouter for LLM model access
- The open source community for inspiration

---

**⭐ Star this repo if you find it helpful!**

**🚀 Get Started Now:**
```bash
# Configure your token and start analyzing!
python optimized_analyzer.py your_github_username
```

**Enjoy unlimited AI-enhanced GitHub analysis!** 🎉✨