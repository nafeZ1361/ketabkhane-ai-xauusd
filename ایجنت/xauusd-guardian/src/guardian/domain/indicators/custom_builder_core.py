"""Reusable numeric primitives translated from Pine DIY Builder."""
from __future__ import annotations
from math import sqrt, floor, isfinite
from statistics import mean
from typing import Sequence

def _finite(values, name="values", allow_none=False):
    for i, value in enumerate(values):
        if value is None and allow_none:
            continue
        if not isinstance(value, (int, float)) or not isfinite(float(value)):
            raise ValueError(f"{name}[{i}] must be finite")

def sma(v:Sequence[float],n:int):
    if n<1: raise ValueError("period must be positive")
    return [None if i+1<n else mean(v[i+1-n:i+1]) for i in range(len(v))]
def ema(v:Sequence[float],n:int):
    if n<1: raise ValueError("period must be positive")
    out=[None]*len(v)
    if len(v)<n:return out
    x=mean(v[:n]);out[n-1]=x;k=2/(n+1)
    for i in range(n,len(v)): x+=(v[i]-x)*k;out[i]=x
    return out
def rma(v:Sequence[float],n:int):
    if n<1: raise ValueError("period must be positive")
    out=[None]*len(v)
    if len(v)<n:return out
    x=mean(v[:n]);out[n-1]=x
    for i in range(n,len(v)): x=((n-1)*x+v[i])/n;out[i]=x
    return out
def wma(v:Sequence[float],n:int):
    if n<1: raise ValueError("period must be positive")
    d=n*(n+1)/2;out=[None]*len(v)
    for i in range(n-1,len(v)): out[i]=sum((j+1)*x for j,x in enumerate(v[i+1-n:i+1]))/d
    return out
def vwma(v:Sequence[float],vol:Sequence[float],n:int):
    if len(v)!=len(vol): raise ValueError("values and volumes length mismatch")
    if n<1: raise ValueError("period must be positive")
    out=[None]*len(v)
    for i in range(n-1,len(v)):
        w=vol[i+1-n:i+1];d=sum(w);out[i]=None if d==0 else sum(x*q for x,q in zip(v[i+1-n:i+1],w))/d
    return out
