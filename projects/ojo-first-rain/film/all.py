"""Renders the whole film for the farm: film.py for every shot, splash.py --film for the splash. Same options for both."""
import subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__)); r=0
for c in (['film.py'],['splash.py','--film','--frames','101-201'],['film.py','--take','A','--frames','101-109'],['film.py','--take','E','--frames','343-355']): r|=subprocess.run([sys.executable,'-u',os.path.join(H,c[0])]+c[1:]+sys.argv[1:]).returncode
sys.exit(r)
