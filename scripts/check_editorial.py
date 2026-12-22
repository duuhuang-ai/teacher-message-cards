"""Check copy invariants and flag instruction-heavy prose for human review."""
from pathlib import Path
from collections import Counter
import argparse,json,re
from build_cards import load_records, validate_copy

def check(path, previous=(), reuse=False):
    rows=load_records(path,None);validate_copy(rows,previous,reuse)
    warnings=[];first=[];ending=[];advice_first=[];impersonal_openings=[]
    for i,row in enumerate(rows,1):
        sentences=[s for s in re.split('[。！？]',row['comment']) if s]
        first.append(sentences[0]);ending.append(sentences[-1])
        if not any(mark in sentences[0] for mark in ['你','老师','愿','这学期','这个学期']):impersonal_openings.append(i)
        starts_advice=bool(re.match(r'^(?:先|试着|试试|请|记得|别|不要|把.{0,12}(?:写|放|圈)|遇到.{0,12}[，,](?:先|别))',sentences[0]))
        if starts_advice:advice_first.append(i)
        verbs=re.findall(r'先|再|最后|试着|试试|记下|圈出|检查|安排|写下|复述|收好',row['comment'])
        if len(verbs)>=4:warnings.append(dict(card=i,issue='multiple_action_cues',detail='Review whether advice has displaced affirmation.'))
    for label,items in [('opening',first),('ending',ending)]:
        repeated=[t for t,n in Counter(items).items() if n>1]
        if repeated:warnings.append(dict(issue='repeated_'+label,texts=repeated))
    if len(advice_first)>len(rows)/2:
        warnings.append(dict(issue='advice_first_majority',cards=advice_first,detail='Read the whole page; these may be study tips rather than teacher comments.'))
    if len(impersonal_openings)>len(rows)/2:
        warnings.append(dict(issue='general_topics_dominate_openings',cards=impersonal_openings,
                             detail='Heuristic risk only: check that the teacher is recognizing children rather than presenting generic learning methods.'))
    return dict(technical_passed=True,cards=len(rows),lengths=[len(r['comment']) for r in rows],
                advice_first_cards=advice_first,warnings=warnings,
                editorial_approval='not_assessed',note='Heuristics only; complete human per-card and full-page review.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True)
    p.add_argument('--previous-input',type=Path,action='append',default=[]);p.add_argument('--reuse-copy',action='store_true')
    a=p.parse_args()
    try:print(json.dumps(check(a.input,a.previous_input,a.reuse_copy),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as e:p.error(str(e))
if __name__=='__main__':main()
