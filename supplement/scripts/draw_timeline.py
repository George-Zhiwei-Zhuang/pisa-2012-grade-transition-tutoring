#!/usr/bin/env python3
"""Rebuild the institutional timeline and combined evidence tables.

Inputs are verbatim copies of the two research teams' official-source CSVs.
No admissions date is inferred or embedded in the plotting specification. The
Taiwan PISA end date is blank in the source and stays blank in all outputs.

Run from anywhere:
    python supplement/scripts/draw_timeline.py
Optional:
    python supplement/scripts/draw_timeline.py --source-dir PATH --output-root PATH

Dependencies: Python 3.10+, matplotlib. No network, statistical estimation, or
changes to the baseline results are involved.
"""
from __future__ import annotations
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.lines import Line2D


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f'No rows for {path}')
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def date(s):
    return datetime.strptime(s,'%Y-%m-%d') if s else None


def range_label(start,end):
    a,b=date(start),date(end)
    if a is None:return ''
    if b is None:return f'{a.day} {a:%b} start'
    if a==b:return f'{a.day} {a:%b}'
    if a.month==b.month:return f'{a.day}–{b.day} {a:%b}'
    return f'{a.day} {a:%b}–{b.day} {b:%b}'


def canonical_sources(src):
    rows=[]
    for r in read_csv(src/'shanghai_sources.csv'):
        rows.append(dict(region='Shanghai',source_id=r['source_id'],issuer=r['issuer'],
                         title=r['title'],url=r['url'],publication_date=r['publication_date'],
                         locator=r['section'],source_status=r['source_status'],
                         web_reference_ids=r['web_ref'],access_date=r['access_date']))
    for r in read_csv(src/'taiwan_sources.csv'):
        rows.append(dict(region='Taiwan',source_id=r['source_id'],issuer='',
                         title=r['title'],url=r['url'],publication_date='',
                         locator=r['locator'],source_status='Official source; see claim-level qualification',
                         web_reference_ids=r['web_reference_ids'],access_date='2026-12-05'))
    return rows


def canonical_ledger(src):
    rows=[]
    for r in read_csv(src/'shanghai_evidence_ledger.csv'):
        rows.append(dict(region='Shanghai',claim_id='SH-CLAIM-'+r['claim_id'],source_id=r['source_id'],
                         calendar_year=r['year'],school_year_roc='',claim=r['claim'],timing=r['timing'],
                         event_start='',event_end='',covered_population=r['covered_population'],
                         measure_status=r['target_planned_actual'],value='',unit='',source_url=r['official_url'],
                         page_or_section=r['page_or_section'],uncertainty=r['uncertainty'],
                         web_reference_ids=r['web_ref'],access_date=r['access_date']))
    for r in read_csv(src/'taiwan_source_ledger.csv'):
        a,b=r['event_start'],r['event_end']
        rows.append(dict(region='Taiwan',claim_id=r['claim_id'],source_id=r['source_id'],
                         calendar_year=r['calendar_year'],school_year_roc=r['school_year_roc'],
                         claim=r['claim'],timing=(a+' to '+b if a and b and a!=b else a),
                         event_start=a,event_end=b,covered_population=r['population'],
                         measure_status=r['measure_status'],value=r['value'],unit=r['unit'],
                         source_url=r['source_url'],page_or_section=r['page_or_section'],
                         uncertainty=r['uncertainty'],web_reference_ids=r['web_ref'],access_date=r['verified_as_of']))
    return rows


