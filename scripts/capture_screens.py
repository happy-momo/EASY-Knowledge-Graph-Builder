"""
文档截图脚本（Playwright chromium, 1440x900）

用法：
    # 先启动应用: streamlit run app.py --server.port 8501
    python scripts/capture_screens.py

产出 docs/images/ 下 8 张 PNG：
    welcome / schema / import / config / extraction / review / complete / graph-preview

说明：
    - 通过 ?nav_step=N 深链直达各步骤
    - 步骤页面有前置校验（如导入页需要文件），缺数据时截到的可能是引导态——
      对文档而言引导态同样有展示价值；核心页面（欢迎/Schema/完成页）总能截到内容态。
"""

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:8501"
OUT_DIR = Path(__file__).parent.parent / "docs" / "images"
VIEWPORT = {"width": 1440, "height": 900}

# (文件名, nav_step, 渲染后额外等待秒数, 截图前是否折叠侧边栏提示)
SHOTS = [
    ("welcome", 0, 4),
    ("schema", 1, 4),
    ("import", 2, 4),
    ("config", 3, 4),
    ("extraction", 4, 4),
    ("review", 5, 4),
    ("complete", 6, 5),
    ("graph-preview", 6, 7),  # 完成页图谱 iframe 渲染较慢，多等
]


def dismiss_dialog(page):
    """关闭 Streamlit 首次运行可能弹出的提示框"""
    for selector in ("button[aria-label='Close']", "button:has-text('OK')",
                     "button:has-text('Got it')"):
        try:
            btn = page.locator(selector)
            if btn.count() > 0 and btn.first.is_visible(timeout=500):
                btn.first.click()
                time.sleep(0.5)
        except Exception:
            pass


def capture(shot_name: str, nav_step: int, wait_s: float, page) -> Path:
    url = f"{BASE_URL}/?nav_step={nav_step}"
    print(f"  -> {shot_name} (step {nav_step})")
    page.goto(url, wait_until="networkidle", timeout=60000)
    time.sleep(wait_s)  # Streamlit 二次渲染 + 动画稳定
    dismiss_dialog(page)

    # graph-preview：滚动到图谱 iframe（略上移，保证 iframe 完整入画）
    if shot_name == "graph-preview":
        try:
            page.evaluate("""
                () => {
                    const main = document.querySelector('[data-testid=stMain]') || document.querySelector('section.stMain');
                    if (!main) return;
                    const iframe = main.querySelector('iframe');
                    if (iframe) {
                        // iframe 顶部对齐视口上方约 120px，留出上下文
                        main.scrollTop = iframe.getBoundingClientRect().top + main.scrollTop - 40;
                    } else {
                        main.scrollTop = main.scrollHeight;
                    }
                }
            """)
            time.sleep(3)
        except Exception:
            pass

    out = OUT_DIR / f"{shot_name}.png"
    page.screenshot(path=str(out), full_page=False)
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport=VIEWPORT, device_scale_factor=2)
        page = context.new_page()
        page.set_default_timeout(60000)

        # 先访问首页触发初始化，再依次截各步骤
        page.goto(BASE_URL, wait_until="networkidle", timeout=60000)
        time.sleep(5)

        for name, step, wait in SHOTS:
            try:
                out = capture(name, step, wait, page)
                size = out.stat().st_size
                results.append((name, out, size))
                print(f"     saved {out.name} ({size//1024}KB)")
            except Exception as e:
                print(f"     FAILED {name}: {e}")

        browser.close()

    print("\n===== 截图结果 =====")
    ok = True
    for name, out, size in results:
        status = "OK" if size > 10240 else "SUSPICIOUS(可能空白)"
        if size <= 10240:
            ok = False
        print(f"  {name}: {size//1024}KB {status}")
    sys.exit(0 if ok and len(results) == len(SHOTS) else 1)


if __name__ == "__main__":
    main()
