# 图哥的小匣子

网站：https://zgfdada.github.io/personal-blog/

基于 Quartz 5.5.0，首页采用已确认的双栏布局，右侧使用 Quartz 原生关系图谱，读取真实公开文章与标签。搜索、深色模式、文章页仍由 Quartz 提供。

`content/notes/` 由私人知识库发布流程维护，请勿直接编辑。仅同步公开文章及其引用配图，不包含私人库历史。

GitHub Actions 先构建 Quartz，再运行 `python3 scripts/render_home.py <构建输出目录> --theme theme` 生成首页，最后上传并部署 Pages。首页最近文章从构建后的 `static/contentIndex.json` 自动生成；主题卡片没有内容时显示“持续整理中”。

首页样式：`theme/homepage.css`；布局：`scripts/render_home.py`；站点名称与配色：`quartz.config.yaml`。


## 首页候选版转正式
使用透明小匣子 Logo，缩小首页留白。最近更新按 Quartz 文章日期降序排列，最多显示四篇；卡片结构为封面、标题、标签。封面读取公开 Markdown 的 HTTPS `cover` 属性，不插入正文，没有封面时显示占位。构建脚本只读取 content 目录，不访问私有 Obsidian 仓库。