def canonical_events(src):
    rows=[]
    for r in read_csv(src/'shanghai_timeline_events.csv'):
        rows.append(dict(region='Shanghai',event_id=r['event_id'],calendar_year=r['start_date'][:4],
                         cohort_context=r['cohort_context'],start_date=r['start_date'],end_date=r['end_date'],
                         event_label=r['event_label'],source_id=r['source_id'],status=r['status'],
                         official_url=r['official_url'],caveat=r['caveat']))
    for r in read_csv(src/'taiwan_timeline_events.csv'):
        yr=r['calendar_year']
        context=('Both birth-month groups; no actual-grade restriction' if r['claim_id']=='TW-PISA'
                 else f'{yr} admissions; usual grade '+('10' if yr=='2011' else '9')+' at spring 2012 PISA')
        rows.append(dict(region='Taiwan',event_id=r['claim_id'],calendar_year=yr,cohort_context=context,
                         start_date=r['event_start'],end_date=r['event_end'],event_label=r['claim'],
                         source_id=r['source_id'],status=r['measure_status'],
                         official_url=r['source_url'],caveat=r['uncertainty']))
    return rows


def source_document(path, sources):
    lines=['# Institutional sources and figure provenance','',
           'The figure uses selected milestones. The CSV ledger retains full calendars, populations, '
           'quota denominators and uncertainty. A date on an official timetable is verified as a schedule, '
           'not as the completion date of each PISA student. Taiwan early-admission examples are regional.',
           '', 'The figure uses source IDs SH01, SH03, SH04, SH06, SH07, TW01, TW02, TW04, TW06, TW07 and TW09. '
           'Other sources inform the detailed note and coverage audit.', '']
    for r in sources:
        lines += [f"## {r['source_id']} — {r['region']}",'',
                  f"[{r['title']}]({r['url']})",'',
                  f"Locator: {r['locator']}. Status: {r['source_status']}.",'']
    path.write_text('\n'.join(lines),encoding='utf-8')


def validate(events,sources):
    keys=[r['event_id'] for r in events]
    assert len(keys)==len(set(keys)), 'Duplicate event IDs'
    source_ids={r['source_id'] for r in sources}
    for r in events:
        assert r['source_id'] in source_ids, f"Unknown source {r['source_id']}"
        a,b=date(r['start_date']),date(r['end_date'])
        assert a is not None, f"No verified start date for {r['event_id']}"
        assert not b or a<=b, f"Invalid date range for {r['event_id']}"
        assert str(a.year)==r['calendar_year']
    tw=next(r for r in events if r['event_id']=='TW-PISA')
    assert tw['end_date']=='', 'An exact Taiwan PISA endpoint has not been verified'


