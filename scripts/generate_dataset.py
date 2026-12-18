"""Generate provisional multilingual examples from the existing encoded rules."""
from pathlib import Path
import sys, json, random, hashlib
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.rule_engine import RULES, evaluate
from src.schema import EligibilityResponse
LANGS = ('english','hindi','hinglish')
TEXT = {
'owns_cultivable_land': ('My family owns recorded cultivable land','मेरे परिवार के नाम खेती योग्य जमीन दर्ज है','Mere parivaar ke naam kheti ki zameen darj hai'),
'institutional_landholder': ('The applicant is an institutional landholder','आवेदक संस्थागत भूमिधारक है','Applicant institutional landholder hai'),
'political_office_exclusion': ('The political office exclusion applies to my family','मेरे परिवार पर राजनीतिक पद की अपात्रता लागू है','Meri family par political office exclusion lagu hai'),
'government_employee_exclusion': ('The government employment exclusion applies to my family','मेरे परिवार पर सरकारी नौकरी की अपात्रता लागू है','Meri family par government job exclusion lagu hai'),
'pension_exclusion': ('The pension exclusion applies to my family','मेरे परिवार पर पेंशन की अपात्रता लागू है','Meri family par pension exclusion lagu hai'),
'family_paid_income_tax': ('A family member paid income tax in the relevant assessment year','संबंधित आकलन वर्ष में परिवार के सदस्य ने आयकर दिया','Relevant assessment year mein family member ne income tax diya'),
'professional_exclusion': ('The professional exclusion applies to my family','मेरे परिवार पर पेशेवर अपात्रता लागू है','Meri family par professional exclusion lagu hai'),
'residency_requirement_met': ('I meet the applicable residency requirement','मैं लागू निवास शर्त पूरी करता हूँ','Main applicable residency condition puri karta hoon'),
'verification_resolved': ('Applicable land and family verification is complete','लागू भूमि और परिवार सत्यापन पूरा है','Land aur family verification complete hai'),
'is_woman': ('The applicant is a woman','आवेदक महिला है','Applicant mahila hai'),
'age_18_or_above': ('The applicant is at least 18','आवेदक की उम्र कम से कम 18 वर्ष है','Applicant ki age kam se kam 18 hai'),
'existing_household_lpg': ('My household already has an LPG connection','मेरे घर में पहले से एलपीजी कनेक्शन है','Mere ghar mein pehle se LPG connection hai'),
'deprivation_criteria_met': ('My household meets the deprivation criteria','मेरा परिवार वंचना की शर्तें पूरी करता है','Meri family deprivation criteria puri karti hai'),
'currently_in_eligible_trade': ('I currently work in a notified trade','मैं अधिसूचित पारंपरिक व्यवसाय में काम करता हूँ','Main notified traditional trade mein kaam karta hoon'),
'eligible_self_employment': ('I meet the informal self-employment requirement','मैं अनौपचारिक स्वरोजगार की शर्त पूरी करता हूँ','Main informal self-employment condition puri karta hoon'),
'family_already_registered': ('Another family member is already registered','परिवार का अन्य सदस्य पहले से पंजीकृत है','Family ka doosra member already registered hai'),
'government_service_exclusion': ('The government service exclusion applies','सरकारी सेवा संबंधी अपात्रता लागू है','Government service exclusion lagu hai'),
'credit_restriction_met': ('I meet the previous loan restriction','मैं पूर्व ऋण की शर्त पूरी करता हूँ','Main previous loan condition puri karta hoon'),
'indian_citizen': ('I am an Indian citizen','मैं भारतीय नागरिक हूँ','Main Indian citizen hoon'),
}
SOURCES={'PM-KISAN':'https://pmkisan.gov.in/','PM-UJJWALA':'https://pmuy.gov.in/','PM-VISHWAKARMA':'https://pmvishwakarma.gov.in/'}
OUT={'train':['PMAY','Ayushman Bharat','PM SVANidhi','Atal Pension Yojana','Sukanya Samriddhi Yojana'], 'validation':['PM Jan Dhan Yojana']}
STATUSES=('ELIGIBLE','NOT_ELIGIBLE','INSUFFICIENT_INFORMATION')
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def fields(scheme):
    return {**{r.field:r.expected for r in RULES[scheme]}, **({'verification_resolved':True} if scheme=='PM-KISAN' else {})}
