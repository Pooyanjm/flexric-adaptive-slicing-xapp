"""Extract final metrics from the archived agent/xApp logs (stdlib only)."""
import csv
import re
from pathlib import Path
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / 'experiments/logs'
CASES = [('EXP023', 'exp023_10ue', ''), ('EXP022', 'exp022', ''), ('EXP024', 'exp024_100ue', '_clean')]

def last(pattern, text, optional=False):
    found = re.findall(pattern, text)
    if not found and not optional:
        raise ValueError(f'Missing log field: {pattern}')
    return found[-1] if found else None

def extract():
    for exp, stem, suffix in CASES:
        for policy in ('fixed', 'dynamic'):
            agent_name=f'agent_{stem}_{policy}{suffix}.log'
            xapp_name=f'xapp_{stem}_{policy}{suffix}.log'
            agent=(LOG/agent_name).read_text(encoding='utf-8'); xapp=(LOG/xapp_name).read_text(encoding='utf-8')
            assert 'Test xApp run SUCCESSFULLY' in xapp
            demands=re.findall(r'\[Load Scenario\].*?UE=\[(\d+),(\d+),(\d+)\]',agent)
            assert demands and len(set(demands))==1, 'Expected one fixed demand vector per run'
            d=tuple(map(int, demands[-1])); n=sum(d)
            a_match=last(r'Applied allocation: (\d+), (\d+), (\d+)',xapp,True)
            a=tuple(map(int,a_match)) if a_match else (4,4,5)
            if policy=='dynamic': assert a_match
            s,u=map(int,last(r'\[EXP-006 Eval\].*?served=(\d+) unmet=(\d+)',agent))
            assert s==sum(min(x,y) for x,y in zip(d,a)) and u==n-s
            q=min(Fraction(min(x,y),x) if x else Fraction(1) for x,y in zip(d,a))
            delay=last(r'\[EXP-007 Apply\].*?delay_us=(\d+).*?matched=1',agent,True)
            times=last(r'LOAD_TO_CONTROL_US=(\d+) CONTROL_CALL_US=(\d+)',xapp,True)
            admission=last(r'ADMIT report=\d+ gain=([\d.]+) cost=([\d.]+) net=([\d.]+)',xapp,True)
            yield dict(experiment=exp,policy=policy,total_demand=n,d0=d[0],d2=d[1],d5=d[2],a0=a[0],a2=a[1],a5=a[2],capacity=13,free=13-sum(a),served=s,unmet=u,served_pct=round(100*s/n,6),min_satisfaction_pct=round(100*float(q),6),effective_utilization_pct=round(100*s/13,6),lambda_cost=last(r'LAMBDA=([\d.]+)',xapp),fairness_gain=admission[0] if admission else '',switch_cost=admission[1] if admission else '',switching_units=last(r'TOTAL_SWITCHING_UNITS=(\d+)',xapp),received_reports=last(r'RECEIVED_REPORTS=(\d+)',xapp),processed_reports=last(r'PROCESSED_REPORTS=(\d+)',xapp),successful_controls=last(r'SUCCESSFUL_CONTROLS=(\d+)',xapp),apply_delay_us=delay or '',load_to_control_us=times[0] if times else '',control_call_us=times[1] if times else '',agent_log=agent_name,xapp_log=xapp_name)

def main():
    rows=list(extract()); out=ROOT/'results/summary.csv'
    with out.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(f'Wrote {len(rows)} verified records to {out}')

if __name__=='__main__': main()
