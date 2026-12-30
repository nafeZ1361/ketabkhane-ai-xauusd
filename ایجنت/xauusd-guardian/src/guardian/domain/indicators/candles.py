"""Source-faithful, closed-bar candle-pattern evaluator.

Legacy signed-body expressions are intentionally preserved; see the port audit.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Sequence
from math import isfinite

class OHLCBar(Protocol):
    time_utc: datetime
    timeframe: object
    open: float
    high: float
    low: float
    close: float

@dataclass(frozen=True, slots=True)
class CandleObservation:
    time_utc: datetime
    patterns: tuple[str, ...]

def evaluate_candle_patterns(bars: Sequence[OHLCBar], *, now: datetime, doji_size: float = .05) -> list[CandleObservation]:
    if now.tzinfo is None or now.utcoffset() is None: raise ValueError("now must be timezone-aware")
    if not isfinite(doji_size) or doji_size < .01: raise ValueError("doji_size must be finite and at least 0.01")
    if any(bars[i].time_utc >= bars[i+1].time_utc for i in range(len(bars)-1)): raise ValueError("bars must be strictly increasing")
    for i,b in enumerate(bars):
        if b.time_utc.tzinfo is None or b.time_utc.utcoffset() is None: raise ValueError(f"bar {i} timestamp must be timezone-aware")
        if not all(isfinite(float(v)) for v in (b.open, b.high, b.low, b.close)): raise ValueError(f"bar {i} OHLC must be finite")
        mins=getattr(b.timeframe,"minutes",None)
        if not isinstance(mins,int) or mins<=0: raise ValueError(f"bar {i} timeframe unsupported")
        if b.time_utc.timestamp()+mins*60 > now.timestamp(): raise ValueError(f"bar {b.time_utc.isoformat()} is still forming")
        if not (b.low <= min(b.open,b.close) <= max(b.open,b.close) <= b.high): raise ValueError(f"bar {i} invalid OHLC geometry")
    out=[]
    for i,b in enumerate(bars):
        o,h,l,c=b.open,b.high,b.low,b.close; body=abs(o-c); span=h-l
        p=bars[i-1] if i>=1 else None; p2=bars[i-2] if i>=2 else None
        names=[]
        if body <= span*doji_size: names.append("DOJI")
        # These signed-body expressions intentionally match the Pine source.
        if span > 3*(o-c) and (c-l)/(.001+span)>.6 and (o-l)/(.001+span)>.6: names.append("HAMMER")
        if span > 3*(o-c) and (h-c)/(.001+span)>.6 and (h-o)/(.001+span)>.6: names.append("INVERTED_HAMMER")
        if p2 is not None and p is not None:
            if p2.close>p2.open and min(p.open,p.close)>p2.close and o<min(p.open,p.close) and c<o: names.append("EVENING_STAR")
            if p2.close<p2.open and max(p.open,p.close)<p2.close and o>max(p.open,p.close) and c>o: names.append("MORNING_STAR")
        if p is not None:
            if p.open<p.close and o>p.close and h-max(o,c)>=body*3 and min(c,o)-l<=body: names.append("SHOOTING_STAR")
            if p.close>p.open and o>c and o<=p.close and p.open<=c and o-c<p.close-p.open: names.append("BEARISH_HARAMI")
            if p.open>p.close and c>o and c<=p.open and p.close<=o and c-o<p.open-p.close: names.append("BULLISH_HARAMI")
            if p.close>p.open and o>c and o>=p.close and p.open>=c and o-c>p.close-p.open: names.append("BEARISH_ENGULFING")
            if p.open>p.close and c>o and c>=p.open and p.close>=o and c-o>p.open-p.close: names.append("BULLISH_ENGULFING")
            if p.close<p.open and o<p.low and c>p.close+(p.open-p.close)/2 and c<p.open: names.append("PIERCING_LINE")
            if i>=10 and o==l and o<min(x.low for x in bars[i-10:i]) and o<c and c>(p.high-p.low)/2+p.low: names.append("BULLISH_BELT")
            if p.open>p.close and o>=p.open and c>o: names.append("BULLISH_KICKER")
            if p.open<p.close and o<=p.open and c<=o: names.append("BEARISH_KICKER")
            if span>4*(o-c) and (c-l)/(.001+span)>=.75 and (o-l)/(.001+span)>=.75 and i>=2 and bars[i-1].high<o and bars[i-2].high<o: names.append("HANGING_MAN")
            if p.close>p.open and (p.close+p.open)/2>c and o>c and o>p.close and c>p.open and (o-c)/(.001+span)>.6: names.append("DARK_CLOUD_COVER")
        out.append(CandleObservation(b.time_utc,tuple(names)))
    return out
