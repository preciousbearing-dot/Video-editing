SEG=[(0.08,9.60),None,(9.78,12.62),(13.08,17.50),(18.0,18.72),(19.3,20.1)]; FZ=.5
def O(t):
    o=0
    for s in SEG:
        if s is None: o+=FZ;continue
        if t<=s[1]: return o+max(0,t-s[0])
        o+=s[1]-s[0]
    return o
DUR=O(99)
