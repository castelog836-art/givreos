"""Retire de la couche les fichiers restes identiques a la base. couche.py base couche"""
import filecmp, os, stat, sys
base, up = sys.argv[1:]; n = o = 0
for d, ds, fs in os.walk(up, topdown=False):
    for f in fs:
        a = os.path.join(d, f); b = os.path.join(base, os.path.relpath(a, up))
        try: x, y = os.lstat(a), os.lstat(b)
        except FileNotFoundError: continue
        if stat.S_IFMT(x.st_mode) != stat.S_IFMT(y.st_mode) or (x.st_mode, x.st_uid, x.st_gid) != (y.st_mode, y.st_uid, y.st_gid): continue
        if stat.S_ISREG(x.st_mode): same = x.st_size == y.st_size and filecmp.cmp(a, b, False)
        elif stat.S_ISLNK(x.st_mode): same = os.readlink(a) == os.readlink(b)
        else: same = False
        # un dossier opaque cache la base : ses fichiers doivent rester
        p = d; opaque = False
        while same and p != up:
            try: opaque |= os.getxattr(p, 'trusted.overlay.opaque') == b'y'
            except OSError: pass
            p = os.path.dirname(p)
        if same and not opaque: os.remove(a); n += 1; o += x.st_size
print(f'{n} fichiers identiques retires, {o/1e6:.0f} Mo')
