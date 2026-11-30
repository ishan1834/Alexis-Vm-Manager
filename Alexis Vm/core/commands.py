import re

def parse_command(text):
    s=text.strip();l=s.casefold()
    if not s:return {'action':'empty'}
    if l in ('help','commands'):return {'action':'help'}
    if l in ('status','show status','show memory','memory status'):return {'action':'status'}
    if l in ('show fragmentation','fragmentation','analyze fragmentation'):return {'action':'fragmentation'}
    if l in ('show largest free block','largest free block'):return {'action':'largest'}
    if l in ('compact','compact memory','defragment memory','defragment'):return {'action':'compact'}
    if l in ('reset','reset memory','clear sandbox'):return {'action':'reset'}
    m=re.match(r'^(?:allocate|alloc|reserve)\s+(\d+)\s*(?:mib|mb)?\s+(?:for\s+)?(.+)$',s,re.I)
    if m:return {'action':'allocate','size':int(m.group(1)),'name':m.group(2).strip()}
    m=re.match(r'^(?:allocate|alloc|reserve)\s+(.+?)\s+(\d+)\s*(?:mib|mb)?$',s,re.I)
    if m:return {'action':'allocate','name':m.group(1).strip(),'size':int(m.group(2))}
    m=re.match(r'^(?:free|release|deallocate)\s+(.+)$',s,re.I)
    if m:return {'action':'free','name':m.group(1).strip()}
    return {'action':'unknown','original':s}
