"""Renders the whole film for the farm: every take, the extra frames where two takes melt together, and the sharp lightning pass.
The ending, where the name must be crisp, is rendered at full size."""
import subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__)); r=0
B=['--scale','75','--samples','30']; F=['--scale','100','--samples','40']
for c in (['--frames','0-395']+B,['--frames','396-573']+F,['--take','A','--frames','101-108']+B,['--take','E','--frames','343-355']+B,['--take','S','--frames','420-432','--scale','100','--samples','10']): r|=subprocess.run([sys.executable,'-u',os.path.join(H,'film.py')]+c+sys.argv[1:]).returncode
sys.exit(r)
