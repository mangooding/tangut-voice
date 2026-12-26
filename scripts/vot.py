"""Review synthetic stop release and periodic onset using PCM and a short-window STFT."""
import csv
import hashlib
from pathlib import Path
import struct
import wave
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FS = 22050
START, END, PX = 40, 150, 10
W = (END-START)*PX
DIGITS = ["75557", "26227", "71747", "71717", "55711", "74717", "74757", "71111", "75757", "75717"]
# File-specific visual annotations, zero-based samples. Null means no distinct burst.
LABELS = {
    "03": ("b06339c72a99912bd696fe5cd8783190dded4c6bb2bcddeaa648034cfab68980", None, 1632),
    "11": ("1c803ffd9a542e66db5d6ec86f8210c6cf9950dff771ef0ee52d3788f09d8101", None, 1632),
    "19": ("7e9bc64341a40e3e26a6388a4a0021750c5ca5a49d153918057d6653477efa7c", 1026, 2448),
}


def number(buf, x, y, n):
    for c in str(n):
        for row, bits in enumerate(DIGITS[int(c)]):
            for col in range(3):
                if int(bits) & (4>>col):
                    i, j = y+2*row, x+2*col
                    buf[i:i+2,j:j+2] = 40
        x += 8


def png(buf, filename):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data))
    header = struct.pack(">2I5B", buf.shape[1], buf.shape[0], 8, 2, 0, 0, 0)
    scan = b"".join(b"\x00"+row.tobytes() for row in buf)
    filename.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",header)+
                         chunk(b"IDAT",zlib.compress(scan,9))+chunk(b"IEND",b""))


def xcoord(index):
    return round((index*1000/FS-START)*PX)+42


def draw(samples, n, markers=None):
    panel = np.full((310, W+104, 3),255,dtype=np.uint8)
    pos = np.arange(round(FS*START/1000), round(FS*END/1000))
    number(panel,6,43,int(n))
    panel[50,42:42+W] = 208
    # Hann window 110 samples (~5 ms), FFT 512, step 4 samples.
    win = np.hanning(110)
    centers = pos[::4]
    frames = samples[centers[:,None] + np.arange(-55,55)] * win
    amplitude = np.abs(np.fft.rfft(frames, 512,axis=1))*2/win.sum()
    db = 20*np.log10(np.maximum(amplitude, 1e-6))
    shade = np.clip(245-(db+80)*3.6,0,255).astype(np.uint8)
    for idx,center in enumerate(centers):
        x = xcoord(center)
        panel[102:289,x:x+2] = shade[idx,186::-1,None,None]
    for khz in (0,2,4,6,8):
        y = 288-round(khz*1000*512/FS)
        number(panel,20,y-4,khz)
        panel[y,33:42] = 65
    for ms in range(START,END+1):
        x=42+(ms-START)*PX
        panel[289:293,x] = 80
        if ms%5==0:
            panel[0:290,x] = [176,202,216]
            number(panel,x-7,296,ms)
    for i in pos:
        x = xcoord(i)
        y1,y2 = sorted((round(50-93*samples[i]),round(50-93*samples[i+1])))
        panel[max(0,y1):min(101,y2+1),x] = [18,40,60]
    if markers:
        for point, color in markers:
            x = xcoord(point)
            panel[:290,x:x+2] = color
    return panel


def ms(sample):
    return round(1000*sample/FS, 3)


def main():
    panels, rows = [], []
    for n, (sha, burst, onset) in LABELS.items():
        path, = (ROOT/"audio").glob(f"{n}_*_Li_flat.wav")
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError("Audio differs from annotation source")
        with wave.open(str(path)) as f:
            assert f.getparams()[:3] == (1,2,FS)
            samples = np.frombuffer(f.readframes(f.getnframes()),"<i2") / 32768
        period = round(FS/135)
        r = [np.corrcoef(samples[i:i+period], samples[i+period:i+2*period])[0,1]
             for i in (onset,onset+period)]
        if min(r) < .8:
            raise ValueError("No stable periodic onset")
        marks = [(onset,(0,152,130))]
        row = dict(file=path.relative_to(ROOT).as_posix(), sha256=sha, onset_sample=onset,
                   onset_ms=ms(onset), onset_min_ms=ms(onset-22), onset_max_ms=ms(onset+44),
                   r12=round(r[0],4), r23=round(r[1],4), status="abstain_no_discrete_burst",
                   burst_sample=None, burst_ms=None, burst_min_ms=None, burst_max_ms=None,
                   vot_ms=None, vot_min_ms=None, vot_max_ms=None, alternate_sample=None,
                   alternate_ms=None, alternate_vot_ms=None)
        if burst is not None:
            prominent = np.flatnonzero(abs(samples) > .09)
            if prominent[0] != burst:
                raise ValueError("Changed release landmark")
            alt = int(prominent[prominent > round(.059*FS)][0])
            marks += [(burst,(209,44,42)),(alt,(235,152,26))]
            row.update(status="conditional_first_transient", burst_sample=burst,
                       burst_ms=ms(burst), burst_min_ms=ms(burst-2), burst_max_ms=ms(burst+1),
                       vot_ms=ms(onset-burst), vot_min_ms=ms(onset-22-burst-1),
                       vot_max_ms=ms(onset+44-burst+2), alternate_sample=alt,
                       alternate_ms=ms(alt), alternate_vot_ms=ms(onset-alt))
        panels.append(draw(samples,n,marks))
        rows.append(row)
    png(np.vstack(panels),ROOT/"reports/vot.png")
    with (ROOT/"reports/vot.tsv").open("w",encoding="utf8",newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
