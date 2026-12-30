#!/usr/bin/env python3
"""Classroom example | offline sales review, optional local copy and host integration. Python 3.9+."""
import argparse, json, math, re, sys
from datetime import date,timedelta,datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from collections import Counter
from urllib.request import Request, build_opener, ProxyHandler

stages='contact reply qualified booked attended offered signed paid live'.split()
sources=('direct','partner','other')
def day(x):
    d=date.fromisoformat(x)
    if d.isoformat()!=x: raise ValueError('Use YYYY-MM-DD')
    return d
def plan(target=6,show=75,close=40,hours=8,minutes=120,slots=16,first=1000,annual=12000):
    if not(0<first<=annual and 0<show<=100 and 0<close<=100 and target>0 and hours>=0 and minutes>0 and slots>=0): raise ValueError('Invalid assumptions')
    attended=math.ceil(target*100/close)
    need=math.ceil(attended*100/show)
    capacity=math.floor(hours*60/minutes)
    return dict(scenario_only=True,target=target,show_pct=show,close_pct=close,attended_needed=attended,slots_needed=need,available_slots=slots,slot_gap=max(0,need-slots),expected_at_capacity=round(slots*show*close/10000,2),setup_capacity=capacity,later_starts_if_target=max(0,target-capacity),first_payments_egp=first*target,annual_face_egp=annual*target)
def empty(start):
    return dict(start=start,target=6,accounts=[],activity=[])
def demo(start):
    data=empty(start)
    data['simulation']=True
    for i,stage in enumerate(['live','paid','offered','attended','booked','qualified','reply','contact']):
        row=dict(id='EX'+str(i),source=sources[i%2],next=start,permission=i!=7,stop=i==6)
        row.update({k:start for k in stages[:stages.index(stage)+1]})
        if 'signed' in row: row.update(contract='A'+str(i),launch=start)
        if 'paid' in row: row['amount']=1000
        data['accounts'].append(row)
    data['activity']=[dict(day=start,touches=12,minutes=30,spend=0)]
    return data
def ratio(a,b):
    return round(100*a/b,1) if b else None
def review(data,on):
    today=day(on)
    start=day(data['start'])
    end=start+timedelta(days=29)
    if today<start: raise ValueError('Review date precedes start')
    until=min(today,end)
    seen=set(); contracts=set(); due=[]; issues=[]; cash=0; events=Counter()
    groups={s:Counter() for s in sources}
    for r in data['accounts']:
        key=r['id'].strip().upper()
        if not re.fullmatch('[A-Z0-9_-]{1,32}',key) or key in seen: raise ValueError('Check duplicate or invalid center ID '+key)
        seen.add(key)
        if r['source'] not in sources: raise ValueError('Unknown first source')
        if any(type(r.get(k,False))!=bool for k in ('stop','permission','lost')): raise ValueError('Expected boolean flags')
        seq=[k for k in stages if r.get(k)]
        dates=[day(r[k]) for k in seq]
        if not seq or seq!=stages[:len(seq)] or dates!=sorted(dates) or dates[0]<start or dates[-1]>today: raise ValueError(key+' needs sequential, observed milestones from campaign start to review date')
        if r.get('signed'):
            c=r.get('contract','').strip().upper()
            if not c or c in contracts: raise ValueError('Missing/duplicate contract '+key)
            contracts.add(c)
            if not r.get('launch'): issues.append(key+' agree start date')
        if r.get('launch'): day(r['launch'])
        amount=r.get('amount',0)
        if type(amount)!=int or (amount<=0 if r.get('paid') else amount!=0): raise ValueError('Check first receipt '+key)
        if data.get('simulation') and r.get('paid') and amount!=1000: issues.append(key+' verify classroom first payment')
        if r.get('paid') and day(r['paid'])<=until: cash+=amount
        for k,d in zip(seq,dates):
            if d<=until:
                groups[r['source']][k]+=1
                if d>=until-timedelta(days=6): events[k]+=1
        if r.get('next'): day(r['next'])
        if r.get('stop') or r.get('lost') or r.get('live'): continue
        if r.get('paid'):
            if r.get('launch') and day(r['launch'])<=today: issues.append(key+' check implementation readiness')
            continue
        if not r.get('next'): issues.append(key+' missing next date')
        elif day(r['next'])<=today:
            due.append((r['next'],key,seq[-1],'draft only' if r.get('permission') else 'internal review only'))
    counts={k:sum(g[k] for g in groups.values()) for k in stages}
    activity=Counter(); days=set()
    for a in data.get('activity',[]):
        d=day(a['day'])
        if d in days or d<start or d>today: raise ValueError('Invalid/duplicate action date')
        days.add(d)
        for k in ('touches','minutes','spend'):
            if type(a[k])!=int or a[k]<0: raise ValueError('Invalid daily '+k)
            if d<=until: activity[k]+=a[k]
    def summary(g):
        return dict(**{k:g[k] for k in stages},booking_per_contact_pct=ratio(g['booked'],g['contact']),attendance_so_far_pct=ratio(g['attended'],g['booked']),paid_per_attended_so_far_pct=ratio(g['paid'],g['attended']))
    target=data.get('target',6)
    if type(target)!=int or target<1: raise ValueError('Expected a positive target')
    gap=max(0,target-counts['paid'])
    if counts['attended']>=20 and not counts['paid']: test='Review five objections and decision dates before changing price.'
    elif groups['direct']['contact']>=100 and groups['direct']['booked']*10<groups['direct']['contact']: test='Test a single opener on 20 comparable centers. Measure unique bookings.'
    elif counts['offered']>counts['paid']: test='Review pending offer outcomes and agree next decision dates where permitted.'
    elif not counts['contact']: test='Review a small sample of buyers and partners. Prepare a fictional lead demo.'
    else: test='Check decision maker attendance and record one obstacle per lost deal.'
    return dict(simulation=data.get('simulation',False),start=str(start),through=str(until),days_left=max(0,(end-today).days),cohort=summary(Counter(counts)),sources={s:summary(g) for s,g in groups.items()},recent_7_day_events=dict(events),activity_days_in_window=sum(d<=until for d in days),activity_totals=dict(activity),first_cash_egp=cash,target=target,paid_gap=gap,setup_pending_at_cutoff=counts['paid']-counts['live'],due_as_of=on,due=sorted(due),checks=issues,experiment=test)
