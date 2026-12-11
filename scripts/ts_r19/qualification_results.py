"""Reconcile the deployable encoder with the frozen Current-only research and the functional streams."""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path

from verify_release import DATA, RAW, ALL_CASES, account, pictures, reference, sha, validate_shadow
from results import write_csv


def receipt(folder,role,mask,case,release):
    seq,start,q=ALL_CASES[case]
    base=folder/f'{role}_m{mask}'/f'{seq}_s{start}_q{q}'
    row=json.loads((base/'ok.json').read_text())
    if (row['encoder']!=release['encoder'] or row['role']!=role or row['mask']!=mask or
            row['case']!=case or row['frames']!=32):
        raise ValueError('wrong verification identity')
    ref,decoder=reference(ALL_CASES[case])
    if row['anchor']!=ref['stream_sha'] or row['decoder']!=sha(decoder):
        raise ValueError('different reference or original decoder')
    logs=base/row['attempt']
    local={}
    for kind in ('encode','decode'):
        p=logs/f'{kind}.log.gz'
        if sha(p)!=row[kind+'_log']:raise ValueError('changed validation log')
        with gzip.open(p,'rt') as stream:local[kind]=stream.read()
    h=pictures(local['encode'],32,False)
    if pictures(local['decode'],32,True)!=h:raise ValueError('native reconstruction mismatch')
    anchor_text=Path(ref['result']).with_suffix('.encode.log').read_text()
    same=row['stream']==row['anchor']
    if row['matched_bytes']!=same:raise ValueError('inconsistent stream receipt')
    if role in ('shadow','off') and (not same or h!=pictures(anchor_text,32,False)):
        raise ValueError('observer or disabled mode changed a reference')
    if role in ('timed','apply') and sha(logs/'stream.bin')!=row['stream']:
        raise ValueError('changed test stream')
    if role in ('shadow','apply'):
        if account(local['encode'])!=row['stats']:raise ValueError('native totals differ')
    if role=='shadow':
        if (validate_shadow(ALL_CASES[case],mask,row['stats'])!=row['agreement'] or
                not row['trace_requested'] or not row['lean']):
            raise ValueError('unverified shadow')
    return row


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,default=RAW/'validation')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--shadow-only',action='store_true')
    args=p.parse_args()
    if args.out.exists():p.error('use a new verification directory')
    protocol=DATA/'r19_owner'
    rel=json.loads((protocol/'release.json').read_text())
    selection=json.loads((protocol/'selection.json').read_text())
    if selection['chosen']!=rel['mask'] or sha(protocol/'selection.json')!=rel['selection']:
        raise ValueError('chosen mask changed')
    points=[];logs=[];timing=[]
    original_decoder=json.loads((DATA/'r17_binary/windows.json').read_text())['anchor_programs']['DecoderApp']
    scope_rows=defaultdict(list)
    for idx in [0,1,6,7,16,17,18,19]:
        group='development' if idx<16 else 'independent'
        row=receipt(args.folder,'shadow',rel['mask'],idx,rel)
        if row['decoder']!=original_decoder:raise ValueError('different Current decoder')
        key=dict(split=group,sequence=row['sequence'],start=row['start'],qp=row['qp'])
        logs.append(dict(**key,case=idx,anchor=row['anchor'],output=row['stream'],encode_sha=row['encode_log'],
                         decode_sha=row['decode_log'],level_check=row['lean']['CheckLattice.lean']['verified'],
                         decision_check=row['lean']['CheckOfferSet.lean']['verified'],agreement=row['agreement'],
                         shadow_cpu_s=row['encoder_cpu_s'],decoder_cpu_s=row['decoder_cpu_s']))
        for scope,x in row['stats'].items():
            points.append(dict(**key,scope=scope,**x))
            for seq in (row['sequence'],'pooled'):
                scope_rows[group,scope,seq].append(x)
    summary=[]
    for (group,scope,seq),rows in sorted(scope_rows.items()):
        sums={k:sum(r[k] for r in rows) for k in ['calls','plans','parent','identity','local','children','base_bits','gain_bits']}
        summary.append(dict(split=group,scope=scope,sequence=seq,points=len(rows),
                            **sums,delta_pct=-100*sums['gain_bits']/sums['base_bits']))
    if not args.shadow_only:
        for idx in (16,17):
            off=receipt(args.folder,'off',0,idx,rel)
            timed=receipt(args.folder,'timed',rel['mask'],idx,rel)
            applied=receipt(args.folder,'apply',rel['mask'],idx,rel)
            if (timed['stream']!=applied['stream'] or timed['matched_bytes'] or
                    applied['stats']['issued']['identity']+applied['stats']['issued']['children']<=0):
                raise ValueError('apply did not change a verified stream, or statistics changed it')
            timing.append(dict(sequence=timed['sequence'],start=timed['start'],qp=timed['qp'],frames=32,
                          original_stream=off['stream'],candidate_stream=timed['stream'],stats_stream=applied['stream'],
                          off_enc_cpu_s=off['encoder_cpu_s'],apply_enc_cpu_s=timed['encoder_cpu_s'],
                          enc_ratio_pct=100*timed['encoder_cpu_s']/off['encoder_cpu_s'],
                          off_dec_cpu_s=off['decoder_cpu_s'],apply_dec_cpu_s=timed['decoder_cpu_s'],
                          dec_ratio_pct=100*timed['decoder_cpu_s']/off['decoder_cpu_s'],
                          applied_selected=applied['stats']['issued']['identity']+applied['stats']['issued']['children']))
    args.out.mkdir(parents=True)
    write_csv(args.out/'points.csv',points)
    write_csv(args.out/'grouped.csv',summary)
    write_csv(args.out/'receipts.csv',logs)
    if timing:write_csv(args.out/'functional.csv',timing)
    info=dict(encoder=rel['encoder'],decoder=original_decoder,mask=rel['mask'],shadow_programs=8,
              shadow_pictures=256,full_sequence_runs=0,eligible=sum(r['calls'] for r in points if r['scope']=='eligible'),
              issued=sum(r['calls'] for r in points if r['scope']=='issued'),functional_pairs=len(timing),
              independently_passed=all(r['gain_bits']>0 for r in points if r['split']=='independent'),
              formal_bd_status='user full-frame validation pending')
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)


if __name__=='__main__':
    main()
