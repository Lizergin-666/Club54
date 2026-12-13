"""Read files from a remote ZIP over HTTP range requests (no full download).
usage: py -3 -I remotezip.py list URL [filter]
       py -3 -I remotezip.py get URL member OUTFILE"""
import sys, zipfile, urllib.request, io
class RangeFile(io.RawIOBase):
    def __init__(s, url):
        s.url, s.pos = url, 0
        r = urllib.request.urlopen(urllib.request.Request(url, headers={'Range': 'bytes=0-0', 'User-Agent': 'Mozilla/5.0'}))
        s.size = int(r.headers['Content-Range'].split('/')[-1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s, off, whence=0):
        s.pos = off if whence == 0 else s.pos + off if whence == 1 else s.size + off
        return s.pos
    def read(s, n=-1):
        if n < 0: n = s.size - s.pos
        if n == 0 or s.pos >= s.size: return b''
        end = min(s.size, s.pos + n) - 1
        req = urllib.request.Request(s.url, headers={'Range': f'bytes={s.pos}-{end}', 'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req).read()
        s.pos += len(data)
        return data
    def readinto(s, b):
        d = s.read(len(b)); b[:len(d)] = d; return len(d)
cmd, url = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(io.BufferedReader(RangeFile(url), 1 << 20))
if cmd == 'list':
    flt = sys.argv[3].lower() if len(sys.argv) > 3 else ''
    for i in z.infolist():
        if flt in i.filename.lower(): print(f'{i.file_size:>11} {i.filename}')
else:
    with z.open(sys.argv[3]) as f, open(sys.argv[4], 'wb') as o: o.write(f.read())
    print('ok', sys.argv[4])
