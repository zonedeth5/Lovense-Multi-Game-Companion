#!/usr/bin/env python3
"""Paired synthetic comparison of asynchronous timestamp-alignment strategies. SIMULATION ONLY."""
from __future__ import annotations
import argparse, hashlib, json, math, random
from collections import defaultdict

GAMES=("overwatch_2","fortnite_zero_build")
SCENARIOS=("nominal","arrival_jitter","clock_skew","offset_uncertainty","dropout","distractor","mixed_stress")
METHODS=("arrival_time_only","fixed_offset","bounded_uncertainty_window")
GAME_PROFILES={
 "overwatch_2":{"arrival_jitter":0.18,"clock_offset_a":1.25,"clock_offset_b":-0.70},
 "fortnite_zero_build":{"arrival_jitter":0.31,"clock_offset_a":-0.85,"clock_offset_b":1.60},
}
SCENARIO_PARAMS={
 "nominal":{"jitter_scale":0.35,"offset_error":0.015,"uncertainty":0.04,"drop_rate":0.0,"distractors":0},
 "arrival_jitter":{"jitter_scale":2.8,"offset_error":0.015,"uncertainty":0.04,"drop_rate":0.0,"distractors":0},
 "clock_skew":{"jitter_scale":0.35,"offset_error":0.22,"uncertainty":0.04,"drop_rate":0.0,"distractors":0},
 "offset_uncertainty":{"jitter_scale":0.35,"offset_error":0.08,"uncertainty":0.28,"drop_rate":0.0,"distractors":0},
 "dropout":{"jitter_scale":0.7,"offset_error":0.03,"uncertainty":0.06,"drop_rate":0.35,"distractors":0},
 "distractor":{"jitter_scale":1.2,"offset_error":0.04,"uncertainty":0.08,"drop_rate":0.0,"distractors":2},
 "mixed_stress":{"jitter_scale":2.2,"offset_error":0.18,"uncertainty":0.22,"drop_rate":0.20,"distractors":2},
}
TOLERANCE_SECONDS=0.20
MAX_UNCERTAINTY_SECONDS=0.35
EVENT_COUNT=8

def _seed(salt:bytes,case_id:str)->int:
 return int.from_bytes(hashlib.sha256(salt+b"|"+case_id.encode()).digest()[:8],"big")

def make_fixture(salt:bytes,game:str,scenario:str,index:int)->dict:
 profile,params=GAME_PROFILES[game],SCENARIO_PARAMS[scenario]
 case_id=f"{game}:{scenario}:{index:04d}"
 rng=random.Random(_seed(salt,case_id))
 streams={"A":[],"B":[]}
 for i in range(EVENT_COUNT):
  event_id,reference_time=f"evt-{i:02d}",100.0+i*2.0
  for source in ("A","B"):
   if rng.random()<params["drop_rate"]: continue
   actual_offset=profile[f"clock_offset_{source.lower()}"]
   estimated_offset=actual_offset+rng.uniform(-params["offset_error"],params["offset_error"])
   arrival_jitter=profile["arrival_jitter"]*params["jitter_scale"]
   arrival_time=reference_time+rng.uniform(0.0,0.65)+rng.uniform(-arrival_jitter,arrival_jitter)
   streams[source].append({"observation_id":f"{source}-{event_id}","source":source,"event_id":event_id,
    "local_event_time":reference_time-actual_offset,"arrival_time":arrival_time,
    "estimated_offset":estimated_offset,"offset_uncertainty":params["uncertainty"],
    "reference_time_truth":reference_time})
 for source in ("A","B"):
  for j in range(params["distractors"]):
   actual_offset=profile[f"clock_offset_{source.lower()}"]
   ref_time=101.0+rng.uniform(0,EVENT_COUNT*2.0)
   streams[source].append({"observation_id":f"{source}-noise-{j}","source":source,
    "event_id":f"noise-{source}-{j}","local_event_time":ref_time-actual_offset+rng.uniform(-0.45,0.45),
    "arrival_time":ref_time+rng.uniform(-0.7,0.7),
    "estimated_offset":actual_offset+rng.uniform(-params["offset_error"],params["offset_error"]),
    "offset_uncertainty":params["uncertainty"],"reference_time_truth":None})
 for stream in streams.values(): stream.sort(key=lambda row:row["observation_id"])
 return {"case_id":case_id,"game":game,"scenario":scenario,"streams":streams}

def _distance(a:dict,b:dict,method:str)->float|None:
 if method=="arrival_time_only": return abs(a["arrival_time"]-b["arrival_time"])
 ta,tb=a["local_event_time"]+a["estimated_offset"],b["local_event_time"]+b["estimated_offset"]
 if method=="fixed_offset": return abs(ta-tb)
 if method=="bounded_uncertainty_window":
  ua,ub=a["offset_uncertainty"],b["offset_uncertainty"]
  if ua>MAX_UNCERTAINTY_SECONDS or ub>MAX_UNCERTAINTY_SECONDS: return None
  return max(0.0,max(ta-ua,tb-ub)-min(ta+ua,tb+ub))
 raise ValueError(f"unknown method: {method}")

