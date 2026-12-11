"""Select the pre-R66 source arms that are actually compiled by the Current entropy probes."""
import re


def current_cpp(src):
    stack=[];visible=True;out=[]
    for line in src.splitlines(keepends=True):
        op=re.match(r'^\s*#\s*(if|ifdef|ifndef|else|elif|endif)\b(.*)',line)
        if op:
            tag,condition=op[1],op[2].strip()
            if tag in ('if','ifdef','ifndef'):
                controlled=tag=='if' and condition=='JVET_BJUT_TS_R66'
                stack.append((visible,controlled))
                if controlled:visible=False;continue
            elif tag in ('else','elif') and stack and stack[-1][1]:
                if tag!='else':raise ValueError('unsupported R66 preprocessor alternative')
                visible=stack[-1][0];continue
            elif tag=='endif' and stack:
                old,controlled=stack.pop()
                if controlled:visible=old;continue
        if visible:out.append(line)
    if stack:raise ValueError('unbalanced native source guards')
    return ''.join(out)
