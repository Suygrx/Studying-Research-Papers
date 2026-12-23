from pathlib import Path
import re
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
sections = {
    2: ("论文精读", "研究问题|核心方法|证据与局限"),
    3: ("前置知识", "关键术语|需要补充的原理"),
    4: ("核心架构", "执行流程|状态与错误处理"),
    5: ("逐段英文讲解", "章节与段落定位|英文关键词|中文解读"),
    6: ("源码解析", "仓库与版本|入口与调用链|关键实现"),
    8: ("实验与评估", "数据集与基线|论文结果|复现实测与成本"),
    9: ("工程落地", "问数场景|接入方案|风险与验证"),
    10: ("面试知识点", "核心问题|回答与追问"),
    11: ("个人思考与练习", "我的疑问|动手练习|复盘"),
}

def create(name, paper_id):
    if not re.fullmatch(r'[\w-]+', name) or not re.fullmatch(r'\d{4}\.\d{4,5}(v\d+)?', paper_id):
        sys.exit("请使用论文简称和 arXiv 编号")
    numbers = [int(m[1]) for p in ROOT.iterdir() if p.is_dir()
               and (m := re.match(r'^(\d+)-', p.name))]
    url = f"https://arxiv.org/pdf/{paper_id}"
    with urlopen(url, timeout=60) as response:
        pdf = response.read()
    if not pdf.startswith(b"%PDF-") or b"%%EOF" not in pdf[-2048:]:
        sys.exit("下载内容不是完整 PDF，请检查编号")
    folder = ROOT / f"{max(numbers, default=0)+1:03d}-{name}"
    folder.mkdir()
    (folder / "01-论文原文.pdf").write_bytes(pdf)
    for i, (title, prompts) in sections.items():
        body = f"# {name} · {title}\n\n[论文原文](01-论文原文.pdf) · [arXiv](https://arxiv.org/abs/{paper_id})\n"
        body += "".join(f"\n## {prompt}\n\n待补充。\n" for prompt in prompts.split("|"))
        (folder / f"{i:02d}-{title}.md").write_text(body, encoding="utf-8")
    code = folder / "07-代码复现"
    code.mkdir()
    (code / ".gitkeep").touch()
    print(folder)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("用法：python new_paper.py 简称 arXiv编号")
    create(*sys.argv[1:])
