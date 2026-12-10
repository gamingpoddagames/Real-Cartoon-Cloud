"""Prepare licensed SLR30 speech for a new multi-speaker VITS model.
No existing voice checkpoint, no synthetic training speech, no speaker gender guesses.
"""
import argparse, collections, gzip, hashlib, json, pathlib, re, tarfile, time, unicodedata, urllib.request, wave, subprocess
BASE="https://www.openslr.org/resources/30/"
MIRROR="https://openslr.elda.org/resources/30/"
SOURCE_FILES=("si_lk.lines.txt","LICENSE.txt","README.txt","si_lk.tar.gz")
def validate_source(path, name):
    if not path.is_file() or path.stat().st_size==0:
        raise ValueError("Empty or missing source: "+name)
    if name=="si_lk.tar.gz":
        # Read to EOF so gzip verifies the CRC and catches truncated archives.
        with gzip.open(path,"rb") as f:
            while f.read(1024*1024):pass
        with tarfile.open(path,"r:gz") as t:
            first=t.next()
            if first is None:raise ValueError("Empty tar archive")
    else:
        text=path.read_text(encoding="utf-8")
        if name=="si_lk.lines.txt":
            lines=[parse(l) for l in text.splitlines() if l.strip()]
            if len(lines)!=1251 or len({r[0] for r in lines})!=1251:
                raise ValueError("Incomplete or duplicate transcript")
        elif name=="LICENSE.txt":
            if "attribution-sharealike" not in text.lower().replace(" ",""):
                raise ValueError("Source license changed; review required")
        elif not text.strip():raise ValueError("Empty source metadata")
def download(name, target):
    tmp=target.with_suffix(target.suffix+".part")
    # Only promote a complete, validated download; no partial files are reused.
    for attempt in range(3):
        for base in (BASE,MIRROR):
            try:
                print("Fetching",name,"attempt",attempt+1,base,flush=True)
                request=urllib.request.Request(base+name,headers={"User-Agent":"RealSinhalaVoice/1.0","Accept-Encoding":"identity"})
                with urllib.request.urlopen(request,timeout=90) as src,tmp.open("wb") as out:
                    total=0;expected=src.headers.get("Content-Length")
                    last=0
                    while chunk:=src.read(1024*1024):
                        out.write(chunk);total+=len(chunk)
                        if total-last>=32*1024*1024:
                            print(name,total,"bytes received",flush=True);last=total
                    if expected is not None and total!=int(expected):raise IOError("Incomplete transfer")
                validate_source(tmp,name)
                tmp.replace(target)
                return
            except Exception as e:
                print("Download failed",base,name,type(e).__name__,str(e)[:180],flush=True)
                tmp.unlink(missing_ok=True)
        time.sleep(2**attempt)
    raise RuntimeError("Could not fetch a verified copy of "+name)
def ensure_sources(root):
    sidecar=root/"source-checksums.json"
    try:known=json.loads(sidecar.read_text(encoding="utf-8"))
    except (OSError,ValueError):known={}
    result={}
    for name in SOURCE_FILES:
        p=root/name
        try:
            if p.is_file() and known.get(name)==sha(p):
                print("Verified source cache hit:",name,flush=True)
            elif p.exists():
                validate_source(p,name)
                print("Validated existing source:",name,flush=True)
            else:
                download(name,p)
        except (OSError,ValueError,EOFError,tarfile.TarError):
            print("Invalid cached file; downloading only",name,flush=True)
            p.unlink(missing_ok=True)
            download(name,p)
        result[name]=sha(p)
    tmp=sidecar.with_suffix(".tmp")
    tmp.write_text(json.dumps(result,indent=2),encoding="utf-8")
    tmp.replace(sidecar)
    return result
def prepared_valid(root,limit,source_hash):
    try:
        p=json.loads((root/"provenance.json").read_text(encoding="utf-8"))
        if p.get("limit_per_speaker")!=limit or p.get("archive_sha256")!=source_hash:return False
        rows=[tuple(l.split("|")) for l in (root/"metadata.csv").read_text(encoding="utf-8").splitlines() if l]
        clips=p["clips"]
        if len(rows)!=len(clips) or len(rows)!=p["records"] or len(rows)<64:return False
        if sorted(rows)!=sorted((c["file"],c["speaker"],c["text"]) for c in clips):return False
        for c in clips:
            name=c["file"]
            if pathlib.Path(name).name!=name:return False
            if sha(root/"wav"/name)!=c["sha256"]:return False
        return True
    except (OSError,ValueError,KeyError,TypeError):return False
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
    source_hashes=ensure_sources(root)
    if prepared_valid(root,args.limit_per_speaker,source_hashes["si_lk.tar.gz"]):
        print("Verified prepared dataset cache hit; conversion skipped",flush=True)
        return
    for stale in audio.glob("*.wav"):stale.unlink()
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
    (root/"provenance.json").write_text(json.dumps({"source":BASE,"copyright":"Google Inc., 2015, 2016","license":"CC BY-SA 4.0","archive_sha256":source_hashes["si_lk.tar.gz"],"limit_per_speaker":args.limit_per_speaker,"records":len(rows),"speakers":dict(counts),"seconds":dict(secs),"gender_verified":False,"clips":clips},ensure_ascii=False,indent=2),encoding="utf-8")
    print("Prepared",len(rows),"real recordings",len(counts),"speakers",round(sum(secs.values())/3600,2),"hours",flush=True)
if __name__=="__main__":main()
