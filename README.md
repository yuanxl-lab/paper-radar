# Paper Radar - Dr. Yuan 的论文追踪系统

自动追踪肿瘤免疫、脑转移和神经免疫领域的最新研究论文。

## 功能特点

- 📚 **多源追踪**：覆盖 Nature, Science, Cell 系列、专业期刊和临床主刊
- 🎯 **智能筛选**：根据研究关键词自动匹配相关文章
- 🌐 **Web 界面**：友好的网页界面，随时查看最新论文
- 🔍 **多维筛选**：按期刊、关键词快速筛选
- 🔗 **一键访问**：直接链接到论文原文
- 🕐 **自动更新**：每天早上自动抓取最新文献

## 快速开始

### 1. 安装依赖

```bash
cd ~/paper_radar
pip install -r requirements.txt
```

### 2. 配置邮箱（可选）

编辑 `config.yaml`，填入您的邮箱地址（如需邮件通知）：

```yaml
user:
  email: "your_email@example.com"
```

### 3. 启动服务

```bash
python app.py
```

### 4. 访问网站

在浏览器中打开：http://localhost:5000

## 使用说明

### 主界面功能

- **期刊筛选**：选择特定期刊查看该刊最新文章
- **关键词筛选**：根据匹配的研究关键词筛选
- **点击标题或"阅读全文"**：跳转到论文原文页面
- **统计面板**：查看今日新增和累计论文数量

### 自定义关键词

编辑 `config.yaml` 中的关键词列表：

```yaml
keywords:
  primary:
    - "cancer immunotherapy"
    - "brain metastasis"
    - "tumor microenvironment"
    # 添加更多关键词...
```

### 追踪期刊

目前追踪的期刊包括：

**综合期刊**
- Nature 系列（Nature, Nature Medicine, Nature Immunology 等）
- Science 系列（Science, Science Immunology 等）
- Cell 系列（Cell, Cancer Cell, Immunity 等）

**专业期刊**
- Cancer Discovery
- Cancer Research
- Journal of Experimental Medicine
- 等...

**临床期刊**
- New England Journal of Medicine (NEJM)
- The Lancet
- JAMA
- Journal of Clinical Oncology (JCO)

## 自动化运行

### macOS/Linux - 使用 crontab

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天早上 8:00 启动）
0 8 * * * cd ~/paper_radar && python app.py
```

### 后台运行

```bash
# 使用 nohup 后台运行
nohup python app.py > paper_radar.log 2>&1 &

# 停止服务
pkill -f "python app.py"
```

## 数据存储

- 论文数据保存在 `data/papers.json`
- 每日报告保存在 `reports/` 目录
- 日志文件：`paper_radar.log`

## 故障排查

### 无法访问某些期刊

某些期刊可能需要机构订阅。系统会尽可能抓取公开信息（标题、作者、摘要）。

### 抓取失败

- 检查网络连接
- 某些网站可能有反爬虫机制，系统会自动重试
- 查看日志文件了解详细错误信息

## 技术支持

如有问题，请查看日志文件或联系技术支持。

---

**版本**：1.0.0
**创建日期**：2026-02-13
**为 Dr. Yuan 定制**
