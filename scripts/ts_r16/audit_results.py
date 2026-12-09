"""Rebuild the registered tables in a new directory and verify the published workbooks."""
import argparse
from collections import Counter
import csv
import json
import math
import statistics
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from results import WHOLE_PANELS, PANELS, ROOT, sha
from workbooks import TEMPLATE_SHA, measured_cells, verify


def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def audit_decoder_timing(directory, frames):
    trials = read_csv(directory/'trials.csv')
    summary = json.loads((directory/'summary.json').read_text())
    stored = {int(r['qp']):r for r in read_csv(directory/'per_qp.csv')}
    base,test = summary['anchor'],summary['test']
    order = (base,test,test,base,test,base,base,test)
    if len(trials)!=32 or summary['matched_pictures']!=len(trials)*frames:
        raise ValueError(f'wrong timing sample size {directory}')
    sums = [0.0,0.0]
    for q in (22,27,32,37):
        rows = [r for r in trials if int(r['qp'])==q]
        if [(r['mode'],int(r['order']),int(r['matched_pocs'])) for r in rows]!=[(m,i+1,frames) for i,m in enumerate(order)]:
            raise ValueError(f'unbalanced decoder timing {directory}')
        for i,mode in enumerate((base,test)):
            median = statistics.median(float(r['decoder_cpu_s']) for r in rows if r['mode']==mode)
            key = 'anchor_median_s' if i==0 else 'test_median_s'
            if median!=float(stored[q][key]):
                raise ValueError(f'wrong per-QP timing {directory}')
            sums[i]+=median
    if not math.isclose(100*sums[1]/sums[0],summary['ratio_pct'],abs_tol=1e-10):
        raise ValueError(f'decoder timing ratio {directory}')
    return dict(trials=len(trials),matched_pictures=summary['matched_pictures'],
                ratio_pct=summary['ratio_pct'],trials_sha256=sha(directory/'trials.csv'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT/'docs/experiments/results/r16_spatial')
    parser.add_argument('--runs', type=Path, default=ROOT/'runs/ts_amp')
    parser.add_argument('--template', type=Path, default=ROOT.parent/'HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201/JVET-hhi_anchor_bugfix_20261201.xlsm')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() or sha(args.template) != TEMPLATE_SHA:
        raise ValueError('use a new output and the registered reference template')
    unique, files, books = {}, {}, {}
    source = ROOT/'scripts/ts_r16'

    def compare(original, rebuilt):
        if sha(original) != sha(rebuilt):
            raise ValueError(f'published table differs from recomputation: {original}')
        files[str(original.relative_to(args.results))] = sha(original)

    def run(name, *arguments):
        subprocess.run([sys.executable, source/name, *arguments], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for phase in PANELS:
            panel = args.results/phase
            copy = temp/phase
            run('results.py', phase, '--runs', args.runs, '--binaries', args.runs, '--out', copy)
            for path in copy.iterdir():
                compare(panel/path.name, path)
            points = read_csv(copy/'rd_points.csv')
            for row in points:
                if row['status'] != 'measured' or row['frames'] != row['md5_pocs']:
                    raise ValueError(f'unverified point {row["result"]}')
                identity = {k: v for k, v in row.items() if k != 'phase'}
                if unique.setdefault(row['result'], identity) != identity:
                    raise ValueError(f'conflicting reuse of raw measurement {row["result"]}')
            if phase in WHOLE_PANELS:
                run('windows.py', '--results', copy, '--runs', args.runs, '--out', copy/'windows')
                for path in (copy/'windows').iterdir():
                    compare(panel/'windows'/path.name, path)
                run('picture_differences.py','--panel',copy,'--runs',args.runs,'--out',copy/'picture_differences')
                for path in (copy/'picture_differences').iterdir():
                    compare(panel/'picture_differences'/path.name,path)
                sequence, _ = WHOLE_PANELS[phase]
                for mode,_,_ in PANELS[phase][2]:
                    expected = measured_cells((r for r in points if r['mode'] == mode), args.runs)
                    book = args.runs/'formal_workbooks'/phase/f'{mode}_{sequence}_D_LB.xlsm'
                    verify(book, args.template, expected)
                    books[str(book.relative_to(args.runs))] = sha(book)
        for script, name, extra in (
                ('formal_summary.py', 'formal_summary.csv', []),
                ('operating_points.py', 'working_point_halves.csv', ['prefix3','transfer3','lb150','bubbles250'])):
            run(script, *extra, '--results', temp, '--out', temp/name)
            compare(args.results/name, temp/name)
        recovered = 'restarted_prefixes.csv'
        run('recovery_check.py', '--interrupted', args.runs/'interrupted_before_1657',
            '--runs', args.runs, '--out', temp/recovered)
        compare(args.results/recovered, temp/recovered)
        second = 'restarted_prefixes_1921.csv'
        run('recovery_check.py','--interrupted',args.runs/'interrupted_before_1921',
            '--runs',args.runs,'--out',temp/second)
        compare(args.results/second,temp/second)
        recovered_1019='restarted_prefixes_1019.csv'
        run('recovery_check.py','--interrupted',args.runs/'interrupted_before_1019',
            '--runs',args.runs,'--out',temp/recovered_1019)
        compare(args.results/recovered_1019,temp/recovered_1019)

        def check_derived(script, name, extra):
            dest=temp/name
            run(script,*extra,'--out',dest)
            for file in dest.iterdir():
                compare(args.results/name/file.name,file)

        re1=args.runs/'re1_received_1824'
        check_derived('precision.py','precision',['--reports',re1,'--results',temp,'--runs',args.runs,
            '--rank',args.results/'re1_received_ce/complete_ce_60.csv'])
        check_derived('ce_complexity.py','ce_complexity',['--next10',args.runs/'next10_received_1851',
            '--re1',re1,'--re2',args.runs/'re2_received_1851/rd-points.csv'])
        check_derived('parent_masks.py','parent_masks',['--reports',re1,'--registered',args.results/'re1_halves'])
        check_derived('parent_dominance.py','dominance_ce',['--reports',re1])
        for scope,panel in (('dev3','dev_pps_r8_3'),('race150','pps_r8_race150')):
            check_derived('parent_dominance.py','dominance_'+scope,['--panel',temp/panel,'--runs',args.runs])
            proof=['--parent-check',args.results/'pps_r8_full_verification.json'] if scope=='race150' else []
            check_derived('mask_transfer.py','mask_'+scope,['--panel',temp/panel,'--training',temp/'parent_masks','--runs',args.runs,*proof])
        for scope in ('dev','independent','race150'):
            capture='group_parents_'+scope
            check_derived('group_memory.py','group_memory_'+scope,['--source',args.results/capture/'identity.json',
                '--transcript',args.runs/capture/'replay.txt'])
        check_derived('sparse_sign.py','sparse_sign_dev',['--panel',temp/'incumbent3',
            '--decoder',args.runs/'sparse_sign_binary/DecoderApp','--runs',args.runs,'--raw',args.runs/'sparse_sign_dev'])
        for length in ('short','full'):
            check_derived('pps12_compare.py','pps12_vs_parents_'+length,[length,'--results',args.results,'--runs',args.runs])
        native_gate='pps12_bubbles250/equivalence.json'
        run('pps12_full.py','bubbles','--results',temp,'--runs',args.runs,'--out',temp/native_gate)
        compare(args.results/native_gate,temp/native_gate)
        check_derived('pps12_full.py','pps12_ce_high',['ce','--results',args.results,'--runs',args.runs,
            '--reports',re1,'--raw',args.runs/'pps12_ce_cross'])
        for row in read_csv(temp/'pps12_ce_high/native_rd_points.csv'):
            if row['result'] in unique or int(row['frames'])!=int(row['md5_pocs']):
                raise ValueError('invalid fresh high-QP measurement')
            unique[row['result']]={k:v for k,v in row.items() if k!='phase'}
        high_rows=read_csv(temp/'pps12_ce_high/native_rd_points.csv')
        for mode in ('current','r16_median_pps32'):
            expected=measured_cells([r for r in high_rows if r['mode']==mode],args.runs)
            book=args.runs/'formal_workbooks/pps12_ce_high'/f'{mode}_CE_high_LB.xlsm'
            verify(book,args.template,expected)
            books[str(book.relative_to(args.runs))]=sha(book)
        for scope in ('dev','race150'):
            capture='group_parents_'+scope
            check_derived('within_group.py','within_group_'+scope,['--source',args.results/capture/'identity.json',
                '--raw',args.runs/capture])

        for tag,panel in (('dev','incumbent3'),('independent','independent_sparse9'),('race150','pps_r8_race150')):
            name='quant_budget_chosen_'+tag
            check_derived('quant_budget_streams.py',name,['replay','--panel',temp/panel,
                '--probe',args.runs/'quant_budget_dec_2154','--raw',args.runs/name,'--runs',args.runs])
        check_derived('quant_budget.py','quant_budget_dev',['report','--raw',args.runs/'quant_budget_dev',
            '--probe',args.runs/'quant_budget_probe_2152','--runs',args.runs])
        for name,panel,modes in (('cf2_state_dev','incumbent3',('current','r8_minimax')),
                                  ('cf2_changed_dev','dev_cf2_3',('current_cf2','r8_minimax_cf2')),
                                  ('suffix_changed_dev','dev_suffix_cf2_3',('current_suffix_cf2','r8_minimax_suffix_cf2')),
                                  ('cf2_state_race150','pps_r8_race150',('current','r8_minimax'))):
            check_derived('cf2_verify.py',name,['verify','--panel',temp/panel,'--modes',*modes,
                '--probe',args.runs/'cf2_reader_2206','--raw',args.runs/name,'--runs',args.runs])
        check_derived('cf2_price.py','cf2_trial_prices',['report','--panel',temp/'dev_cf2_3',
            '--probe',args.runs/'cf2_score_observer_2224','--raw',args.runs/'cf2_score_trials','--runs',args.runs])
        for tag in ('dev','race150'):
            original='cf2_state_'+tag
            check_derived('suffix_cut.py','suffix_cut_'+tag,['--source',temp/original/'identity.json',
                '--raw',args.runs/original])
            check_derived('suffix_cut.py','rank_cut_'+tag,['--rank-price','--source',temp/original/'identity.json',
                '--raw',args.runs/original])
        check_derived('cf2_price.py','suffix_trial_prices',['report','--second-pass','--panel',temp/'incumbent3',
            '--probe',args.runs/'suffix_price_probe_2234','--raw',args.runs/'suffix_score_trials','--runs',args.runs])
        for tag,states in (('dev','cf2_state_dev'),('race150','cf2_state_race150'),('changed','suffix_changed_dev')):
            prices=['--prices',temp/'suffix_trial_prices'] if tag=='dev' else []
            check_derived('suffix_native.py','suffix_native_'+tag,['report','--source',temp/states/'identity.json',
                '--raw',args.runs/states,'--probe',args.runs/'suffix_native_v12',*prices])
        check_derived('cf2_owner.py','cf2_owner_dev',['report','--panel',temp/'dev_cf2_3','--runs',args.runs,
            '--probe',args.runs/'cf2_owner_probe','--raw',args.runs/'cf2_owner_cases'])
        for tag,panel in (('dev','incumbent3'),('independent','independent_sparse9'),('race150','pps_r8_race150')):
            check_derived('rice_tail.py','rice_tail_'+tag,['verify','--panel',temp/panel,'--probe',args.runs/'rice_tail_probe_2329',
                          '--raw',args.runs/('rice_tail_events_'+tag),'--runs',args.runs])
            check_derived('rice_codes.py','rice_codes_'+tag,['report','--source',temp/('rice_tail_'+tag)/'identity.json',
                          '--probe',args.runs/'rice_codes_2337','--raw',args.runs/('rice_tail_events_'+tag)])
        for tag,panel in (('dev','dev_cf2_3'),('held','held_cf2_9')):
            check_derived('cf2_onset.py','cf2_onset_'+tag,['--panel',temp/panel,
                '--race',temp/'pps_r8_race150','--runs',args.runs])
            name='cf2_cross_'+tag+'.json'
            run('cf2_release.py','--panel',temp/panel,'--raw',args.runs/('cf2_cross_'+tag),
                '--runs',args.runs,'--out',temp/name)
            compare(args.results/name,temp/name)
        check_derived('cf2_onset.py','suffix_onset_dev',['--suffix','--panel',temp/'dev_suffix_cf2_3',
            '--race',temp/'pps_r8_race150','--runs',args.runs])
        name='suffix_cross_dev.json'
        run('cf2_release.py','--suffix','--panel',temp/'dev_suffix_cf2_3','--raw',args.runs/'suffix_cross_dev',
            '--runs',args.runs,'--out',temp/name)
        compare(args.results/name,temp/name)

    timing = {}
    for panel,directories in (('lb150',('timing','timing_original_current')),
            ('bubbles250',('timing','timing_original_current')),
            ('pps_r8_race150',('timing_vs_current','timing_vs_r8_minimax','timing_exact_parent')),
            ('pair_exact_race150',('timing',)), ('pps12_bubbles250',('timing_vs_current',))):
        for directory in directories:
            timing_path = panel+'/'+directory
            timing[timing_path] = audit_decoder_timing(args.results/timing_path, WHOLE_PANELS[panel][1])

    frames = Counter(int(r['frames']) for r in unique.values())
    report = dict(distinct_measurements=len(unique), measurements_by_frames=dict(sorted(frames.items())),
                  matched_original_pictures=sum(n*f for f,n in frames.items()),
                  paired_encoder_cpu_hours=sum(float(r['enc_cpu_s']) for r in unique.values())/3600,
                  matched_tables=files, interleaved_decoder_timings=timing, checked_template_sha256=TEMPLATE_SHA, checked_workbooks=books)
    with args.out.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main()
