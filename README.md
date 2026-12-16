# ReviewRadarAI · 商品评论 3D 气泡碰撞雷达

把电商 / 外卖 / 门店导出的几百条评论表格（`CSV` / `XLSX` / `TXT`）拖给 **电脑版豆包「工作」模式**，3 秒生成：

- **暗夜物理气泡碰撞雷达（交互 HTML）**：吐槽越多的差评气泡越撞越大并亮红报警，好评自动聚成绿色能量球，支持点击查看真实原声、痛点根因与改进建议。
- **详情页高转化卖点改写**：针对每一条高频差评，自动给出 `原话术 → 改写后话术` 对照。
- **Excel 复盘改进表（`差评复盘与卖点改写.csv`）**：UTF-8-SIG 编码，Excel 双击直开无乱码，直接发给老板/运营团队开会。

## 安装方式（仅需 3 步）

1. 打开 **电脑版豆包**客户端，点击顶部切换到 **「工作」** 模式。
2. 发送以下指令：
   ```text
   帮我安装GitHub上的https://github.com/Chiu1st/ReviewRadarAI技能
   ```
3. 等待自动安装完成后，把导出的评论 CSV/XLSX/TXT 表格拖进对话框，说一句「帮我分析这些评论」即可。

> 全程依赖电脑版豆包「工作」模式本地解析与分析，**完全免费、开箱即用、无需配置任何 API Key**。

## 支持格式

- `.csv`（自动兼容 UTF-8 / UTF-8-SIG / GB18030 / GBK）
- `.xlsx`（需 `openpyxl`）
- `.txt`（按行读取评论）

## 目录结构

```text
ReviewRadarAI/
├── SKILL.md                      # 豆包工作技能执行说明
├── requirements.txt              # Python 依赖（仅 openpyxl）
├── scripts/
│   ├── extract_reviews.py        # 评论表格提取与清洗
│   └── build_radar_report.py     # 生成交互雷达 HTML 与 Excel CSV
└── templates/
    └── radar_template.html       # 物理碰撞气泡雷达前端模板（零外部依赖）
```

## License

MIT
