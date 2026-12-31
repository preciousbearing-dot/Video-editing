"""Renders the whole film for the farm: every take, plus the few extra frames where two takes melt together."""
import subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__)); r=0
for c in (['film.py'],['film.py','--take','A','--frames','101-108'],['film.py','--take','E','--frames','343-355'],['film.py','--take','S','--frames','420-432']): r|=subprocess.run([sys.executable,'-u',os.path.join(H,c[0])]+c[1:]+sys.argv[1:]).returncode
sys.exit(r)
