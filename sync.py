# -*- coding: utf-8 -*-
"""
继续教育看板 → GitHub Pages 一键同步脚本
功能：读取工作目录里最新生成的看板 HTML，注入防搜索 meta，写入 index.html，
      然后自动 git add / commit / push 到 GitHub，1~3 分钟后线上生效。
用法：双击「更新看板.bat」即可（内部调用本脚本）
"""
import os
import re
import sys
import subprocess
import datetime

# 源文件：skill 每次重新生成的看板（固定路径）
SRC = r"E:\桌面\继续教育统计\2026年继续教育学习进度看板.html"
# 部署目录（本脚本所在目录）
DEPLOY = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(DEPLOY, "index.html")

# 防搜索引擎收录标签，插在 charset 声明之后
META = '<meta name="robots" content="noindex, nofollow, noarchive">'
ANCHOR = '<meta charset="UTF-8">'


def fail(msg):
    print(f"\n[失败] {msg}")
    sys.exit(1)


def step(msg):
    print(f"\n>>> {msg}")


def git(*args):
    """执行 git 命令，返回 (返回码, 合并输出)"""
    r = subprocess.run(
        ["git", *args], cwd=DEPLOY, capture_output=True, text=True,
        encoding="utf-8", errors="replace"
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    # ---------- 1. 读取并注入 ----------
    step("1/3 读取看板文件")
    if not os.path.exists(SRC):
        fail(f"找不到看板源文件：{SRC}\n请先在工作目录重新生成看板。")
    with open(SRC, encoding="utf-8") as f:
        html = f.read()

    if 'name="robots"' not in html:
        if ANCHOR not in html:
            fail("看板里找不到 <meta charset=\"UTF-8\">，无法注入防搜索标签，请联系维护者。")
        html = html.replace(ANCHOR, ANCHOR + "\n" + META, 1)

    # 从 var D = {"date":"YYYY-MM-DD" ...} 里取数据日期，用于提交说明
    m = re.search(r'var D\s*=\s*\{"date":"([^"]+)"', html)
    data_date = m.group(1) if m else "未知日期"

    with open(DST, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"    已写入 index.html（数据日期 {data_date}，{len(html)//1024} KB）")

    # ---------- 2. 提交 ----------
    step("2/3 提交到本地仓库")
    code, out = git("add", "-A")
    if code != 0:
        fail(f"git add 出错：\n{out}")

    code, out = git("diff", "--cached", "--quiet")
    if code == 0:
        print("    看板内容没有变化，不需要更新。")
        print("\n[完成] 线上已是最新版本。")
        return

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    code, out = git("commit", "-m", f"更新看板：数据日期 {data_date}（{now}）")
    if code != 0:
        fail(f"git commit 出错：\n{out}")
    print(f"    已提交：数据日期 {data_date}")

    # ---------- 3. 推送 ----------
    step("3/3 推送到 GitHub")
    code, out = git("push")
    print("    " + out.replace("\n", "\n    "))
    if code != 0:
        fail("推送失败。常见原因：\n"
             "  ① 首次使用需要登录授权 —— 如果弹出浏览器窗口请完成登录后重试\n"
             "  ② 网络不通（GitHub 国内访问偶尔波动，稍等重试即可）")
    print("\n[完成] 已推送成功，线上页面约 1~3 分钟后更新。")


if __name__ == "__main__":
    main()
