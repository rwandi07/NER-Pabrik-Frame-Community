"""Optional scene voice preparation: use locally installed eSpeak NG or the existing Gemini adapter."""
import argparse
import json
from pathlib import Path
import subprocess
from generate_voice import generate

def main():
    p=argparse.ArgumentParser()
    p.add_argument("manifest",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--engine",choices=["espeak","gemini"],default="espeak")
    p.add_argument("--confirm-free-tier",action="store_true",help="Confirm billing is disabled and free quota is available")
    a=p.parse_args()
    if a.engine=="gemini" and not a.confirm_free_tier:
        p.error("Gemini requires explicit confirmation of free tier and disabled billing")
    scenes=json.loads(a.manifest.read_text(encoding="utf-8"))
    if not isinstance(scenes,list) or not 2<=len(scenes)<=20:
        p.error("Expected 2–20 scenes")
    for s in scenes:
        if not isinstance(s.get("text"),str) or not 1<=len(s["text"].strip())<=130:
            p.error("Expected concise scene text")
    a.output.mkdir(parents=True,exist_ok=True)
    for i,s in enumerate(scenes,1):
        out=a.output/f"{i:03}.wav"
        # No automatic retries. Gemini is explicit opt-in and requires user's own key.
        if a.engine=="gemini":
            generate(s["text"],out,"Kore")
        else:
            subprocess.run(["espeak-ng","-v","id","-s","145","-w",str(out),"--stdin"],input=s["text"],text=True,check=True)
if __name__=="__main__":
    main()