def hma(v:Sequence[float],n:int):
    n=max(2,n);half=max(1,n//2);root=max(1,int(sqrt(n)))
    a,b=wma(v,half),wma(v,n);d=[0 if x is None or y is None else 2*x-y for x,y in zip(a,b)]
    first=next((i for i,(x,y) in enumerate(zip(a,b)) if x is not None and y is not None),len(v))
    out=wma(d,root)
    return [None if i<first+root-1 else x for i,x in enumerate(out)]
def moving_average(v:Sequence[float],n:int,kind:str,volumes:Sequence[float]|None=None):
    k=kind.upper()
    if k=="SMA":return sma(v,n)
    if k=="EMA":return ema(v,n)
    if k=="RMA":return rma(v,n)
    if k=="WMA":return wma(v,n)
    if k=="HMA":return hma(v,n)
    if k=="VWMA":
        if volumes is None:raise ValueError("VWMA requires volumes")
        return vwma(v,volumes,n)
    raise ValueError(f"unsupported moving average: {kind}")
def conditional_ema(v:Sequence[float|None],cond:Sequence[bool],n:int):
    if len(v)!=len(cond):raise ValueError("length mismatch")
    if n<1:raise ValueError("period must be positive")
    out=[];x=None;k=2/(n+1)
    for a,on in zip(v,cond):
        if on and a is not None:x=a if x is None else x+k*(a-x)
        out.append(x)
    return out
def conditional_sma(v:Sequence[float],cond:Sequence[bool],n:int):
    if len(v)!=len(cond):raise ValueError("length mismatch")
    if n<1:raise ValueError("period must be positive")
    samples=[];out=[]
    for x,on in zip(v,cond):
        if on:
            samples.append(x)
            if len(samples)>n:samples.pop(0)
        out.append(None if not samples else mean(samples))
    return out
def conditional_stdev(v:Sequence[float],cond:Sequence[bool],n:int):
    a=conditional_sma([x*x for x in v],cond,n);b=conditional_sma(v,cond,n);out=[]
    for x,y in zip(a,b):
        if x is None or y is None:out.append(None)
        else:
            z=x-y*y
            if z < -1e-12:raise ArithmeticError("negative variance")
            out.append(sqrt(max(0,z)))
    return out
def true_range(h:Sequence[float],l:Sequence[float],c:Sequence[float]):
    if not(len(h)==len(l)==len(c)):raise ValueError("OHLC length mismatch")
    _finite(h,"highs");_finite(l,"lows");_finite(c,"closes")
    out=[]
    for i,(x,y) in enumerate(zip(h,l)):
        if x<y:raise ValueError("high below low")
        out.append(x-y if i==0 else max(x-y,abs(x-c[i-1]),abs(y-c[i-1])))
    return out
def range_size(*,closes,highs,lows,quantity,scale,period,mintick,pointvalue):
    if not(len(closes)==len(highs)==len(lows)):raise ValueError("OHLC length mismatch")
    if not all(isfinite(float(x)) for x in (quantity,mintick,pointvalue)) or quantity<0 or period<1 or mintick<=0 or pointvalue<=0:raise ValueError("invalid range-size parameters")
    tr=true_range(highs,lows,closes);atr=conditional_ema(tr,[True]*len(tr),period)
    ch=[None]+[abs(closes[i]-closes[i-1]) for i in range(1,len(closes))]
    ac=conditional_ema(ch,[True]*len(ch),period);sd=conditional_stdev(closes,[True]*len(closes),period)
    out=[]
    for i,c in enumerate(closes):
        k=scale.lower()
        x=quantity*.0001 if k=="pips" else quantity*pointvalue if k=="points" else c*quantity/100 if k in {"% of price","percent of price"} else None if k=="atr" and atr[i] is None else quantity*atr[i] if k=="atr" else None if k=="average change" and ac[i] is None else quantity*ac[i] if k=="average change" else None if k=="standard deviation" and sd[i] is None else quantity*sd[i] if k=="standard deviation" else quantity*mintick if k=="ticks" else quantity
        out.append(x)
    return out
def range_filter(highs,lows,ranges,*,filter_type="Type 1",smooth_period=1,smooth=True,average_filter=False,average_period=1):
    if not(len(highs)==len(lows)==len(ranges)):raise ValueError("series length mismatch")
    _finite(highs,"highs");_finite(lows,"lows");_finite(ranges,"ranges",allow_none=True)
    if filter_type not in {"Type 1","Type 2"}:raise ValueError("unknown filter type")
    sm=conditional_ema([0 if x is None else x for x in ranges],[x is not None for x in ranges],smooth_period)
    selected_ranges=sm if smooth else ranges
    f=None;raw=[];up=[];lo=[]
    for h,l,rr,ss in zip(highs,lows,ranges,selected_ranges):
        r=ss if ss is not None else rr
        if f is None:f=(h+l)/2
        prev=f
        if r is not None:
            if r<=0:raise ValueError("range must be positive")
            if filter_type=="Type 1":
                if h-r>prev:f=h-r
                if l+r<prev:f=l+r
            else:
                if h>=prev+r:f=prev+floor(abs(h-prev)/r)*r
                if l<=prev-r:f=prev-floor(abs(l-prev)/r)*r
        raw.append(f);up.append(None if r is None else f+r);lo.append(None if r is None else f-r)
    if not average_filter:return up,lo,raw
    changed=[False]+[raw[i]!=raw[i-1] for i in range(1,len(raw))]
    return (conditional_ema(up,changed,average_period),conditional_ema(lo,changed,average_period),conditional_ema(raw,changed,average_period))
