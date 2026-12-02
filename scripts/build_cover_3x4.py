"""
生成「今天吃这桌」1080x1440（3:4 竖版）高清 Cover 图
严格沿用 cover_16x9.png 暖杏奶油视觉基因，通过无头 Chrome 2x 超采样渲染并精准输出 1080x1440 RGB PNG。
"""

import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
SUB = ROOT / "submission"
LOGO = APP / "logo.png"
SCREEN = SUB / "screen_results.png"
OUT = SUB / "cover_3x4.png"

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def prepare_cropped_screen(tmp_dir: Path) -> Path:
    """从高清结果页截图中裁出居中核心展示区（三店横向对比表 + 三列配菜方案卡）"""
    shot = Image.open(SCREEN).convert("RGB")
    sw, sh = shot.size
    # 沿用原 cover_16x9 水平视野 (19%..81%)，裁掉顶部多余留白让下方配菜列表呈现更完整
    crop = shot.crop((int(sw * 0.19), 18, int(sw * 0.81), min(sh, 1052)))
    out_crop = tmp_dir / "screen_crop.png"
    crop.save(out_crop, "PNG")
    return out_crop


def build_html(logo_uri: str, screen_uri: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #FAF5EE;
    font-family: "PingFang SC", -apple-system, BlinkMacSystemFont, "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    color: #1F1D1A;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1440px;
    padding: 46px 56px 34px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    background: #FAF5EE;
  }}
  /* 沿用 cover_16x9.png 的柔和双色背景装饰光晕 */
  .blob-warm {{
    position: absolute;
    left: -210px;
    top: -210px;
    width: 760px;
    height: 760px;
    border-radius: 50%;
    background: rgba(217, 78, 40, 0.102);
    pointer-events: none;
  }}
  .blob-blue {{
    position: absolute;
    right: -240px;
    bottom: -180px;
    width: 780px;
    height: 720px;
    border-radius: 50%;
    background: rgba(22, 119, 255, 0.086);
    pointer-events: none;
  }}

  .content {{
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    height: 100%;
  }}

  /* 顶部视觉焦区（3:4 竖版中轴对称，小红书/微信信息流视觉重心最稳） */
  .hero {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }}
  .top-pill {{
    display: inline-flex;
    align-items: center;
    height: 44px;
    padding: 0 24px;
    border-radius: 999px;
    background: #FFF0EA;
    border: 2px solid #F3C5B4;
    color: #C8411D;
    font-size: 22px;
    font-weight: 600;
    letter-spacing: 1.2px;
  }}
  .title-row {{
    margin-top: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 24px;
  }}
  .brand-logo {{
    width: 102px;
    height: 102px;
    border-radius: 25px;
    object-fit: cover;
    box-shadow: 0 12px 28px rgba(217, 78, 40, 0.24);
    flex-shrink: 0;
  }}
  .main-title {{
    font-size: 92px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 3px;
    color: #1F1D1A;
  }}
  .subtitle {{
    margin-top: 16px;
    font-size: 27.5px;
    font-weight: 500;
    line-height: 1.48;
    color: #3F3A34;
    letter-spacing: 0.4px;
  }}

  /* 中段 2x2 卖点卡片矩阵 */
  .features {{
    margin-top: 24px;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px 16px;
  }}
  .feat-card {{
    background: #FFFFFF;
    border: 2px solid #EAE2D7;
    border-radius: 18px;
    padding: 15px 18px 16px;
    display: flex;
    flex-direction: column;
    gap: 9px;
    box-shadow: 0 6px 18px rgba(31, 29, 26, 0.04);
  }}
  .feat-chip {{
    display: inline-flex;
    align-items: center;
    align-self: flex-start;
    padding: 5px 14px;
    border-radius: 10px;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: 0.4px;
  }}
  .feat-desc {{
    font-size: 19.5px;
    font-weight: 400;
    line-height: 1.38;
    color: #524C45;
  }}

  /* 下段真实产品实机展示窗 */
  .showcase-wrap {{
    margin-top: 26px;
    flex: 1;
    min-height: 0;
    display: flex;
    align-items: stretch;
  }}
  .showcase-frame {{
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 24px;
    overflow: hidden;
    background: #FAF2EB;
    border: 2.5px solid #E2D8CC;
    box-shadow: 0 18px 42px rgba(31, 29, 26, 0.14);
  }}
  .showcase-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: top center;
    display: block;
  }}
  /* 底部极轻柔收口渐变，防止卡片底缘生硬切字 */
  .showcase-fade {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 76px;
    background: linear-gradient(to bottom, rgba(250, 242, 235, 0), rgba(250, 242, 235, 0.94) 82%, rgba(250, 242, 235, 1));
    pointer-events: none;
  }}

  /* 底部收口栏 */
  .footer {{
    margin-top: 24px;
    text-align: center;
    font-size: 21.5px;
    font-weight: 500;
    color: #7D756B;
    letter-spacing: 0.8px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="blob-warm"></div>
    <div class="blob-blue"></div>

    <div class="content">
      <header class="hero">
        <div class="top-pill">生活好帮手 · 吃好每顿饭</div>
        <div class="title-row">
          <img class="brand-logo" src="{logo_uri}" alt="今天吃这桌" />
          <h1 class="main-title">今天吃这桌</h1>
        </div>
        <p class="subtitle">
          自选距离与家数挑好饭馆 · 按人数配好一桌菜<br />
          支付宝口碑团购比价算差价 · 一键发群约饭通知
        </p>
      </header>

      <section class="features">
        <div class="feat-card">
          <span class="feat-chip" style="color:#D94E28; background:#FFF0EA;">01 附近真店精选</span>
          <div class="feat-desc">按距离、口碑、人均与忌口自选 1-10 家真店</div>
        </div>
        <div class="feat-card">
          <span class="feat-chip" style="color:#237A47; background:#EBF7EF;">02 按人数配好菜</span>
          <div class="feat-desc">凉菜、硬菜、时蔬与汤主食精准配比不浪费</div>
        </div>
        <div class="feat-card">
          <span class="feat-chip" style="color:#1677FF; background:#EDF5FF;">03 口碑团购比价</span>
          <div class="feat-desc">一键问阿宝查团购，贴套餐实算省多少钱</div>
        </div>
        <div class="feat-card">
          <span class="feat-chip" style="color:#8A5300; background:#FFF6E6;">04 约饭定店通知</span>
          <div class="feat-desc">一键发群定位、导日历，直达高德精准导航</div>
        </div>
      </section>

      <section class="showcase-wrap">
        <div class="showcase-frame">
          <img class="showcase-img" src="{screen_uri}" alt="今天吃这桌产品实机界面" />
          <div class="showcase-fade"></div>
        </div>
      </section>

      <footer class="footer">
        高德地图商户数据 &nbsp;×&nbsp; 支付宝口碑阿宝联动 &nbsp;×&nbsp; 手机电脑自适应打开即用
      </footer>
    </div>
  </div>
</body>
</html>
"""


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        crop_path = prepare_cropped_screen(tmp_dir)
        html_path = tmp_dir / "cover_3x4.html"
        raw_shot = tmp_dir / "cover_2x.png"

        html_path.write_text(build_html(LOGO.as_uri(), crop_path.as_uri()), encoding="utf-8")

        subprocess.run(
            [
                CHROME_BIN,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1080,1440",
                "--force-device-scale-factor=2",
                f"--screenshot={raw_shot}",
                html_path.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # 2x 超采样 (2160x2880) 经 LANCZOS 精缩回精确 1080x1440 纯 RGB PNG
        img = Image.open(raw_shot).convert("RGB").resize((1080, 1440), Image.Resampling.LANCZOS)
        img.save(OUT, "PNG", optimize=True)

    # 机械校验
    check = Image.open(OUT)
    w, h = check.size
    assert (w, h) == (1080, 1440), f"Expected 1080x1440, got {w}x{h}"
    assert check.mode == "RGB", f"Expected RGB, got {check.mode}"
    corners = [check.getpixel((0, 0)), check.getpixel((w - 1, 0)), check.getpixel((0, h - 1)), check.getpixel((w - 1, h - 1))]
    size_kb = OUT.stat().st_size / 1024
    print(f"COVER_3X4_DONE: {OUT} ({w}x{h}, {check.mode}, {size_kb:.1f} KB)")
    print(f"CORNERS: {corners}")


if __name__ == "__main__":
    main()
