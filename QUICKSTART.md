# Paper Radar 快速使用指南

## 启动服务

在终端中运行：

```bash
cd ~/paper_radar
python3 app.py
```

或使用启动脚本：

```bash
~/paper_radar/start.sh
```

## 访问网站

启动后，在浏览器中打开：

**http://localhost:5000**

## 主要功能

### 1. 浏览论文
- 首页显示所有相关论文，按相关度排序
- 每篇论文显示：标题、作者、期刊、发表日期、摘要、匹配的关键词

### 2. 筛选功能
- **搜索框**：输入关键词搜索标题、作者或期刊
- **期刊筛选**：选择特定期刊查看该刊文章
- **关键词筛选**：根据匹配的研究关键词筛选

### 3. 查看全文
- 点击论文标题或"阅读全文"按钮，跳转到 PubMed 原文页面
- 大部分论文可以直接在 PubMed 查看摘要
- 如需全文，可能需要机构订阅或付费访问

### 4. 统计信息
- **累计论文**：系统追踪到的相关论文总数
- **今日新增**：今天新发表的论文数量

### 5. 手动刷新
- 点击右上角"刷新"按钮，手动更新论文数据
- 系统每天早上 8:00 自动更新

## 自定义配置

### 修改追踪的期刊

编辑 `config.yaml`：

```yaml
journals:
  top_tier:
    - "Nature"
    - "Science"
    # 添加更多期刊...
```

### 修改研究关键词

编辑 `config.yaml`：

```yaml
keywords:
  primary:
    - "cancer immunotherapy"
    - "brain metastasis"
    # 添加您感兴趣的关键词...
```

### 修改更新时间

编辑 `config.yaml`：

```yaml
schedule:
  time: "08:00"  # 修改为您希望的时间
  timezone: "America/Los_Angeles"  # 修改为您的时区
```

## 后台运行

如果希望服务一直运行，可以使用 nohup：

```bash
cd ~/paper_radar
nohup python3 app.py > paper_radar.log 2>&1 &
```

查看日志：
```bash
tail -f ~/paper_radar/paper_radar.log
```

停止服务：
```bash
pkill -f "python3 app.py"
```

## 常见问题

### Q: 为什么没有显示论文？
A: 首次启动时，系统需要几分钟时间从 PubMed 获取数据。请耐心等待，或点击"刷新"按钮手动更新。

### Q: 如何查看更多天的论文？
A: 编辑 `app.py`，修改 `fetch_pubmed_papers(days_back=7)` 中的数字，例如改为 14 表示获取最近 14 天的论文。

### Q: 可以添加其他数据源吗？
A: 可以！系统设计支持多数据源。如需添加其他数据库（如 bioRxiv, medRxiv），请联系技术支持。

### Q: 论文链接打不开？
A: 确保您的网络可以访问 PubMed。某些全文可能需要机构订阅。

## 技术支持

如有问题，请查看：
- 日志文件：`~/paper_radar/paper_radar.log`
- 配置文件：`~/paper_radar/config.yaml`
- README：`~/paper_radar/README.md`

---

**享受您的论文追踪之旅！**
