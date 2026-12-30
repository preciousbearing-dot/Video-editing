import sys,subprocess
from playwright.sync_api import sync_playwright
from tl import DUR
a,b,k,col=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
with sync_playwright() as pw:
    B=pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"]);g=B.new_page(viewport=dict(width=1080,height=1920));g.goto("file:///home/claude/v/scene_sharp.html?f="+col)
    g.evaluate('Promise.all(["900 80px T","200 80px T","900 80px F","600 80px FI"].map(f=>document.fonts.load(f)).concat([...document.images].filter(i=>i.src).map(i=>i.decode())))')
    p=subprocess.Popen(f"ffmpeg -y -v error -f image2pipe -c:v mjpeg -r 60 -i - -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p part{k}.mp4".split(),stdin=-1)
    for i in range(a,b): g.evaluate("t=>render(t)",i/60);p.stdin.write(g.screenshot(type="jpeg",quality=96))
    p.stdin.close();p.wait();B.close()
