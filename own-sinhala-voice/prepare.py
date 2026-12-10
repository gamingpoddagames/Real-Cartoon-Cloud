"""Prepare licensed SLR30 speech for a new multi-speaker VITS model.
No existing voice checkpoint, no synthetic training speech, no speaker gender guesses.
"""
import argparse, collections, hashlib, json, pathlib, re, tarfile, unicodedata, urllib.request, wave, subprocess
BASE="https://www.openslr.org/resources/30/"
MIRROR="https://openslr.elda.org/resources/30/"
def download(name, target):
    if target.exists() and target.stat().st_size>0:return
    for base in (BASE,MIRROR):
        tmp=target.with_suffix(target.suffix+".part")
        try:
            with urllib.request.urlopen(base+name,timeout=90) as src,tmp.open("wb") as out:
                while chunk:=src.read(1024*1024):out.write(chunk)
            tmp.replace(target);return
        except Exception as e:
            print("Download failed",base,name,type(e).__name__,flush=True);tmp.unlink(missing_ok=True)
    raise RuntimeError("Could not fetch "+name)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def parse(s):
    m=re.fullmatch(r'\(\s*(sin_(\d+)_\d+)\s+"(.*?)"\s*\)',s.strip())
    if not m:raise ValueError("Unexpected SLR30 transcription record")
    uid,spk,t=m.groups()
    t=unicodedata.normalize("NFC"," ".join(t.split()))
    if not t or "|" in t or not re.search("[\u0d80-\u0dff]",t):raise ValueError(uid)
    return uid,spk,t
def main():
    a=argparse.ArgumentParser();a.add_argument("--root",default="voice-data");a.add_argument("--limit-per-speaker",type=int,default=0);args=a.parse_args()
    root=pathlib.Path(args.root).resolve();root.mkdir(parents=True,exist_ok=True)
    audio=root/"wav";audio.mkdir(exist_ok=True)
    for name in ("si_lk.lines.txt","LICENSE.txt","README.txt","si_lk.tar.gz"):download(name,root/name)
    license=(root/"LICENSE.txt").read_text(encoding="utf-8").lower()
    assert "attribution-sharealike" in license or "attribution-share alike" in license or "attribution-sharealike" in license.replace(" ",""),"Review source license"
    lines=[parse(l) for l in (root/"si_lk.lines.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines)==1251 and len({r[0] for r in lines})==len(lines)
    wanted={r[0]:r for r in lines};counts=collections.Counter();secs=collections.Counter();rows=[];clips=[]
    with tarfile.open(root/"si_lk.tar.gz","r:gz") as tar:
        for mem in tar:
            if not mem.isfile():continue
            name=pathlib.PurePosixPath(mem.name)
            if name.suffix.lower()!=".wav" or name.stem not in wanted:continue
            uid,spk,t=wanted.pop(name.stem)
            if args.limit_per_speaker and counts[spk]>=args.limit_per_speaker:continue
            raw=root/"raw.tmp.wav";dst=audio/(uid+".wav")
            with tar.extractfile(mem) as src,raw.open("wb") as out:
                while chunk:=src.read(1024*1024):out.write(chunk)
            subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-i",str(raw),"-ac","1","-ar","22050","-c:a","pcm_s16le",str(dst)],check=True)
            raw.unlink()
            with wave.open(str(dst),"rb") as w:dur=w.getnframes()/w.getframerate()
            if not .5<=dur<=20:dst.unlink();continue
            counts[spk]+=1;secs[spk]+=dur
            rows.append((dst.name,spk,t));clips.append({"file":dst.name,"speaker":spk,"text":t,"seconds":round(dur,3),"sha256":sha(dst)})
    assert len(counts)>=2 and len(rows)>=64 and min(counts.values())>=2
    rows.sort();clips.sort(key=lambda r:r["file"])
    (root/"metadata.csv").write_text("".join("|".join(r)+"\n" for r in rows),encoding="utf-8")
    (root/"provenance.json").write_text(json.dumps({"source":BASE,"copyright":"Google Inc., 2015, 2016","license":"CC BY-SA 4.0","archive_sha256":sha(root/"si_lk.tar.gz"),"records":len(rows),"speakers":dict(counts),"seconds":dict(secs),"gender_verified":False,"clips":clips},ensure_ascii=False,indent=2),encoding="utf-8")
    print("Prepared",len(rows),"real recordings",len(counts),"speakers",round(sum(secs.values())/3600,2),"hours",flush=True)
if __name__=="__main__":main()
