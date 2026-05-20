# wechat_to_markdown

一个面向个人知识归档的 Python 小项目：

- 输入微信公众号文章 URL
- 抓取正文文字与图片
- 下载图片到本地
- 生成对应 Markdown 文档
- 为后续接入飞书工作流预留接口

## 当前版本能力

当前脚手架实现了第一期 MVP：

- 支持从命令行传入一个或多个文章 URL
- 抓取 HTML 页面
- 尝试解析标题、公众号名、发布时间、正文段落、正文图片
- 下载图片到本地目录
- 输出 Markdown 文件到 `output/`
- 将 Markdown 和本地图片同步为飞书新版文档

说明：微信公众号页面结构可能变化，反爬或登录限制也可能影响抓取稳定性。当前版本更适合先验证个人归档流程。

## 安装

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 用法

单篇文章：

```bash
python main.py --url "https://mp.weixin.qq.com/s/xxxxx"
```

多篇文章：

```bash
python main.py --url "https://mp.weixin.qq.com/s/aaa" --url "https://mp.weixin.qq.com/s/bbb"
```

也可以从文本文件读取：

```bash
python main.py --url-file urls.txt
```

同步单篇 Markdown 到飞书：

```bash
python sync_to_feishu.py "output/文章标题.md"
```

同步 `output/` 下所有 Markdown：

```bash
python sync_to_feishu.py
```

指定飞书文档标题：

```bash
python sync_to_feishu.py "output/文章标题.md" --title "我的 AI 知识卡片"
```

## 飞书配置

复制 `.env.example` 为 `.env`，填入飞书开放平台自建应用信息：

```env
FEISHU_APP_ID=cli_xxxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxx
FEISHU_FOLDER_TOKEN=
```

需要在飞书开放平台给自建应用开通并发布这些权限：

- `docx:document` 或新版文档创建/编辑相关权限
- `docx:document:write_only`
- `drive:drive:upload` 或素材上传相关权限

如果你希望文档创建到指定文件夹，需要把目标文件夹 token 填到 `FEISHU_FOLDER_TOKEN`。

相关文档入口：

- 飞书开放平台：https://open.feishu.cn/
- 新版文档 API：https://open.feishu.cn/document/server-docs/docs/docs/docx-v1/overview
- 上传素材 API：https://open.feishu.cn/document/server-docs/docs/drive-v1/media/upload_all

## 输出结构

```text
output/
  article-slug.md
  images/
    article-slug_01.jpg
    article-slug_02.png
```

## 下一步建议

- 增加 Playwright 兜底抓取
- 增加请求头、Cookie 配置
- 增加去重与增量同步
- 增加飞书文档去重更新，而不是每次创建新文档
- 增加 AI 摘要、标签、行动项提取，再写入飞书文档