def build():
    rng=random.Random(42); used=set()
    for split, count in [('train',50),('validation',5)]:
        rows=[]
        for scheme in RULES:
            expected=fields(scheme)
            for status in STATUSES:
                for j in range(count):
                    for attempt in range(10000):
                        facts=expected.copy()
                        if status=='NOT_ELIGIBLE':
                            candidates=[k for k in facts if k!='verification_resolved']
                            for k in rng.sample(candidates,rng.randint(1,len(candidates))): facts[k]=not facts[k]
                        elif status=='INSUFFICIENT_INFORMATION':
                            for k in rng.sample(list(facts),rng.randint(1,len(facts))): facts[k]=None
                        # Distinct ages are surface variation, not distinct policy logic.
                        age=None
                        if 'age_18_or_above' in facts and facts['age_18_or_above'] is not None:
                            age=rng.randint(18,90) if facts['age_18_or_above'] else rng.randint(1,17)
                        # Context is deliberately neutral; it must not change eligibility.
                        context=(j if split=='train' else 100+j)
                        row=dict(scheme=scheme,facts=facts,age=age,context=context)
                        key=digest(row)
                        if key not in used and evaluate(scheme,facts)['status']==status: break
                    else: raise RuntimeError('Unable to generate scenario')
                    used.add(key); rows.append(dict(id=key,**row,**evaluate(scheme,facts)))
        for j in range(count):
            scheme=OUT[split][j%len(OUT[split])]; row=dict(scheme=scheme,facts={},age=None,context=j)
            rows.append(dict(id=digest(row),**row,**evaluate(scheme,{})))
        rng.shuffle(rows); yield split,rows

def render(row,lang,prompt):
    i=LANGS.index(lang); scheme=row['scheme']; facts=row['facts']; status=row['status']
    # Context index selects phrasing and a neutral case reference, not a policy fact.
    intro=(f'Can you assess eligibility for {scheme}?',f'{scheme} के लिए पात्रता बताइए।',f'{scheme} ke liye eligibility bataiye.')[i]
    lines=[intro]
    for k,v in facts.items():
        if v is None: continue
        if k=='age_18_or_above' and row['age'] is not None:
            a=row['age']; lines.append((f'The applicant is {a} years old.',f'आवेदक की उम्र {a} वर्ष है।',f'Applicant ki age {a} saal hai.')[i]); continue
        p=TEXT[k][i]; lines.append(p+': '+(('Yes','हाँ','Haan') if v else ('No','नहीं','Nahi'))[i])
    # Explicitly mark synthetic case references; these are not substantive diversity.
    lines.append((f'Example case {row["context"]}',f'उदाहरण {row["context"]}',f'Example case {row["context"]}')[i])
    rules={r.id:r.field for r in RULES.get(scheme,[])}; rules['K09']='verification_resolved'
    missing=[TEXT[rules[k]][i] for k in row['missing_rules']]
    reasons=[('Condition not satisfied: ','शर्त पूरी नहीं: ','Condition puri nahi: ')[i]+TEXT[rules[k]][i]+(' (reported: ',' (बताया गया: ',' (bataya gaya: ')[i]+str(facts[rules[k]]).lower()+')' for k in row['failed_rules']]
    if status=='ELIGIBLE': reasons=[('All modeled conditions are satisfied.','सभी मॉडल में दर्ज शर्तें पूरी हैं।','Sab modeled conditions puri hain.')[i]]
    explanation={'ELIGIBLE':('Potentially eligible under encoded rules.','दर्ज नियमों के अनुसार संभावित पात्रता है।','Encoded rules ke hisaab se eligible ho sakte hain.'),'NOT_ELIGIBLE':('A modeled condition fails.','एक या अधिक दर्ज शर्तें पूरी नहीं हैं।','Ek ya zyada modeled conditions puri nahi hain.'),'INSUFFICIENT_INFORMATION':('More information or verification is needed.','अधिक जानकारी या सत्यापन चाहिए।','Aur information ya verification chahiye.'),'OUT_OF_SCOPE':('This scheme is not supported.','यह योजना समर्थित नहीं है।','Ye scheme supported nahi hai.')}[status][i]
    answer=dict(scheme=scheme if scheme in RULES else None,status=status,language=lang,reasons=reasons,missing_information=missing,follow_up_questions=[('Please clarify: ','कृपया स्पष्ट करें: ','Please clarify karein: ')[i]+x+'?' for x in missing] if status=='INSUFFICIENT_INFORMATION' else [],required_documents=[],source_references=[SOURCES[scheme]] if scheme in SOURCES else [],explanation=explanation+' '+('Not official approval.','यह आधिकारिक स्वीकृति नहीं है।','Ye official approval nahi hai.')[i])
    EligibilityResponse.model_validate(answer)
    return {'messages':[{'role':'system','content':prompt},{'role':'user','content':'\n'.join(lines)},{'role':'assistant','content':json.dumps(answer,ensure_ascii=False)}]}
def write(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
def main():
    prompt=(ROOT/'configs/system_prompt.txt').read_text(encoding='utf-8-sig')
    for split,rows in build():
        write(ROOT/'data/synthetic'/f'{split}_v2_scenarios.jsonl',rows)
        write(ROOT/'data/processed'/f'{split}_v2.jsonl',(render(r,l,prompt) for r in rows for l in LANGS))
        print(split,len(rows)*3)
if __name__=='__main__': main()