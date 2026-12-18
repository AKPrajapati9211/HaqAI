from generate_dataset import ROOT, LANGS, digest, render, evaluate, EligibilityResponse
from collections import Counter
import json

def read(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]
def require(ok,msg):
    if not ok: raise ValueError(msg)
def main():
    prompt=(ROOT/'configs/system_prompt.txt').read_text(encoding='utf-8-sig'); seen=set(); profiles=set(); report={}
    for split,n in [('train',500),('validation',50)]:
        rows=read(ROOT/'data/synthetic'/f'{split}_v2_scenarios.jsonl'); examples=read(ROOT/'data/processed'/f'{split}_v2.jsonl')
        require(len(rows)==n and len(examples)==3*n,'Wrong size')
        counts=Counter(); current=set()
        for j,r in enumerate(rows):
            key=digest({k:r[k] for k in ('scheme','facts','age','context')})
            require(key==r['id'] and key not in seen,'Invalid or duplicate ID'); seen.add(key)
            result=evaluate(r['scheme'],r['facts']); require(all(r[k]==v for k,v in result.items()),'Label mismatch')
            current.add(digest([r['scheme'],r['facts']]))
            for i,lang in enumerate(LANGS):
                e=examples[j*3+i]; require(e==render(r,lang,prompt),'Rendering mismatch')
                a=EligibilityResponse.model_validate_json(e['messages'][2]['content']); counts[a.status.value]+=1
        expected=n*9//10; require(all(counts[s]==expected for s in ('ELIGIBLE','NOT_ELIGIBLE','INSUFFICIENT_INFORMATION')) and counts['OUT_OF_SCOPE']==n*3//10,'Class balance mismatch')
        report[split]=dict(examples=len(examples),status_counts=dict(counts),distinct_rule_profiles=len(current),profiles_shared_with_previous_splits=len(current&profiles)); profiles.update(current)
    report['limitations']='Surface variants share rule profiles. Not an independent benchmark. Policy accuracy and language quality require human review.'
    p=ROOT/'reports/dataset_validation_v2.json'; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2)); print('PASS: structural checks only')
if __name__=='__main__': main()