def draft(result,model):
    if not re.fullmatch('[A-Za-z0-9._:-]+',model) or 'cloud' in model.lower(): raise ValueError('Select a local model')
    payload=json.dumps(dict(model=model,stream=False,messages=[dict(role='system',content='اكتب بالمصري اقتراح تجربة واحدة وخطوتين للتنفيذ ومسودة سؤال لمدير أسنان عن متابعة آخر 20 استفسار. لا تخترع حقائق أو نتائج. لا ترسل شيئا. الحسابات من التقرير فقط.'),dict(role='user',content=json.dumps({k:result[k] for k in ('simulation','cohort','paid_gap','experiment')}))])).encode()
    req=Request('http://127.0.0.1:11434/api/chat',payload,{'Content-Type':'application/json'})
    with build_opener(ProxyHandler({})).open(req,timeout=120) as resp: return json.load(resp)['message']['content']
def write_new(path,data):
    with path.open('x',encoding='utf8') as f: json.dump(data,f,ensure_ascii=False,indent=2)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('plan')
    for key,value in dict(target=6,show=75,close=40,hours=8,minutes=120,slots=16,first=1000,annual=12000).items(): s.add_argument('--'+key,type=int,default=value)
    for name in ('demo','init','review'):
        q=sub.add_parser(name)
        if name!='demo': q.add_argument('file',type=Path)
        q.add_argument('--on',default=datetime.now(ZoneInfo("Africa/Cairo")).date().isoformat(),help='YYYY-MM-DD, Cairo campaign day')
        if name!='init': q.add_argument('--model',help='Optional local Ollama model name')
    a=p.parse_args()
    if a.cmd=='plan': out=plan(**{k:v for k,v in vars(a).items() if k!='cmd'})
    else:
        day(a.on)
        if a.cmd=='init': return write_new(a.file,empty(a.on))
        data=demo(a.on) if a.cmd=='demo' else json.loads(a.file.read_text(encoding='utf-8-sig'))
        out=review(data,a.on)
    print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
    if getattr(a,'model',None): print('AI draft only / مسودة للمراجعة',draft(out,a.model))

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,TypeError,OSError,AttributeError) as exc: sys.exit('Check input or local service: '+str(exc))
