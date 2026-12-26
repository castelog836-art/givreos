"""Mesure de vitesse d'un coeur (tours par seconde)."""
import hashlib, time, zlib
def coeur(_=0):
    b = bytes(range(256))*4096; t = time.perf_counter(); n = 0
    while time.perf_counter()-t < 1.5: hashlib.blake2b(zlib.compress(b, 3)).digest(); sum(i*i for i in range(20000)); n += 1
    return n/(time.perf_counter()-t)
