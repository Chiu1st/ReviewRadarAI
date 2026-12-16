"""Extract & clean customer reviews from CSV / XLSX / TXT files for Doubao Work."""
import argparse
import csv
import json
import sys
from pathlib import Path

SUPPORTED = {".csv", ".xlsx", ".txt"}
TEXT_KEYS = ("评论", "评价", "内容", "正文", "review", "comment", "content", "text", "反馈", "body")
SCORE_KEYS = ("评分", "星级", "打分", "score", "rating", "star")

DOUBAO_HINT = """
====================================================================
  ReviewRadarAI · 电脑版豆包「工作」模式专属技能
--------------------------------------------------------------------
  本技能依赖电脑版豆包「工作」模式自动聚类归因与改写卖点（免 API Key）。
  请打开电脑版豆包 -> 切换顶部「工作」模式 -> 发送：
  帮我安装GitHub上的https://github.com/Chiu1st/ReviewRadarAI技能
  然后直接拖入您的评论表格（CSV / XLSX / TXT）即可自动生成雷达报告。
====================================================================
""".strip()


def pick_col(headers, keywords):
    low = [str(h or "").strip().lower() for h in headers]
    for kw in keywords:
        for i, h in enumerate(low):
            if kw in h:
                return i
    return -1


def read_csv_file(path: Path):
    raw_text = None
    for enc in ("utf-8-sig", "utf-8", "gb18030", "gbk"):
        try:
            raw_text = path.read_text(encoding=enc)
            break
        except Exception:
            continue
    if raw_text is None:
        return []
    rows = list(csv.reader(raw_text.splitlines()))
    rows = [r for r in rows if any(str(c).strip() for c in r)]
    if not rows:
        return []
    headers = rows[0]
    ti = pick_col(headers, TEXT_KEYS)
    si = pick_col(headers, SCORE_KEYS)
    start = 1 if (ti >= 0 or si >= 0) else 0
    if ti < 0:
        # Fallback: longest average text column
        sample = rows[start : start + 30]
        ti = max(range(len(headers)), key=lambda c: sum(len(str(r[c])) if c < len(r) else 0 for r in sample))
    out = []
    for r in rows[start:]:
        if ti >= len(r):
            continue
        txt = str(r[ti]).strip().replace("\n", " ")
        if len(txt) < 2:
            continue
        sc = str(r[si]).strip() if (0 <= si < len(r)) else ""
        out.append({"text": txt[:400], "score": sc})
    return out


def read_xlsx_file(path: Path):
    try:
        import openpyxl
    except ImportError:
        print("[错误] 读取 .xlsx 需要安装 openpyxl：pip install openpyxl")
        return []
    wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    ws = wb.active
    rows = [list(r) for r in ws.iter_rows(values_only=True) if any(c is not None and str(c).strip() for c in r)]
    wb.close()
    if not rows:
        return []
    headers = rows[0]
    ti = pick_col(headers, TEXT_KEYS)
    si = pick_col(headers, SCORE_KEYS)
    start = 1 if (ti >= 0 or si >= 0) else 0
    if ti < 0:
        sample = rows[start : start + 30]
        ti = max(range(len(headers)), key=lambda c: sum(len(str(r[c] or "")) if c < len(r) else 0 for r in sample))
    out = []
    for r in rows[start:]:
        if ti >= len(r):
            continue
        txt = str(r[ti] or "").strip().replace("\n", " ")
        if len(txt) < 2:
            continue
        sc = str(r[si] or "").strip() if (0 <= si < len(r)) else ""
        out.append({"text": txt[:400], "score": sc})
    return out


def read_txt_file(path: Path):
    for enc in ("utf-8-sig", "utf-8", "gb18030", "gbk"):
        try:
            lines = path.read_text(encoding=enc).splitlines()
            return [{"text": ln.strip()[:400], "score": ""} for ln in lines if len(ln.strip()) >= 2]
        except Exception:
            continue
    return []


def main():
    parser = argparse.ArgumentParser(description="Extract reviews from CSV/XLSX/TXT.")
    parser.add_argument("--input", "-i", help="Path to review file or folder.")
    parser.add_argument("--output", "-o", default="parsed_reviews.json", help="Output JSON path.")
    parser.add_argument("--limit", type=int, default=1500, help="Max reviews to extract.")
    args = parser.parse_args()

    if not args.input:
        print(DOUBAO_HINT)
        sys.exit(1)

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"[错误] 路径不存在: {in_path}")
        sys.exit(1)

    files = [in_path] if in_path.is_file() else sorted(
        p for p in in_path.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED
    )
    if not files:
        print(f"[提示] 未找到支持的评论文件 ({', '.join(sorted(SUPPORTED))})")
        sys.exit(1)

    seen = set()
    items = []
    for fp in files:
        ext = fp.suffix.lower()
        rows = read_csv_file(fp) if ext == ".csv" else (read_xlsx_file(fp) if ext == ".xlsx" else read_txt_file(fp))
        for r in rows:
            key = r["text"]
            if key in seen:
                continue
            seen.add(key)
            items.append({"id": len(items) + 1, "source": fp.name, "score": r["score"], "text": key})
            if len(items) >= args.limit:
                break
        if len(items) >= args.limit:
            break

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"count": len(items), "reviews": items}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"EXTRACTED_OK: {len(items)} unique reviews -> {out_path}")


if __name__ == "__main__":
    main()
