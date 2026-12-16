"""Emit inspectable rule-evaluation results; never claim population accuracy."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from collector.classify import classify_role, classify_jks_role, student_eligibility_for_country
from collector.eligibility import assess
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'data/evaluation.json').read_text())
errors=[];tp=tn=fp=fn=0
for row in rows:
    classifier=classify_jks_role if row.get('classifier')=='jks' else classify_role
    result=classifier(row['title'],row.get('text',''),row.get('employment',''))
    eligibility=student_eligibility_for_country(row.get('student_country','IT'),row['title'],row.get('text',''),row.get('employment','')) if 'student_eligibility' in row else None
    predicted=bool(result) and eligibility!='excluded';expected=row['include']
    if predicted and expected:tp+=1
    elif not predicted and not expected:tn+=1
    elif predicted:fp+=1
    else:fn+=1
    if (predicted!=expected or eligibility!=row.get('student_eligibility')
            or row.get('category') and (not result or row['category'] not in result['categories'])):
        errors.append(row['title'])
report={'examples':len(rows),'true_positives':tp,'true_negatives':tn,'false_positives':fp,'false_negatives':fn,'errors':errors,'limitation':'Small manually labelled regression set; these scores are not estimates of accuracy on all European jobs.'}
requirements=[r for r in json.loads((root/'data/eligibility-evaluation.json').read_text()) if r['group']!='ambiguous']
wrong=[]
for row in requirements:
    got=assess(row['title'],row['text'],row['countries'])
    if got['state']!=row['state'] or got['level']!=row.get('level',got['level']):wrong.append(row['title'])
report['student_requirements']={'examples':len(requirements),'errors':wrong}
errors+=wrong
(root/'docs/evaluation-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
if errors:raise SystemExit(1)
