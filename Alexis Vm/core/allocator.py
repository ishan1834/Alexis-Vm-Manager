from dataclasses import dataclass
from time import time

@dataclass
class Block:
    name: str
    size: int
    start: int
    created: float = 0.0

class MemoryAllocator:
    STRATEGIES = ('First Fit','Best Fit','Worst Fit')
    def __init__(self, capacity=4096, strategy='First Fit'):
        if int(capacity)<=0: raise ValueError('Capacity must be positive.')
        if strategy not in self.STRATEGIES: raise ValueError('Unknown strategy.')
        self.capacity=int(capacity); self.strategy=strategy; self.allocations=[]; self.events=['Simulation initialized.']
    def occupied(self): return sorted(self.allocations,key=lambda b:b.start)
    def free_intervals(self):
        out=[];cur=0
        for b in self.occupied():
            if b.start>cur: out.append((cur,b.start-cur))
            cur=b.start+b.size
        if cur<self.capacity:out.append((cur,self.capacity-cur))
        return out
    def _place(self,size):
        choices=[(s,n) for s,n in self.free_intervals() if n>=size]
        if not choices:return None
        if self.strategy=='Best Fit':return min(choices,key=lambda x:x[1])[0]
        if self.strategy=='Worst Fit':return max(choices,key=lambda x:x[1])[0]
        return choices[0][0]
    def allocate(self,name,size):
        name=str(name).strip();size=int(size)
        if not name or size<=0:raise ValueError('Process name and positive size are required.')
        if size>self.capacity:raise ValueError('Request exceeds pool capacity.')
        if any(b.name.casefold()==name.casefold() for b in self.allocations):raise ValueError('A process with that name already exists.')
        start=self._place(size)
        if start is None:raise MemoryError('No contiguous free block can satisfy this request. Try compaction if total free memory is sufficient.')
        self.allocations.append(Block(name,size,start,time()));self.events.append(f'Allocated {name}: {size} MiB at address {start}.');self.check();return start
    def free(self,name):
        b=next((b for b in self.allocations if b.name.casefold()==str(name).strip().casefold()),None)
        if b is None:raise KeyError(f'Process {name!r} was not found.')
        self.allocations.remove(b);self.events.append(f'Released {b.name}: {b.size} MiB.');self.check();return b.size
    def compact(self):
        cursor=0;moves=[]
        for b in self.occupied():
            old=b.start
            if old!=cursor:moves.append({'name':b.name,'from':old,'to':cursor});b.start=cursor
            cursor+=b.size
        self.events.append(f'Compaction complete. {len(moves)} allocation(s) relocated.');self.check();return moves
    def reset(self):self.allocations=[];self.events.append('Memory pool reset.')
    @property
    def used(self):return sum(b.size for b in self.allocations)
    @property
    def free_capacity(self):return self.capacity-self.used
    @property
    def largest_free(self):return max((n for _,n in self.free_intervals()),default=0)
    @property
    def utilization(self):return self.used/self.capacity
    @property
    def fragmentation(self):return 0 if self.free_capacity==0 else 1-self.largest_free/self.free_capacity
    def check(self):
        cur=0;names=set()
        for b in self.occupied():
            if b.name.casefold() in names:raise AssertionError('Duplicate process name')
            names.add(b.name.casefold())
            if b.size<=0 or b.start<cur or b.start+b.size>self.capacity:raise AssertionError('Overlap or out-of-bounds block')
            cur=b.start+b.size
        if self.used>self.capacity:raise AssertionError('Memory overallocated')
        return True
    def snapshot(self):
        return {'capacity_mib':self.capacity,'strategy':self.strategy,'allocations':[{'name':b.name,'size_mib':b.size,'start_mib':b.start} for b in self.occupied()], 'free_intervals':[{'start_mib':s,'size_mib':n} for s,n in self.free_intervals()], 'used_mib':self.used,'free_mib':self.free_capacity,'utilization':self.utilization,'largest_free_mib':self.largest_free,'external_fragmentation':self.fragmentation}