def align(stream_a:list[dict],stream_b:list[dict],method:str)->list[dict]:
 candidates=[]
 for a in stream_a:
  for b in stream_b:
   distance=_distance(a,b,method)
   if distance is not None and distance<=TOLERANCE_SECONDS:
    candidates.append((distance,a["observation_id"],b["observation_id"],a,b))
 candidates.sort(key=lambda x:(x[0],x[1],x[2]))
 used_a,used_b,pairs=set(),set(),[]
 for distance,_,_,a,b in candidates:
  if a["observation_id"] in used_a or b["observation_id"] in used_b: continue
  used_a.add(a["observation_id"]); used_b.add(b["observation_id"])
  pairs.append({"a_observation":a["observation_id"],"b_observation":b["observation_id"],
   "a_truth_id":a["event_id"],"b_truth_id":b["event_id"],"distance_seconds":distance,
   "true_pair":a["event_id"]==b["event_id"] and not a["event_id"].startswith("noise-")})
 return pairs

def evaluate_case(case:dict)->dict:
 ids_a={r["event_id"] for r in case["streams"]["A"] if not r["event_id"].startswith("noise-")}
 ids_b={r["event_id"] for r in case["streams"]["B"] if not r["event_id"].startswith("noise-")}
 eligible=ids_a&ids_b
 results={}
 for method in METHODS:
  pairs=align(case["streams"]["A"],case["streams"]["B"],method)
  tp=sum(p["true_pair"] for p in pairs); fp=len(pairs)-tp
  matched={p["a_truth_id"] for p in pairs if p["true_pair"]}
  results[method]={"pairs":pairs,"true_pairs":tp,"false_pairs":fp,
   "missed_shared_events":len(eligible-matched),"eligible_shared_events":len(eligible),
   "precision":tp/len(pairs) if pairs else None,
   "recall":tp/len(eligible) if eligible else None,"abstained":len(pairs)==0}
 return {"case_id":case["case_id"],"game":case["game"],"scenario":case["scenario"],
  "stream_a_count":len(case["streams"]["A"]),"stream_b_count":len(case["streams"]["B"]),
  "eligible_shared_events":len(eligible),"methods":results}

def summarize(raw:list[dict])->dict:
 grouped=defaultdict(list)
 for row in raw: grouped[(row["game"],row["scenario"])].append(row)
 output={}
 for (game,scenario),rows in sorted(grouped.items()):
  key=f"{game}:{scenario}"; output[key]={}
  for method in METHODS:
   vals=[r["methods"][method] for r in rows]
   tp=sum(v["true_pairs"] for v in vals); fp=sum(v["false_pairs"] for v in vals)
   eligible=sum(v["eligible_shared_events"] for v in vals)
   recalls=[v["recall"] for v in vals if v["recall"] is not None]
   false_counts=[v["false_pairs"] for v in vals]
   output[key][method]={"cases":len(vals),"true_pairs":tp,"false_pairs":fp,
    "eligible_shared_events":eligible,"micro_precision":tp/(tp+fp) if tp+fp else None,
    "micro_recall":tp/eligible if eligible else None,"case_recall_min":min(recalls) if recalls else None,
    "case_recall_p05":sorted(recalls)[max(0,math.floor(0.05*(len(recalls)-1)))] if recalls else None,
    "max_false_pairs_in_case":max(false_counts) if false_counts else 0,
    "cases_with_false_pair":sum(v["false_pairs"]>0 for v in vals),
    "cases_abstained":sum(v["abstained"] for v in vals)}
 return output

def run(salt_hex:str,cases_per_stratum:int=20)->dict:
 salt=bytes.fromhex(salt_hex)
 if len(salt)<16: raise ValueError("salt must contain at least 16 bytes")
 raw=[evaluate_case(make_fixture(salt,g,s,i)) for g in GAMES for s in SCENARIOS for i in range(cases_per_stratum)]
 return {"evidence_class":"SIMULATION","salt_commitment_sha256":hashlib.sha256(salt).hexdigest(),
  "salt_revealed_hex":salt_hex,"cases_per_game_scenario":cases_per_stratum,"fixture_count":len(raw),
  "games":list(GAMES),"scenarios":list(SCENARIOS),"methods":list(METHODS),
  "parameters":{"tolerance_seconds":TOLERANCE_SECONDS,"max_uncertainty_seconds":MAX_UNCERTAINTY_SECONDS,
   "event_count_per_case":EVENT_COUNT,"game_profiles":GAME_PROFILES,"scenario_parameters":SCENARIO_PARAMS},
  "strata_summary":summarize(raw),"raw_case_results":raw,
  "limitations":["All clock offsets, jitter, delays, uncertainty, dropout, and distractors are synthetic fixture parameters.",
   "Fixed-offset receives a point offset estimate with synthetic estimation error.",
   "Bounded-window uses declared uncertainty radii; it does not estimate or validate uncertainty.",
   "Greedy one-to-one matching is deterministic, not globally optimal assignment.",
   "No real clock calibration, source latency, event semantics, gameplay accuracy, or device behavior is established."]}

def main():
 parser=argparse.ArgumentParser(); parser.add_argument("--salt",required=True)
 parser.add_argument("--cases-per-stratum",type=int,default=20); parser.add_argument("--output",default="-")
 args=parser.parse_args()
 if args.cases_per_stratum<1: parser.error("--cases-per-stratum must be positive")
 rendered=json.dumps(run(args.salt,args.cases_per_stratum),indent=2,sort_keys=True)
 if args.output=="-": print(rendered)
 else:
  with open(args.output,"w",encoding="utf-8") as handle: handle.write(rendered+"\n")

if __name__=="__main__": main()
