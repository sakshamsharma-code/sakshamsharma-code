"""Produce public-repository metric cards with Python's standard library."""
import collections
import html
import json
import os
from pathlib import Path
import urllib.request

def api(path):
    req=urllib.request.Request("https://api.github.com"+path,headers={
        "Accept":"application/vnd.github+json",
        "User-Agent":"profile-readme-metrics",
        "Authorization":"Bearer "+os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req,timeout=30) as response:
        return json.load(response)

def render(repos, mode):
    repos=[r for r in repos if not r.get("fork") and not r.get("private")]
    stars=sum(r.get("stargazers_count",0) for r in repos)
    languages=collections.Counter(r["language"] for r in repos if r.get("language"))
    n=sum(languages.values())
    bg, panel, ink, muted, accent=("#081323","#132c43","#f0f8ff","#a6bfd3","#38e8e4") if mode=="dark" else ("#eaf5fa","#ffffff","#102840","#43677b","#087b82")
    cards=[]
    for i,(name,value) in enumerate([("Public original repos",len(repos)),("Stars on those repos",stars),("Primary languages",len(languages))]):
        x=24+324*i
        cards.append(f'<rect x="{x}" y="58" width="304" height="76" rx="10" fill="{panel}"/><text x="{x+16}" y="82" fill="{muted}" font-size="13">{name}</text><text x="{x+16}" y="117" fill="{accent}" font-size="27" font-weight="bold">{value}</text>')
    langs=[]
    for i,(lang,count) in enumerate(languages.most_common(4)):
        x=32+245*i
        langs.append(f'<text x="{x}" y="172" fill="{ink}" font-size="13">{html.escape(lang)} ({count})</text><rect x="{x}" y="183" width="205" height="7" rx="3" fill="{panel}"/><rect x="{x}" y="183" width="{205*count/n:.1f}" height="7" rx="3" fill="{accent}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="218" viewBox="0 0 1000 218" role="img"><title>Public original repository metrics</title><rect width="1000" height="218" rx="16" fill="{bg}"/><g font-family="Verdana,Arial,sans-serif"><text x="24" y="36" fill="{ink}" font-size="20" font-weight="bold">Public repository overview</text>{"".join(cards)}<text x="24" y="153" fill="{muted}" font-size="11">Most common primary languages by repository count</text>{"".join(langs)}</g></svg>'

def main():
    user=os.environ["GITHUB_USER"]
    repos=[]
    page=1
    while True:
        batch=api(f"/users/{user}/repos?type=owner&per_page=100&page={page}")
        repos.extend(batch)
        if len(batch)<100:
            break
        page+=1
    for mode in ("dark","light"):
        Path(f"assets/metrics-{mode}.svg").write_text(render(repos,mode),encoding="utf-8")

if __name__=="__main__":
    main()
