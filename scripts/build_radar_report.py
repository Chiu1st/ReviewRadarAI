"""Build self-contained interactive ReviewRadarAI HTML report & UTF-8-SIG Excel CSV."""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "radar_template.html"

DOUBAO_HINT = """
====================================================================
  ReviewRadarAI · 电脑版豆包「工作」模式专属技能
--------------------------------------------------------------------
  未检测到由豆包工作生成的 analysis_result.json 分析文件。
  请打开电脑版豆包 -> 切换顶部「工作」模式 -> 拖入评论表格调用本技能。
  （如需先预览气泡碰撞雷达示例效果，可追加 --demo 参数。）
====================================================================
""".strip()


def make_demo_data() -> dict:
    clusters = [
        {
            "id": "neg_1",
            "label": "物流太慢",
            "short": "物流慢",
            "sentiment": "neg",
            "count": 84,
            "severity": "高危",
            "summary": "高频集中吐槽预售超期、下单后超过 72 小时无揽收更新",
            "root_cause": "大促主推 SKU 区域仓备货失衡，详情页未写清发货时效预期",
            "action": "热门色号切分南北双仓；主图角标明确『48h 发出』并配置超期自动发券",
            "rewrite_before": "下单后按付款顺序尽快安排发货，请您耐心等待。",
            "rewrite_after": "现货 48 小时极速直发，若超时未揽收自动赔付无门槛运费券。",
            "quotes": [
                "拍了四天了还在显示待揽收，问客服只会发默认话术，差点直接退货。",
                "急着降温穿结果卡在中转站三天不动，物流体验真的很拉垮。",
                "详情页写现货结果等了一周才发出，朋友别家买的早就穿上了。",
            ],
        },
        {
            "id": "neg_2",
            "label": "包装破损",
            "short": "包装破损",
            "sentiment": "neg",
            "count": 61,
            "severity": "高危",
            "summary": "外袋偏薄易刮破，礼盒送人场景反馈压扁、缺防尘袋",
            "root_cause": "沿用单层薄快递袋发货，未区分自用装与送礼加固装",
            "action": "升级双层加厚气泡自封袋（单件成本仅 +0.45 元），送礼选项加硬质瓦楞盒",
            "rewrite_before": "默认普通快递袋发出，介意慎拍。",
            "rewrite_after": "升级双层加厚防潮气泡袋+独立防尘收纳袋，送人自用体面无折痕。",
            "quotes": [
                "收到快递袋都烂了一个大口子，幸好里面没弄脏，送人根本拿不出手。",
                "盒子四个角全压瘪了，包装太敷衍，感觉不值这个价位。",
                "连个防尘袋都没有直接塞进塑料袋，开箱瞬间好感减半。",
            ],
        },
        {
            "id": "neg_3",
            "label": "色差严重",
            "short": "色差大",
            "sentiment": "neg",
            "count": 49,
            "severity": "中危",
            "summary": "燕麦白与雾霾蓝在室内自然光下偏暗，与精修棚拍图存在落差",
            "root_cause": "首图强冷光提亮过度，缺少手机原相机自然光实拍对比页",
            "action": "详情页第 2 屏插入『阳光/室内/阴天』三场景手机原相机实拍图",
            "rewrite_before": "因灯光显示器不同可能存在轻微色差，请以实物为准。",
            "rewrite_after": "附手机原相机室内外自然光实拍对比图，色感所见即所得更安心。",
            "quotes": [
                "冲着图里奶油白买的，实物偏灰暗，滤镜开得实在有点狠。",
                "雾霾蓝拿到手像深牛仔蓝，虽然也能穿但和直播间差挺多。",
                "颜色没有主图那么清透，建议把原相机无滤镜图放前面。",
            ],
        },
        {
            "id": "neg_4",
            "label": "客服敷衍",
            "short": "客服敷衍",
            "sentiment": "neg",
            "count": 38,
            "severity": "中危",
            "summary": "夜间咨询响应慢，尺码推荐与退换流程过度依赖机器人复制粘贴",
            "root_cause": "晚高峰 20:00–23:00 人工排班不足，缺少身高体重快捷核对卡",
            "action": "上线 3 秒交互尺码对照卡，夜间排班补齐并赋予售后 10 元内即时安抚权限",
            "rewrite_before": "如有尺码问题欢迎联系在线客服咨询。",
            "rewrite_after": "提供身高体重实测对照表，支持 7 天无理由免费换码 + 运费险兜底。",
            "quotes": [
                "问 168 穿 M 还是 L，隔了半小时回我一句『亲看尺码表哦』。",
                "换货等客服回复等得火大，全是机器人来回绕圈。",
                "售后态度冷冰冰的，本来换个码就行，气得直接退了。",
            ],
        },
        {
            "id": "neg_5",
            "label": "细节线头",
            "short": "线头做工",
            "sentiment": "neg",
            "count": 31,
            "severity": "关注",
            "summary": "袖口与口袋内侧偶发多余线头，拉链初拉略紧需磨合",
            "root_cause": "代工厂末道剪线抽检比例偏低（仅 10%）",
            "action": "要求工厂将剪线与拉链顺滑度纳入 100% 出货全检项，换用顺滑双开拉链",
            "rewrite_before": "大货生产偶有轻微线头属正常现象。",
            "rewrite_after": "出厂经 3 道手工修线与拉链顺滑全检，细节走线工整耐穿。",
            "quotes": [
                "版型挺好看，就是口袋里翻出好几根长线头，自己剪了十分钟。",
                "拉链最下面拉起来有点卡顿，希望品控再严一点。",
                "整体满意，扣一星给袖口的小线头和略糙的包边。",
            ],
        },
        {
            "id": "pos_1",
            "label": "质感超好",
            "short": "质感超好",
            "sentiment": "pos",
            "count": 112,
            "severity": "王牌",
            "summary": "高频夸赞面料挺括软糯、保暖轻盈、上身显高级无廉价感",
            "root_cause": "高支防风面料与蓬松度确实远超同价位竞品",
            "action": "将该核心卖点前置到主图第 1 帧与短视频前 3 秒特写（放大拍面料纹理）",
            "rewrite_before": "优质精选保暖面料，穿着舒适。",
            "rewrite_after": "112 位买家实评点赞：上身轻盈不压肩，高密防风面料自带千元挺括感。",
            "quotes": [
                "摸起来软乎乎的还很挺括，穿去公司同事问是不是专柜八九百买的！",
                "非常轻但零下几度完全抗风，面料质感超出预期太多。",
                "不愧是回购款，洗完也没塌陷，质感吊打之前买的两百多的。",
            ],
        },
        {
            "id": "pos_2",
            "label": "性价比高",
            "short": "性价比高",
            "sentiment": "pos",
            "count": 78,
            "severity": "优势",
            "summary": "普遍认为两百元档做出五六百元体感，复购意愿与送家人比例高",
            "root_cause": "直供工厂定价策略精准切中实用主义消费带",
            "action": "推出『2 件家庭立减券』，把单件高性价比转化为连带复购",
            "rewrite_before": "性价比超高，物美价廉。",
            "rewrite_after": "同级材质不到专柜零头价，老客高频给家人二次回购的闭眼入单品。",
            "quotes": [
                "这个价格能买到这种版型和充绒量，简直闭眼冲！",
                "自己买了一件黑色，太划算了又给对象加购了一件藏青。",
                "性价比绝了，双十二最值的一单没有之一。",
            ],
        },
        {
            "id": "pos_3",
            "label": "版型显瘦",
            "short": "版型显瘦",
            "sentiment": "pos",
            "count": 47,
            "severity": "优势",
            "summary": "微廓落肩剪裁不显臃肿，小个子与微胖身材实测反馈极佳",
            "root_cause": "立体收腰微 A 版型避开了传统冬季外套的『米其林』痛点",
            "action": "详情页增加 155cm–175cm 素人不同身材试穿九宫格",
            "rewrite_before": "百搭时尚宽松版型，不挑身材。",
            "rewrite_after": "专研立体微廓显瘦剪裁，告别冬季臃肿，155–175cm 多身材实穿藏肉。",
            "quotes": [
                "小个子 158 穿完全不压身高，拉上拉链居然还显瘦！",
                "肩线做得很绝，宽肩星人终于找到不显壮的冬装了。",
                "配色耐看版型利落，随便搭条牛仔裤就很好看。",
            ],
        },
    ]
    neg_cnt = sum(c["count"] for c in clusters if c["sentiment"] == "neg")
    pos_cnt = sum(c["count"] for c in clusters if c["sentiment"] == "pos")
    return {
        "product_name": "2026 冬季防风轻羽绒外套",
        "source_label": "抖店 + 淘宝真实评论导出 · 500 条",
        "total_reviews": neg_cnt + pos_cnt,
        "neg_count": neg_cnt,
        "pos_count": pos_cnt,
        "is_demo": True,
        "clusters": clusters,
    }


