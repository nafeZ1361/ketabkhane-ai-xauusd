"""Pure signal composition for the DIY builder backtest adapter."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Mapping,Sequence
@dataclass(frozen=True,slots=True)
class BuilderSignal:
    index:int
    direction:str
    leading_count:int
def compose_signals(*,leading_long:Sequence[bool],leading_short:Sequence[bool],confirmations:Mapping[str,tuple[Sequence[bool],Sequence[bool]]],enabled_confirmations:Sequence[str]=(),signal_expiry:int=3,alternate_signal:bool=True):
    n=len(leading_long)
    if len(leading_short)!=n:raise ValueError("leading length mismatch")
    if signal_expiry<1:raise ValueError("signal_expiry must be positive")
    if len(set(enabled_confirmations))!=len(enabled_confirmations):raise ValueError("duplicate filter")
    for name in enabled_confirmations:
        if name not in confirmations:raise ValueError(f"missing confirmation: {name}")
    for name,(a,b) in confirmations.items():
        if len(a)!=n or len(b)!=n:raise ValueError(f"confirmation length mismatch: {name}")
    lc=sc=state=0;out=[]
    for i in range(n):
        lc=lc+1 if leading_long[i] else 0;sc=sc+1 if leading_short[i] else 0
        long=bool(leading_long[i]) and lc<=signal_expiry
        short=bool(leading_short[i]) and sc<=signal_expiry
        for name in enabled_confirmations:
            a,b=confirmations[name];long=long and bool(a[i]);short=short and bool(b[i])
        if alternate_signal:
            emit_l=long and state==-1;emit_s=short and state==1
        else:emit_l,emit_s=long,short
        if emit_l and emit_s:raise ValueError(f"simultaneous directions at {i}")
        if emit_l:out.append(BuilderSignal(i,"LONG",lc))
        elif emit_s:out.append(BuilderSignal(i,"SHORT",sc))
        if long:state=1
        elif short:state=-1
    return out
