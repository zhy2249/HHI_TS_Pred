import csv
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))
def counts(a,cols):
    return [sum(int(u[c]) for u in a) for c in cols.split()]
if __name__=='__main__':
    swaps=read('swaps')
    cols='n dual same geometrical cancel sat_cancel fixed_same only_fixed within2 late'
    print(cols)
    for k in ['all','02','13','22','37','main','hold','RaceHorsesC','FourPeople','first','later']:
        for h in (['all','1','2-4','5+'] if k in ['all','02','13'] else ['all']):
            a=[u for u in swaps if (k in ('all',u['pair'],u['qp'],u['scope'],'first' if u['frame']=='0' else 'later') or ('_'+k+'_') in u['case']) and (h in ('all',u['h']))]
            print(k,h,*counts(a,cols))
    br=read('bridges')
    cols='n mid_nz index_sq same geometric fixed_same group4 same4 outer_diff cert dc_cert non_dc_cert geom_cert'
    print(cols)
    for k in ['all','01','12','22','37','main','hold','RaceHorsesC','FourPeople','first','later']:
        for h in (['all','1','2-4','5+'] if k in ['all','01','12'] else ['all']):
            a=[u for u in br if (k in ('all',u['pair'],u['qp'],u['scope'],'first' if u['frame']=='0' else 'later') or ('_'+k+'_') in u['case']) and (h in ('all',u['h']))]
            print(k,h,*counts(a,cols))
    cell=read('cells')
    cols=' '.join(list(cell[0])[4:]);print(cols)
    for k in ['all','22','37','main','hold','RaceHorsesC','FourPeople','first','later']:
        a=[u for u in cell if (k in ('all',u['qp'],u['scope'],'first' if u['frame']=='0' else 'later') or ('_'+k+'_') in u['case'])]
        print(k,*counts(a,cols))