def write_csv(data: dict, csv_path: Path):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["类型", "聚类标签", "提及条数", "占比", "优先级", "核心总结", "根因分析", "可执行改进动作", "详情页原话术", "详情页高转化改写", "代表性用户原声"])
        tot = max(1, int(data.get("total_reviews", 1)))
        for c in data.get("clusters", []):
            typ = "差评痛点" if c.get("sentiment") == "neg" else "好评卖点"
            cnt = int(c.get("count", 0))
            w.writerow([
                typ,
                c.get("label", ""),
                cnt,
                f"{cnt / tot * 100:.1f}%",
                c.get("severity", ""),
                c.get("summary", ""),
                c.get("root_cause", ""),
                c.get("action", ""),
                c.get("rewrite_before", ""),
                c.get("rewrite_after", ""),
                " | ".join(c.get("quotes", [])),
            ])


def main():
    parser = argparse.ArgumentParser(description="Build ReviewRadarAI interactive HTML & CSV.")
    parser.add_argument("--input", "-i", help="Path to analysis_result.json from Doubao Work.")
    parser.add_argument("--demo", action="store_true", help="Generate realistic 500-review demo report.")
    parser.add_argument("--html", default="评论碰撞雷达报告.html", help="Output HTML path.")
    parser.add_argument("--csv", default="差评复盘与卖点改写.csv", help="Output CSV path.")
    args = parser.parse_args()

    if args.demo:
        data = make_demo_data()
    elif args.input and Path(args.input).exists():
        data = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
        data["is_demo"] = False
    else:
        print(DOUBAO_HINT)
        sys.exit(1)

    tpl = TEMPLATE.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False)
    html_out = tpl.replace("__RADAR_DATA_JSON__", payload)

    hp = Path(args.html)
    hp.parent.mkdir(parents=True, exist_ok=True)
    hp.write_text(html_out, encoding="utf-8")

    cp = Path(args.csv)
    write_csv(data, cp)

    print(f"RADAR_OK: total={data['total_reviews']} | neg={data['neg_count']} | pos={data['pos_count']} | clusters={len(data['clusters'])}")
    print(f"  HTML -> {hp.resolve()}")
    print(f"  CSV  -> {cp.resolve()}")


if __name__ == "__main__":
    main()
