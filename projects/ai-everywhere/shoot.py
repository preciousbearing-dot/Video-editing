import sys,subprocess,os
from playwright.sync_api import sync_playwright
ts=[float(x) for x in sys.argv[1:]]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"]); g=b.new_page(viewport=dict(width=1080,height=1920)); g.goto("file:///home/claude/v/motion.html"); g.evaluate("document.fonts.load('80px B').then(()=>document.fonts.load('80px S'))")
    if ts:
        for i,t in enumerate(ts): g.evaluate("t=>render(t)",t); g.screenshot(path=f"q{i:02d}.png")
    else:
        FPS=60;N=int(5.2*FPS); p=subprocess.Popen(f"ffmpeg -y -v error -f image2pipe -c:v mjpeg -r {FPS} -i - -i vo.wav -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart ../out/motion-test.mp4".split(),stdin=-1)
        for i in range(N): g.evaluate("t=>render(t)",i/FPS); p.stdin.write(g.screenshot(type="jpeg",quality=95))
        p.stdin.close(); p.wait()
    b.close()
