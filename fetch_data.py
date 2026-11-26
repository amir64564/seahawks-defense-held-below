"""Builds data.json for the 2026 Seahawks defense explorer from ESPN's public JSON endpoints.
Sources: site.api.espn.com (team schedule, game summary/boxscore/drives). Run: python3 fetch_data.py"""
import json, urllib.request, datetime
B="https://site.api.espn.com/apis/site/v2/sports/football/nfl"
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=30))
def sched(tid): return get(f"{B}/teams/{tid}/schedule?season=2026")["events"]
def score(c):
    s=c.get("score"); return float(s["value"] if isinstance(s,dict) else s)
games=[]; players={}; opp_cache={}
for e in sched(26):
    comp=e["competitions"][0]
    if not comp["status"]["type"]["completed"]: continue
    sea=[c for c in comp["competitors"] if c["team"]["abbreviation"]=="SEA"][0]
    opp=[c for c in comp["competitors"] if c["team"]["abbreviation"]!="SEA"][0]
    oid=opp["team"]["id"]
    if oid not in opp_cache:
        pts=[]
        for oe in sched(oid):
            oc=oe["competitions"][0]
            if not oc["status"]["type"]["completed"]: continue
            if any(c["team"]["abbreviation"]=="SEA" for c in oc["competitors"]): continue
            me=[c for c in oc["competitors"] if c["team"]["id"]==oid][0]; pts.append(score(me))
        opp_cache[oid]=pts
    s=get(f"{B}/summary?event={e['id']}")
    ts={t["team"]["abbreviation"]:{x["name"]:x["displayValue"] for x in t["statistics"]} for t in s["boxscore"]["teams"]}
    o=ts[opp["team"]["abbreviation"]]
    drives=[]
    for d in s.get("drives",{}).get("previous",[]):
        if d.get("team",{}).get("abbreviation")==opp["team"]["abbreviation"]:
            drives.append({"result":d.get("displayResult") or d.get("result"),"yards":d.get("yards"),"plays":d.get("offensivePlays")})
    for p in s["boxscore"]["players"]:
        if p["team"]["abbreviation"]!="SEA": continue
        for st in p["statistics"]:
            if st["name"] not in ("defensive","interceptions"): continue
            for a in st["athletes"]:
                nm=a["athlete"]["displayName"]; r=players.setdefault(nm,{"name":nm,"pos":a["athlete"].get("position",{}).get("abbreviation",""),"games":set(),"tackles":0,"solo":0,"sacks":0.0,"tfl":0,"pd":0,"qbh":0,"int":0})
                r["games"].add(e["id"]); v=dict(zip(st["labels"],a["stats"]))
                if st["name"]=="defensive":
                    r["tackles"]+=int(v["TOT"]); r["solo"]+=int(v["SOLO"]); r["sacks"]+=float(v["SACKS"]); r["tfl"]+=int(v["TFL"]); r["pd"]+=int(v["PD"]); r["qbh"]+=int(v["QB HTS"])
                else: r["int"]+=int(v["INT"])
    avg=sum(opp_cache[oid])/len(opp_cache[oid]) if opp_cache[oid] else None
    sk=o["sacksYardsLost"].split("-")
    games.append({"week":e["week"]["number"],"date":e["date"][:10],"opp":opp["team"]["abbreviation"],"oppName":opp["team"]["displayName"],
        "home":sea["homeAway"]=="home","sea":score(sea),"allowed":score(opp),"oppAvgOther":round(avg,1) if avg is not None else None,"oppGamesOther":len(opp_cache[oid]),
        "yards":int(o["totalYards"]),"passYds":int(o["netPassingYards"]),"rushYds":int(o["rushingYards"]),"plays":int(o["totalOffensivePlays"]),
        "ypp":float(o["yardsPerPlay"]),"third":o["thirdDownEff"],"redZone":o["redZoneAttempts"],"sacks":int(sk[0]),"turnovers":int(o["turnovers"]),
        "drives":drives,"espn":f"https://www.espn.com/nfl/game/_/gameId/{e['id']}"})
for r in players.values(): r["games"]=len(r["games"])
json.dump({"generated":datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),"source":"ESPN public NFL JSON (site.api.espn.com): team schedules, game summaries (boxscore + drives)",
    "games":games,"players":sorted(players.values(),key=lambda r:-r["tackles"])},open("data.json","w"),indent=1)
print(len(games),"games",len(players),"players")
