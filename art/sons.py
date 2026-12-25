"""Sons de cristal de GivreOS, synthetises. Usage : sons.py overlay"""
import sys, wave, os, numpy as np
D = sys.argv[1] + '/usr/share/sounds/givre'; os.makedirs(D + '/stereo', exist_ok=True); F = 32000
def note(f, t0, dur, vol, total, pan=0):
    t = np.arange(int(F*total))/F-t0; e = np.where(t >= 0, np.exp(-np.maximum(t, 0)*5/dur)*np.clip(t*260, 0, 1), 0)
    s = sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-np.maximum(t, 0)*d) for h, a, d in ((1, 1, 0), (2.76, .34, 5), (5.4, .15, 11), (8.9, .05, 20)))*e*vol
    return np.stack([s*(1-pan)/1.0, s*(1+pan)/1.0], 1)
def garder(nom, notes, total):
    x = sum(note(f, t, d, v, total, p) for f, t, d, v, p in notes)
    for r, g in ((.083, .30), (.131, .22), (.197, .15)): k = int(F*r); y = np.zeros_like(x); y[k:] = x[:-k, ::-1]*g; x = x+y
    x = x/np.abs(x).max()*.5; x[-800:] *= np.linspace(1, 0, 800)[:, None]
    with wave.open(f'{D}/stereo/{nom}.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(F); w.writeframes((x*32767).astype('<i2').tobytes())
garder('desktop-login', [(523.25, 0, 1.6, .7, -.4), (783.99, .14, 1.6, .7, .3), (987.77, .28, 1.7, .6, -.2), (1318.5, .44, 2.0, .7, .4), (1568, .62, 2.2, .5, 0), (261.6, .0, 2.4, .5, 0)], 3.2)
garder('desktop-logout', [(1318.5, 0, 1.2, .6, .3), (987.77, .14, 1.2, .6, -.2), (783.99, .28, 1.3, .6, .2), (523.25, .44, 1.7, .7, 0)], 2.3)
garder('message', [(1174.7, 0, .7, .6, -.2), (1568, .09, .9, .6, .2)], 1.2); garder('complete', [(783.99, 0, .7, .6, 0), (1174.7, .10, .8, .6, .2), (1568, .20, 1.1, .6, -.2)], 1.5)
garder('dialog-error', [(311.1, 0, .6, .7, 0), (233.1, .12, .8, .7, 0)], 1.0); garder('dialog-warning', [(622.3, 0, .5, .6, 0), (554.4, .13, .8, .6, 0)], 1.0)
garder('dialog-information', [(1046.5, 0, .8, .6, 0)], .9); garder('bell', [(880, 0, .5, .5, 0)], .6); garder('flocon', [(1760, 0, .3, .5, 0), (2349, .05, .4, .4, 0)], .5)
garder('device-added', [(659.3, 0, .4, .6, -.3), (987.8, .09, .7, .6, .3)], .9); garder('device-removed', [(987.8, 0, .4, .6, .3), (659.3, .09, .7, .6, -.3)], .9)
open(D + '/index.theme', 'w').write('[Sound Theme]\nName=GivreOS\nInherits=freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n')
