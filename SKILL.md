---
name: review-radar-ai
description: 电脑版豆包「工作」模式专属技能：把电商/外卖/门店导出的商品评论表格（CSV/XLSX/TXT）批量分类聚类，生成暗夜玻璃气泡碰撞雷达交互式 HTML 报告、痛点 TOP5 诊断、高转化详情页卖点改写与 Excel CSV 复盘表。
---

# ReviewRadarAI · 商品评论 3D 气泡碰撞雷达

本技能专为 **电脑版豆包「工作」模式** 设计，无需任何第三方 API Key，全部在本地解析用户拖入的评论文件并由豆包工作直接完成语义归因与卖点改写。

## 适用场景
- 电商（淘宝/抖店/拼多多/京东/亚马逊）导出的商品差评、竞品评论 CSV/XLSX/TXT
- 餐饮/外卖/本地生活门店的用户评价复盘
- 产品/运营从数百条零散反馈中快速提炼 **痛点 TOP5、改进清单、详情页高转化卖点改写**

## 标准执行步骤

1. **提取评论文本**
   运行提取脚本，自动识别 CSV/XLSX/TXT 中的评论列与评分列（如有），清洗空行与重复项：
   ```bash
   python scripts/extract_reviews.py --input "<用户拖入的文件或文件夹路径>" --output parsed_reviews.json
   ```
   *(若缺少 `openpyxl`，先执行 `pip install -r requirements.txt`。)*

2. **豆包工作批量聚类与深度诊断（严禁虚构）**
   - 读取 `parsed_reviews.json`，按 **每批 40–60 条** 逐批分析所有真实评论，不得捏造未在原文件中出现的评论内容或条数。
   - 汇总输出为 `analysis_result.json`（UTF-8），严格遵循以下字段结构：
     ```json
     {
       "product_name": "商品或门店名称（如 2026冬季加厚羽绒服）",
       "source_label": "抖店/淘宝真实导出（共 500 条）",
       "total_reviews": 500,
       "neg_count": 263,
       "pos_count": 237,
       "is_demo": false,
       "clusters": [
         {
           "id": "neg_1",
           "label": "物流太慢",
           "sentiment": "neg",
           "count": 84,
           "severity": "高危",
           "summary": "集中吐槽预售超期与揽收停滞超过 72 小时",
           "root_cause": "大促前置仓备货不足，详情页未明确发货时效预期",
           "action": "将详情页主图角标改为『48小时极速发出』，并切分顺丰加急仓",
           "rewrite_before": "下单后按顺序尽快发货，请耐心等待",
           "rewrite_after": "现货 48 小时极速直发，超期自动赔付无门槛运费券",
           "quotes": ["真实原声1", "真实原声2", "真实原声3"]
         }
       ]
     }
     ```
   - `clusters` 建议输出 **5 个核心差评痛点 (`sentiment: "neg"`)** 与 **3 个核心好评卖点 (`sentiment: "pos"`)**，所有 `count` 之和应尽量贴近 `total_reviews`。

3. **生成交互式碰撞雷达报告 & Excel 复盘表**
   ```bash
   python scripts/build_radar_report.py --input analysis_result.json --html 评论碰撞雷达报告.html --csv 差评复盘与卖点改写.csv
   ```
   - 如用户仅想先体验视觉效果而未提供文件，可运行 `python scripts/build_radar_report.py --demo`。

4. **交付结果给用户**
   - 返回生成的 `评论碰撞雷达报告.html`（引导用户在浏览器打开，可点击任意气泡查看真实原声与卖点改写，并可筛选/导出）与 `差评复盘与卖点改写.csv`（UTF-8-SIG，Excel 双击直开无乱码）。
   - 在回复中简明总结：总评论数、差评占比、**TOP3 退货/差评死穴**、以及 **1 条最值得立刻修改的详情页卖点**。

## 注意事项与合规边界
- 所有分析结论与数字必须严格来源于用户提供的真实评论文件，禁止凭空夸大或编造数据。
- 若用户直接从终端裸跑脚本且未传参数，脚本会礼貌提示回到电脑版豆包「工作」模式使用。
- 详情页卖点改写需避免违反广告法的极限词（如「全网第一」「绝对」「100% 有效」等）。