def plot_timeline(out, events):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,
                         'axes.titleweight':'semibold','pdf.fonttype':42,'ps.fonttype':42,
                         'svg.fonttype':'none','savefig.facecolor':'white'})
    fig=plt.figure(figsize=(16,9),facecolor='white')
    gs=fig.add_gridspec(2,2,left=.105,right=.975,bottom=.16,top=.82,wspace=.19,hspace=.38)
    ev={r['event_id']:r for r in events}
    color={'Shanghai':'#214E6F','Taiwan':'#A55725'}
    lane_y={'Early route':2.0,'Exam':1.0,'Main allocation':0.0}
    audits=[]

    fig.text(.045,.958,'School transition and the timing of tutoring demand',fontsize=23,weight='bold',color='#132E43')
    fig.text(.045,.917,'PISA 2012 · August versus September 1996 births · institutional context, not a causal policy comparison',
             fontsize=12.5,color='#51606D')
    fig.text(.105,.858,'2011 intake  |  usual grade 10 at PISA',fontsize=16.5,weight='bold',color='#253847')
    fig.text(.578,.858,'2012 intake  |  usual grade 9 at PISA',fontsize=16.5,weight='bold',color='#253847')

    panels={
      ('Shanghai',2011): [('SH11_EARLY','Early route','choices',0.20),
                          ('SH11_EARLYFINAL','Early route','final admission',0.20),
                          ('SH11_EXAM','Exam','unified exam',0.20),
                          ('SH11_UNIFIED','Main allocation','main routes',0.20)],
      ('Shanghai',2012): [('SH12_EARLY','Early route','choices',0.20),
                          ('SH12_EARLYFINAL','Early route','final admission',0.20),
                          ('SH12_EXAM','Exam','unified exam',0.20),
                          ('SH12_UNIFIED','Main allocation','ordinary preferences',0.20)],
      ('Taiwan',2011): [('TW-2011-EXAMFREE','Early route','Yilan: exam-free route',0.20),
                        ('TW-2011-BCT1','Exam','first BCT',0.20),
                        ('TW-2011-BCT2','Exam','second BCT',0.20),
                        ('TW-2011-ALLOC','Main allocation','joint allocation',0.20)],
      ('Taiwan',2012): [('TW-2012-EXAMFREE-OFFER','Early route','Ji-Bei: exam-free offers',0.20),
                        ('TW-2012-BCT','Exam','single BCT',0.20),
                        ('TW-2012-ALLOC','Main allocation','allocation (Kaohsiung)',0.20)]}

    for ri,region in enumerate(['Shanghai','Taiwan']):
      for ci,year in enumerate([2011,2012]):
        ax=fig.add_subplot(gs[ri,ci])
        ax.set_facecolor('#F8FAFC')
        lo=datetime(year,3,1);hi=datetime(year,8,31)
        ax.set_xlim(lo,hi);ax.set_ylim(-.25,3.18)
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
        ax.tick_params(axis='x',length=0,pad=5,labelsize=10,color='#81909B')
        ax.set_yticks(list(lane_y.values()),list(lane_y.keys()))
        ax.tick_params(axis='y',length=0,pad=8,labelsize=10.5,labelcolor='#536575')
        for name,y in lane_y.items():
            ax.hlines(y,lo,hi,color='#DEE4E9',linewidth=.8,zorder=0)
        for spine in ax.spines.values():spine.set_visible(False)
        ax.set_title(region,loc='left',fontsize=14.5,color=color[region],pad=8)

        for eid,lane,label,offset in panels[(region,year)]:
          r=ev[eid];a=date(r['start_date']);b=date(r['end_date'])
          y=lane_y[lane]
          # Every displayed start/end comes from the copied official-source table.
          xa=mdates.date2num(a);xb=mdates.date2num(b) if b else xa
          actual=r['status'].startswith('actual_') or r['status'].startswith('Actual')
          ax.plot([xa,xb],[y,y],linewidth=3.5,color=color[region],solid_capstyle='round',zorder=3)
          ax.plot((xa+xb)/2,y,marker='o',markersize=7,markeredgewidth=1.5,
                  markerfacecolor=color[region] if actual else 'white',markeredgecolor=color[region],zorder=4)
          dates=range_label(r['start_date'],r['end_date'])
          # The combined Yilan row gives offers8 April and check-in11 April,
          # not an admission process continuously lasting between the two.
          if eid=='TW-2011-EXAMFREE':
              dates=f'{a.day} {a:%b} offers; {b.day} {b:%b} check-in'
          if eid=='TW-2012-EXAMFREE-OFFER':
              check=ev['TW-2012-EXAMFREE-CHECKIN']
              dates=f'{a.day} {a:%b} offers; {date(check["start_date"]).day} {a:%b} check-in'
              audits.append(dict(event_id=check['event_id'],panel=f'{region} {year}',
                                 plotted_start_date=check['start_date'],plotted_end_date=check['end_date'],
                                 source_id=check['source_id']))
          x=(xa+xb)/2
          ax.annotate(dates+'\n'+label,(x,y),xytext=(0,11),textcoords='offset points',
                      ha='center',va='bottom',fontsize=10.2,color='#243746',linespacing=1.2)
          audits.append(dict(event_id=eid,panel=f'{region} {year}',plotted_start_date=r['start_date'],
                             plotted_end_date=r['end_date'],source_id=r['source_id']))

        if year==2011:
            ax.text(.012,.94,'Admission cycle before the spring 2012 survey',transform=ax.transAxes,
                    ha='left',va='top',fontsize=10.3,color='#657580',style='italic')
        else:
            eid='SH12_PISA' if region=='Shanghai' else 'TW-PISA'
            r=ev[eid];x=mdates.date2num(date(r['start_date']))
            ax.axvline(x,color='#44876C',linestyle=(0,(3,3)),linewidth=1.25,zorder=1)
            ax.plot(x,2.97,'D',color='#287858',markersize=7,zorder=4)
            if region=='Shanghai':
                label=range_label(r['start_date'],r['end_date'])+' PISA\nmain paper assessment'
                dx,ha=8,'left'
            else:
                label=range_label(r['start_date'],r['end_date'])+' · PISA\none month; end unverified'
                dx,ha=8,'left'
            ax.annotate(label,(x,2.96),xytext=(dx,0),textcoords='offset points',
                        ha=ha,va='center',fontsize=10.3,color='#246447',weight='semibold',linespacing=1.25)
            audits.append(dict(event_id=eid,panel=f'{region} {year}',plotted_start_date=r['start_date'],
                               plotted_end_date=r['end_date'],source_id=r['source_id']))

    # Accurate scope notes: selected events, local examples, no fabricated endpoint.
    fig.text(.045,.100,'Read the dates as context: both regions span a completed intake and a forthcoming intake.',
             fontsize=12.4,color='#253847',weight='semibold')
    fig.text(.045,.066,'Taiwan early dates are regional examples. Shanghai early offers still required valid exam results. '
             'Quotas and eventual admissions are not route shares in the PISA sample.',fontsize=10.8,color='#4C5C68')
    fig.text(.045,.036,'Selected milestones only; registration and provisional-offer dates, populations, source URLs and remaining gaps: '
             'supplement/docs/institutional_timing_notes.md and institutional_sources.md.',fontsize=10.4,color='#4C5C68')
    handles=[Line2D([0],[0],marker='o',linestyle='',markerfacecolor='white',markeredgecolor='#465A6A',markeredgewidth=1.5,label='Official schedule'),
             Line2D([0],[0],marker='o',linestyle='',color='#465A6A',label='Reported completed event'),
             Line2D([0],[0],marker='D',linestyle='',color='#287858',label='Reported PISA timing')]
    fig.legend(handles=handles,loc='center',bbox_to_anchor=(.54,.496),frameon=False,ncol=3,fontsize=10)
    for ext in ['pdf','png','svg']:
        fig.savefig(out/f'institutional_timeline.{ext}',dpi=220)
    plt.close(fig)
    return audits


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    here=Path(__file__).resolve().parent.parent
    ap.add_argument('--source-dir',type=Path,default=here/'sources/institutional')
    ap.add_argument('--output-root',type=Path,default=here)
    args=ap.parse_args()
    docs=args.output_root/'docs';figs=args.output_root/'figures'
    docs.mkdir(parents=True,exist_ok=True);figs.mkdir(parents=True,exist_ok=True)
    sources=canonical_sources(args.source_dir)
    ledger=canonical_ledger(args.source_dir)
    events=canonical_events(args.source_dir)
    validate(events,sources)
    write_csv(docs/'institutional_sources.csv',sources)
    write_csv(docs/'institutional_source_ledger.csv',ledger)
    write_csv(docs/'institutional_timeline_events.csv',events)
    source_document(docs/'institutional_sources.md',sources)
    audit=plot_timeline(figs,events)
    write_csv(docs/'institutional_timeline_plot_audit.csv',audit)
    print(f'Timeline: {len(audit)} plotted records; {len(events)} full calendar records; {len(ledger)} evidence records.')
    print(f'Outputs: {figs}/institutional_timeline.[pdf,png,svg]')
    print('Taiwan PISA endpoint remains blank; source tables and baseline analysis unchanged.')

if __name__=='__main__':main()
