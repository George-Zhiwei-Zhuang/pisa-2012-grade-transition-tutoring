#!/usr/bin/env python3
"""Independent statistical audit; does not import run_supplement or legacy estimators.

Replicates estimates through weighted least squares and a joint six-parameter
contrast matrix. Writes audit files only. Optional --baseline DIRECTORY compares
all preserved files against a separately extracted v1.2.0 package.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
T = ROOT / 'supplement/tables'
WEIGHTS = ['W_FSTUWT'] + [f'W_FSTR{i}' for i in range(1, 81)]
KEY = ['CNT', 'SCHOOLID', 'STIDSTD']
AUDIT = []


def assertion(label, condition, detail=''):
    AUDIT.append({'check': label, 'passed': bool(condition), 'detail': detail})
    if not condition:
        raise AssertionError(label + ': ' + detail)


def close(label, actual, expected, atol=1e-7):
    a, e = np.asarray(actual, float), np.asarray(expected, float)
    ok = np.allclose(a, e, rtol=1e-8, atol=atol, equal_nan=True)
    finite = np.isfinite(a) & np.isfinite(e)
    delta = float(np.max(np.abs(a[finite]-e[finite]))) if finite.any() else 0.0
    assertion(label, ok, f'max_absolute_difference={delta:.3g}')


def wls_replicates(frame, variables):
    """Estimate intercept (September level) and August dummy using sqrt-weighted QR.

    The caller removes outcome missingness before model fitting. There is no
    call to the supplement's arm-mean or variance functions.
    """
    if frame.empty or frame['month'].nunique() != 2:
        return np.full((81, 2, len(variables)), np.nan)
    x = np.column_stack((np.ones(len(frame)), frame.month.eq(8).to_numpy(float)))
    y = frame[variables].to_numpy(float)
    coef = []
    for w in frame[WEIGHTS].to_numpy(float).T:
        root_w = np.sqrt(w)
        estimate, _, rank, _ = np.linalg.lstsq(x*root_w[:, None], y*root_w[:, None], rcond=None)
        if rank != 2:
            raise AssertionError('Weighted design lost a birth-month arm')
        coef.append(estimate)
    return np.asarray(coef)


def cov_fay(replicates):
    residual = replicates[1:] - replicates[0]
    return residual.T @ residual * (4/80)


def pair_wls(frame, variable, scale):
    x = frame.dropna(subset=[variable])
    beta = wls_replicates(x, [variable])[:, :, 0] * scale
    # A one-arm subgroup has an observed level but no Aug-Sep coefficient.
    arm_levels = {'aug_mean': np.nan, 'sep_mean': np.nan}
    if x['month'].nunique() < 2:
        for month, name in [(8, 'aug_mean'), (9, 'sep_mean')]:
            arm = x.loc[x.month.eq(month)]
            if len(arm):
                sw = np.sqrt(arm.W_FSTUWT.to_numpy(float))
                arm_levels[name] = float(np.linalg.lstsq(sw[:, None], arm[variable].to_numpy(float)*sw, rcond=None)[0][0])*scale
    else:
        arm_levels = {'aug_mean': beta[0].sum(), 'sep_mean': beta[0, 0]}
    vals = beta[:, 1]
    se = math.sqrt(float(cov_fay(vals[:, None])[0, 0])) if np.isfinite(vals).all() else np.nan
    return {'aug_n': int(x.month.eq(8).sum()), 'sep_n': int(x.month.eq(9).sum()),
            **arm_levels, 'estimate': vals[0],
            'se': se, 'ci_low': vals[0]-1.96*se, 'ci_high': vals[0]+1.96*se}


def check_row(label, row, reference):
    cols = list(reference)
    close(label, [row[c] for c in cols], list(reference.values()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    d = pd.read_csv(ROOT / 'supplement/data/students_extended.csv.gz', dtype={k: str for k in KEY})
    old = pd.read_csv(ROOT / 'data/processed/students.csv.gz', dtype={k: str for k in KEY})
    assertion('extended_keys_unique', not d.duplicated(KEY).any() and not d[KEY].isna().any().any())
    joined = old.merge(d, on=KEY, how='outer', suffixes=('_legacy', '_extended'), validate='1:1', indicator=True)
    assertion('legacy_extended_key_coverage', joined['_merge'].eq('both').all())
    for c in old.columns.difference(KEY):
        close('legacy_source_column:' + c, joined[c+'_legacy'], joined[c+'_extended'])
    if args.baseline:
        legacy_manifest = json.loads((OUT/'legacy_files.json').read_text())
        for rel in legacy_manifest:
            left, right = args.baseline/rel, ROOT/rel
            assertion('external_baseline_bytes:'+rel, left.is_file() and right.is_file() and left.read_bytes()==right.read_bytes())
    assertion('correct_birth_cohort', d.ST03Q02.eq(1996).all())
    d['month'] = d.ST03Q01
    h = d.HISCED.where(d.HISCED.isin([0,1,2,3,4,5,6]))
    d['parent_tertiary'] = np.where(h.isna(), np.nan, h.isin([5,6]).astype(float))
    d['hisced_missing'] = h.isna().astype(float)
    d['female'] = np.where(d.ST04Q01.isin([1,2]), (d.ST04Q01==1).astype(float), np.nan)
    d['escs'] = d.ESCS.replace([9997,9998,9999], np.nan)
    d['upper'] = np.where(d.ST01Q01.between(7,12), (d.ST01Q01>=10).astype(float), np.nan)
    mode_names = ['commercial','personal_tutor','family']
    for name, item in zip(mode_names,['ST57Q04','ST57Q03','ST57Q05']):
        raw = d[item]
        valid = raw.notna() & ~raw.isin([9997,9998,9999])
        assertion('nonnegative_valid_hours:'+item, raw.loc[valid].ge(0).all())
        d[name] = np.where(valid, (raw>0).astype(float), np.nan)
        assertion('B_UH_are_not_asked:'+item, raw.loc[d.QUESTID.isin([2,5])].eq(9997).all())
    base = d.loc[d.QUESTID.isin([1,3]) & d.month.isin([8,9])].copy()
    base['response'] = base.commercial.notna().astype(float)
    base['common_retained'] = base[mode_names].notna().all(axis=1).astype(float)
    balance = pd.read_csv(T/'balance_full.csv')
    for i, r in balance.iterrows():
        x = base.loc[base.CNT.eq(r.system)]
        if r['sample']=='legacy_valid_commercial': x=x.dropna(subset=['commercial','upper'])
        reference = pair_wls(x,r.variable,1 if r.variable=='escs' else 100)
        check_row('balance_WLS:'+str(i),r,reference)
    response = pd.read_csv(T/'response_rates.csv')
    for i,r in response.iterrows():
        x=base.loc[base.CNT.eq(r.system)]
        check_row('response_WLS:'+r.system,r,pair_wls(x,'response',100))
        for month, arm in [(8,'aug'),(9,'sep')]:
            z=x.loc[x.month.eq(month)]
            assertion('response_N:'+r.system+':'+arm,r[arm+'_valid_n']==z.commercial.notna().sum() and r[arm+'_issued_n']==len(z))
    # All mechanism contrasts follow from six coefficients and two independent
    # three-outcome covariance blocks, rather than separate pairwise formulas.
    beta = np.zeros(6); covariance = np.zeros((6,6)); common_counts=[]
    regional_replicates={}
    for offset, code in [(0,'QCN'),(3,'TAP')]:
        x=base.loc[base.CNT.eq(code)].dropna(subset=mode_names)
        coef=wls_replicates(x,mode_names)[:,1,:]*100
        regional_replicates[code]=coef
        beta[offset:offset+3]=coef[0]
        covariance[offset:offset+3,offset:offset+3]=cov_fay(coef)
        common_counts.append({'system':code,'aug_n':int(x.month.eq(8).sum()),'sep_n':int(x.month.eq(9).sum())})
        oldcov=pd.read_csv(T/'mechanism_RF_covariance.csv').query('system==@code')
        mat=oldcov.pivot(index='outcome_left',columns='outcome_right',values='covariance_pp2').loc[mode_names,mode_names]
        close('joint_covariance_WLS:'+code,mat,cov_fay(coef))
    contrast_df=pd.read_csv(T/'mechanism_contrasts.csv')
    assertion('15_unique_exploratory_contrasts',len(contrast_df)==15 and contrast_df.contrast.nunique()==15)
    matrix=[]
    for _,r in contrast_df.iterrows():
        c=np.zeros(6)
        mode=np.array([1,-1,0]) if r.outcome=='commercial_minus_personal_tutor' else np.array([1,0,-1]) if r.outcome=='commercial_minus_family' else np.eye(3)[mode_names.index(r.outcome)]
        if r.system=='QCN':c[:3]=mode
        elif r.system=='TAP':c[3:]=mode
        else:c[:3]=mode;c[3:]=-mode
        matrix.append(c)
    C=np.asarray(matrix); est=C@beta; se=np.sqrt(np.diag(C@covariance@C.T))
    close('all_15_matrix_contrast_estimates',contrast_df.estimate,est)
    close('all_15_matrix_contrast_SEs',contrast_df.se,se)
    close('all_15_nominal_CI_lower',contrast_df.ci_low,est-1.96*se)
    close('all_15_nominal_CI_upper',contrast_df.ci_high,est+1.96*se)
    p=np.array([math.erfc(abs(e/s)/math.sqrt(2)) for e,s in zip(est,se)])
    close('all_15_normal_pvalues',contrast_df.p_nominal,p,atol=1e-9)
    sorted_p=sorted(p)
    # Closed-form adjusted p_i: largest step-down Bonferroni value through its rank.
    holm=[min(1,max((15-j)*q for j,q in enumerate(sorted_p) if q<=v)) for v in p]
    close('Holm_15_closed_form',contrast_df.p_holm_15,holm,atol=1e-9)
    rf_rows=pd.read_csv(T/'mechanism_reduced_form.csv')
    for i,r in rf_rows.iterrows():
        x=base.loc[base.CNT.eq(r.system)]
        if r['sample']=='common_three_items':x=x.dropna(subset=mode_names)
        else:x=x.dropna(subset=[r.variable])
        check_row('mechanism_RF_levels_WLS:'+str(i),r,pair_wls(x,r.variable,100))
    fs_rows=pd.read_csv(T/'mechanism_first_stage.csv')
    assertion('first_stage_table_contains_no_retention_rows',set(fs_rows.variable)=={'grade10plus_first_stage'})
    for i,r in fs_rows.iterrows():
        x=base.loc[base.CNT.eq(r.system)]
        if r['sample']=='common_three_items':x=x.dropna(subset=mode_names)
        elif r['sample'].startswith('own_'):x=x.dropna(subset=[r['sample'][4:]])
        check_row('mechanism_first_stage_WLS:'+str(i),r,pair_wls(x,'upper',100))
    retained=pd.read_csv(T/'mechanism_common_retention.csv')
    for i,r in retained.iterrows():
        check_row('common_retention_WLS:'+str(i),r,pair_wls(base.loc[base.CNT.eq(r.system)],'common_retained',100))
    parents=pd.read_csv(T/'parents_feasibility_counts.csv')
    for i,r in parents.iterrows():
        x=base.loc[base.CNT.eq(r.system)&base.month.eq(r.month)]
        x=x.loc[x.parent_tertiary.isna()] if r.parent_group=='hisced_missing' else x.loc[x.parent_tertiary.eq(1 if r.parent_group=='tertiary_yes' else 0)]
        for name,value in [('eligible_AC_n',len(x)),('commercial_valid_n',x.commercial.notna().sum()),('grade_valid_n',x.upper.notna().sum()),('commercial_grade_valid_n',x[['commercial','upper']].notna().all(axis=1).sum())]:
            assertion('parents_count:'+str(i)+':'+name,r[name]==value)
    parent_fs=pd.read_csv(T/'parents_feasibility_first_stage.csv')
    for i,r in parent_fs.iterrows():
        x=base.loc[base.CNT.eq(r.system)]
        x=x.loc[x.parent_tertiary.isna()] if r.parent_group=='hisced_missing' else x.loc[x.parent_tertiary.eq(1 if r.parent_group=='tertiary_yes' else 0)]
        if r['sample']=='valid_commercial':x=x.dropna(subset=['commercial'])
        ref=pair_wls(x,'upper',100)
        check_row('parents_FS_WLS:'+str(i),r,ref)
        if min(ref['aug_n'],ref['sep_n'])<50:
            expected_flag='empty_birth_month_cell' if min(ref['aug_n'],ref['sep_n'])==0 else 'very_small_cells; degenerate_BRR_possible'
            assertion('parents_tiny_cells_flagged:'+str(i),r.inference_flag==expected_flag)
    gate=pd.read_csv(T/'parents_feasibility_gate.csv')
    for i,r in gate.iterrows():
        n=parents.loc[(parents.system==r.system)&(parents.parent_group==r.parent_group),'commercial_grade_valid_n'].min()
        fs=parent_fs.loc[(parent_fs.system==r.system)&(parent_fs.parent_group==r.parent_group)&(parent_fs['sample']=='valid_commercial'),'ci_low'].iloc[0]
        assertion('parents_prespecified_gate:'+str(i), bool(r.group_gate_pass)==bool(n>=50 and fs>20))
    # Empirical result sanity check: independent survey variance is deliberately
    # different from incorrectly pairing replicate labels across systems.
    q,t=regional_replicates['QCN'],regional_replicates['TAP']
    wrong=np.sqrt(np.diag(cov_fay(q-t)))
    right=np.sqrt(np.diag(covariance[:3,:3]+covariance[3:,3:]))
    summary={'method':'Weighted least squares with August dummy and six-parameter block-diagonal contrast matrix; no import of production estimators',
             'checks_passed':len(AUDIT),'common_sample_counts':common_counts,
             'independent_region_SE_pp':right.tolist(),'incorrectly_aligned_region_replicates_SE_pp_for_diagnostic_only':wrong.tolist(),
             'missing_parent_group_warning':'QCN has only 3/1 eligible A/C students by month; TAP 0/5. Zero or tiny cells do not support credible inference. A mechanical zero BRR variance in a constant tiny cell is not evidence of certainty.',
             'response_N_logic':'Latest source counts valid commercial answers directly, independently of grade. Current focal A/C sample has no grade missingness.',
             'scope':'Numerical and preservation audit only; does not validate causal exclusion restriction, institutional randomization, or missing-school selection.'}
    pd.DataFrame(AUDIT).to_csv(OUT/'independent_audit_checks.csv',index=False)
    (OUT/'independent_audit_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
