"""Separate official panels, local research priorities and diagnostic footage."""
from pathlib import Path
import re

from ts_fixed_workbook_analysis import CLASSES
from ts_r20_window import ROOT

RA_CLASS_A=('Tango2','FoodMarket4','Campfire','CatRobot','DaylightRoad2','ParkRunning3')
GROUPS={**CLASSES,**dict.fromkeys(RA_CLASS_A,'A')}
OFFICIAL={'RA':'ABC','LB':'BCE'}
PRIMARY={'RA':'C','LB':'CE'}
SIZES={'RA':15,'LB':12}
LOCAL={'RA':'BC','LB':'BCE'}


def roster(kind):
    names={s:g for s,g in GROUPS.items() if g in OFFICIAL[kind]}
    if len(names)!=SIZES[kind]:raise ValueError('different class/sequence manifest')
    return names


def role(kind,name):
    g=GROUPS[name]
    if g=='D':return 'reference_only'
    if g not in OFFICIAL[kind]:raise ValueError('class outside the test panel')
    if g not in LOCAL[kind]:return 'final_only'
    return 'primary' if g in PRIMARY[kind] else 'supplementary'


def validate_roster(kind):
    # The RA INI comments out its full-size A/B jobs. Read its manifest
    # without enabling, scheduling or mutating those jobs.
    folder=ROOT/'scripts/HHI测试cfg'/(kind+'eu')
    cfg=folder/('Config'+kind+'.ini')
    listed=set(re.findall(r'^\s*#?\s*\[(\w+)\]',cfg.read_text(),re.M))
    names=roster(kind)
    if set(names)-listed:raise ValueError('sequence missing from '+str(cfg))
    for name in names:
        if not (folder/'cfg/per-sequence'/(name+'.cfg')).is_file():raise ValueError(name)
    return names


def eligible(kind,name):
    return GROUPS[name] in OFFICIAL[kind]
