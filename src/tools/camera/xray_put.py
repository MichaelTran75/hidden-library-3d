# python3 xray_put.py <xray.json> <camxray.js> [CANON]: the outlines (from xray.py) written into the module, between its two marks
# (the Canon's: tools/canon/xray.py, its own marks)
import os, sys
data = open(sys.argv[1]).read().strip(); p = sys.argv[2]; s = open(p).read()
a, b = ('/*XRAY-CANON*/', '/*XRAY-CANON-END*/') if sys.argv[3:] == ['CANON'] else ('/*XRAY-DATA*/', '/*XRAY-END*/'); i, j = s.index(a) + len(a), s.index(b); open(p, 'w').write(s[:i] + data + s[j:]); print('put', len(data), 'bytes into', os.path.basename(p))
