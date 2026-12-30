//+------------------------------------------------------------------+
//| XAUUSD_AI_Bot_Final.mq5                                          |
//| Independent Expert Advisor for MetaTrader 5.                     |
//|                                                                  |
//| PROVENANCE (read first):                                         |
//|  This file is a NEW, independent implementation written for the  |
//|  engineering package in this repository. It is NOT a copy of,    |
//|  and must NOT be represented as a modification of, the files     |
//|  named "XAUUSD_AI_Bot(1).mq5" / "XAUUSD_AI_Bot.ex5", because     |
//|  those files were NOT found in this repository (any branch /     |
//|  commit) nor in the task input sandbox at audit time. See        |
//|  ../reports/PROVENANCE.md for the recorded search evidence.      |
//|                                                                  |
//| SAFETY DEFAULTS:                                                 |
//|  * InpEnableLiveTrading = false  -> signal-only / dry mode.      |
//|    No order is ever sent while it is false.                      |
//|  * Every failure to obtain trustworthy data, symbol specs, a     |
//|    valid stop-loss, a valid lot size, or a valid ORDER CHECK      |
//|    FAILS CLOSED: the new entry is rejected, never "best effort". |
//|  * "ScorePercent" is an UNCALIBRATED weighted model score in     |
//|    percent. It is NOT a statistical probability of success.      |
//|                                                                  |
//| COMPILE STATUS: NOT_VERIFIED (no MetaEditor in the audit         |
//|  sandbox). See reports/KNOWN_LIMITATIONS.md. Do not claim this   |
//|  file compiles until it is compiled in MetaEditor and the log    |
//|  is archived next to the produced .ex5.                          |
//+------------------------------------------------------------------+
#property copyright "XAUUSD AI Bot - independent engineering package"
#property link      "https://github.com/nafeZ1361/ketabkhane-ai-xauusd"
#property version   "1.000"
#property strict

#include <Trade/Trade.mqh>

//--- tester / log tag
#define TAG "XAIBF"

//+------------------------------------------------------------------+
//| INPUTS                                                           |
//+------------------------------------------------------------------+
input group "=== MASTER SWITCH (keep OFF until separately validated) ==="
input bool     InpEnableLiveTrading      = false;  // Enable live order sending (DEFAULT OFF)
input bool     InpAllowPendingOrders     = false;  // Allow pending stop orders in addition to market orders
input bool     InpNettingExclusiveSymbolMode = false; // NETTING only: allow entries ONLY if no foreign activity exists on this symbol (default OFF = netting entries blocked; magic alone never proves ownership on netting)
input long     InpMagicNumber            = 20261230; // Magic number (this EA only)
input string   InpInstanceSuffix         = "";       // OPTIONAL extra instance discriminator (see namespace policy in OnInit)

input group "=== SIGNAL MODEL (closed bars only, shift>=1) ==="
input ENUM_TIMEFRAMES InpSignalTimeframe = PERIOD_CURRENT; // Signal timeframe
input int      InpEMAFastPeriod          = 9;      // EMA fast period
input int      InpEMASlowPeriod          = 21;     // EMA slow period
input int      InpRSIPeriod              = 14;     // RSI period
input int      InpATRPeriod              = 14;     // ATR period
input int      InpBreakoutLookback       = 20;     // Breakout lookback (closed bars BEFORE signal bar)
input double   InpWeightTrend            = 1.0;    // Trend model weight
input double   InpWeightMomentum         = 1.0;    // Momentum (RSI) model weight
input double   InpWeightBreakout         = 1.0;    // Breakout model weight
input double   InpWeightMeanReversion    = 0.5;    // Mean-reversion model weight
input double   InpScoreThreshold         = 0.35;   // |score| threshold in [-1,1] to trade
input double   InpSL_ATR_Multiple        = 2.0;    // Stop-loss distance = multiple * ATR
input double   InpTP_R_Multiple          = 1.5;    // Take-profit distance = multiple * SL distance (R)
input double   InpMaxATRAsPercentOfPrice = 2.0;    // Volatility gate: reject if ATR > this % of price

input group "=== RISK LIMITS (aggregate, incl. pending) ==="
input double   InpRiskPercentPerTrade    = 0.5;   // Risk per trade, % of equity
input double   InpMaxTotalRiskPercent    = 2.0;   // Max aggregate open+pending risk, % of equity
input int      InpMaxOpenPositions       = 3;      // Max open positions (symbol+magic)
input int      InpMaxPendingOrders       = 2;      // Max pending orders (symbol+magic)
input int      InpMaxSameDirection       = 2;      // Max positions+pending in same direction
input double   InpMaxDailyLossPercent    = 2.0;   // Daily loss halt, % of day-start equity
input double   InpMaxDrawdownFromPeakPct = 5.0;    // Halt if equity drawdown from peak exceeds %
input int      InpMaxLossStreak          = 3;      // Consecutive final losses before halt
input int      InpHaltDurationMinutes    = 1440;   // Halt length after loss-streak trigger (minutes)
input double   InpMaxSpreadPoints        = 0.0;    // Max spread in points (0 = derive from ATR, see code)

input group "=== POSITION MANAGEMENT ==="
input bool     InpUseBreakEven           = true;   // Move SL to breakeven after trigger
input double   InpBreakEvenTriggerR      = 1.0;    // Breakeven trigger, in R (initial SL distance)
input double   InpBreakEvenOffsetATR     = 0.1;    // Breakeven offset beyond entry, in ATR
input bool     InpUseTrailingStop        = true;   // Trail SL after trigger
input double   InpTrailTriggerR          = 1.5;    // Trailing trigger, in R
input double   InpTrailDistanceATR       = 1.5;    // Trailing distance, in ATR
input bool     InpUsePartialClose        = true;   // Partial close at R triggers (volume-step safe)
input double   InpPartial1TriggerR       = 1.0;    // Partial-close stage 1 trigger (R)
input double   InpPartial1Fraction       = 0.5;    // Stage 1: fraction of INITIAL volume to close
input double   InpPartial2TriggerR       = 1.5;    // Partial-close stage 2 trigger (R)
input double   InpPartial2Fraction       = 0.5;    // Stage 2: fraction of REMAINING initial target

input group "=== PROTECTIVE FILTERS (fail-closed when enabled) ==="
input bool     InpCorrelationEnabled     = false;  // Correlation filter (OFF by default = intentionally off)
input string   InpCorrelationSymbol      = "";     // Correlated symbol (required when filter enabled)
input int      InpCorrelationPeriod      = 50;     // Correlation lookback (closed bars)
input double   InpCorrelationThreshold   = 0.70;   // Min |correlation| to allow trade
input bool     InpNewsFilterEnabled      = false;  // Economic-calendar filter (OFF by default)
input bool     InpNewsHighImportanceOnly = true;   // Only HIGH importance events block (else all block)
input int      InpNewsMinutesBefore      = 30;     // Block this many minutes before event
input int      InpNewsMinutesAfter       = 30;     // Block this many minutes after event
input bool     InpSessionFilterEnabled   = false;  // Server-time session filter (OFF by default)
input int      InpSessionStartHourServer = 7;      // Session start hour, BROKER SERVER time
input int      InpSessionEndHourServer   = 21;     // Session end hour, BROKER SERVER time (<start = overnight wrap)

//+------------------------------------------------------------------+
//| PERSISTED STATE (GlobalVariables survive terminal restart)       |
//| Keys are prefixed with TAG+magic so several instances do not     |
//| collide. Corrupt/missing values are treated as UNKNOWN and the   |
//| entry path fails closed; position management then only applies   |
//| protective actions derived from live terminal data.              |
//+------------------------------------------------------------------+
string   g_prefix;            // e.g. "XAIBF_20261230_"
double   g_peakEquity;
double   g_dayStartEquity;
int      g_dayKey;            // YYYYMMDD in server time
int      g_lossStreak;
datetime g_haltUntil;         // 0 = not halted
datetime g_lastSignalBarTime; // last closed-bar time that produced an entry decision
bool     g_stateLoaded;
bool     g_nettingBlockedLogged;
int      g_emaFastH, g_emaSlowH, g_rsiH, g_atrH;
double   g_spreadAvgPoints;   // simple running average (informational)
int      g_spreadSamples;

//+------------------------------------------------------------------+
//| Small helpers                                                    |
//+------------------------------------------------------------------+
//--- Persisted-state namespace -------------------------------------------------
// Policy: g_prefix = TAG_Login_Server_Symbol_Timeframe_Magic[_InstanceSuffix]_
// Two instances differing in ANY of login/server/symbol/timeframe/magic (or the
// optional suffix) NEVER share state. Two instances with ALL components equal
// are indistinguishable by the terminal and therefore share a namespace BY
// DESIGN: concurrent instances on the same symbol+timeframe MUST use different
// magic numbers (or different InpInstanceSuffix values).
string GVSegment(const string text)
  {
   string out = "";
   for(int i = 0; i < StringLen(text); i++)
     {
      ushort ch = StringGetCharacter(text, i);
      bool ok = (ch >= 65 && ch <= 90) || (ch >= 97 && ch <= 122) ||
                (ch >= 48 && ch <= 57) || ch == 95;
      out += ok ? ShortToString(ch) : "_";
     }
   if(out == "") out = "NA";
   return out;
  }

string BuildNamespacePrefix()
  {
   string pf = TAG + "_" + (string)AccountInfoInteger(ACCOUNT_LOGIN) + "_" +
               GVSegment(AccountInfoString(ACCOUNT_SERVER)) + "_" +
               GVSegment(_Symbol) + "_" +
               GVSegment(EnumToString(InpSignalTimeframe)) + "_" +
               (string)InpMagicNumber;
   if(InpInstanceSuffix != "") pf += "_" + GVSegment(InpInstanceSuffix);
   return pf + "_";
  }

string LegacyPrefix() { return TAG + "_" + (string)InpMagicNumber + "_"; } // pre-corrective-round-3 keys

// Copy legacy keys into the new namespace. Legacy keys are NEVER deleted
// (rollback/compat check); a new key is written only if it does not exist.
void MigrateLegacyGVKeys()
  {
   string leg = LegacyPrefix();
   if(leg == g_prefix) return;
   string names[];
   int n = 0;
   for(int i = 0; i < GlobalVariablesTotal(); i++)
     {
      string nm = GlobalVariableName(i);
      if(StringFind(nm, leg) != 0) continue;
      ArrayResize(names, n + 1);
      names[n] = nm;
      n++;
     }
   int migrated = 0;
   for(int i = 0; i < n; i++)
     {
      string suffix = StringSubstr(names[i], StringLen(leg));
      string newName = g_prefix + suffix;
      if(!GlobalVariableCheck(newName))
        {
         if(GlobalVariableSet(newName, GlobalVariableGet(names[i]))) migrated++;
        }
     }
   if(migrated > 0)
      Print(TAG, " migrated ", migrated, " legacy GV keys into namespace ", g_prefix,
            " (legacy keys retained, not deleted)");
  }

string GVKey(const string name) { return g_prefix + name; }

bool GVSet(const string name, const double value)
  {
   if(!GlobalVariableSet(GVKey(name), value))
     {
      Print(TAG, " GV set failed: ", name, " err=", GetLastError());
      return false;
     }
   return true;
  }

bool GVGet(const string name, double &value)
  {
   if(!GlobalVariableCheck(GVKey(name)))
      return false;
   value = GlobalVariableGet(GVKey(name));
   return true;
  }

bool GVDel(const string name) { return GlobalVariableDel(GVKey(name)); }
bool GVSetInt(const string name, const long value) { return GVSet(name, (double)value); }
bool GVGetInt(const string name, long &value)
  {
   double v;
   if(!GVGet(name, v)) return false;
   value = (long)MathRound(v);
   return true;
  }

int VolumeDigits(const double volStep)
  {
   if(volStep >= 1.0) return 0;
   int digits = 0;
   double step = volStep;
   while(step < 1.0 && digits < 8)
     {
      step *= 10.0;
      digits++;
     }
   return digits;
  }

double FloorToVolumeStep(const double volume, const double volStep, const double volMin)
  {
   if(volStep <= 0.0 || volume <= 0.0) return 0.0;
   double floored = MathFloor(volume / volStep + 1e-9) * volStep; // DOWN: never round risk up
   floored = NormalizeDouble(floored, VolumeDigits(volStep));
   if(floored < volMin - 1e-9) return 0.0; // below broker minimum -> invalid, caller rejects
   return floored;
  }

// Tri-state for optional filters: distinguishes "intentionally OFF"
// (pass) from "enabled but data unavailable/invalid" (fail closed).
enum FilterResult
  {
   FILTER_OFF = 0,
   FILTER_PASS = 1,
   FILTER_BLOCK = 2,  // data missing/invalid while filter is enabled
   FILTER_NOT_VERIFIED = 3 // enabled, but the API cannot prove data validity
                           // (e.g. news calendar returning 0 events): entries
                           // are blocked AND the filter status is NOT_VERIFIED.
                           // Complete fail-closed is NOT claimed for such filters.
  };

//+------------------------------------------------------------------+
//| Symbol specification snapshot (validated, never assumed)         |
//+------------------------------------------------------------------+
struct SymSpec
  {
   double tickSize;
   double tickValue;
   double contractSize;
   double volMin;
   double volMax;
   double volStep;
   double stopLevelPts;    // in points
   double freezeLevelPts;  // in points
   int    digits;
   double point;
   string profitCurrency;
   string accountCurrency;
   long   fillingMode;
  };

bool GetSymSpec(SymSpec &s)
  {
   s.tickSize       = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   s.tickValue      = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   s.contractSize   = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_CONTRACT_SIZE);
   s.volMin         = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   s.volMax         = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   s.volStep        = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   s.stopLevelPts   = (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL);
   s.freezeLevelPts = (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL);
   s.digits         = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   s.point          = SymbolInfoDouble(_Symbol, SYMBOL_POINT);
   s.profitCurrency  = SymbolInfoString(_Symbol, SYMBOL_CURRENCY_PROFIT);
   s.accountCurrency = AccountInfoString(ACCOUNT_CURRENCY);
   s.fillingMode    = SymbolInfoInteger(_Symbol, SYMBOL_FILLING_MODE);

   if(s.tickSize <= 0.0 || s.tickValue <= 0.0 || s.contractSize <= 0.0 ||
      s.volMin <= 0.0 || s.volMax <= 0.0 || s.volStep <= 0.0 || s.point <= 0.0)
     {
      Print(TAG, " INVALID symbol specs: tickSize=", s.tickSize,
            " tickValue=", s.tickValue, " contract=", s.contractSize,
            " volMin=", s.volMin, " volMax=", s.volMax, " volStep=", s.volStep);
      return false;
     }
   if(s.volMax < s.volMin)
     {
      Print(TAG, " INVALID symbol specs: volMax < volMin");
      return false;
     }
   return true;
  }

// Round a price distance DOWN to a whole number of ticks.
double FloorDistanceToTick(const double distance, const double tickSize)
  {
   if(distance <= 0.0 || tickSize <= 0.0) return 0.0;
   return MathFloor(distance / tickSize + 1e-9) * tickSize;
  }

//+------------------------------------------------------------------+
//| Lot calculation                                                  |
//| Primary: OrderCalcProfit (broker-accurate incl. conversion).     |
//| Fallback: tick math, ONLY when profit ccy == account ccy.        |
//| Returns false (= reject trade) on ANY ambiguity. Never falls     |
//| back to a default/minimum lot. Volume is floored to the step and |
//| capped DOWN at volMax; below volMin it is rejected.              |
//+------------------------------------------------------------------+
bool CalcLots(const ENUM_ORDER_TYPE orderType, const double entryPrice,
              const double stopLossPrice, const SymSpec &spec,
              double &lotsOut, double &riskMoneyOut, double &lossPerLotOut)
  {
   lotsOut = 0.0; riskMoneyOut = 0.0; lossPerLotOut = 0.0;
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   if(equity <= 0.0 || InpRiskPercentPerTrade <= 0.0)
     {
      Print(TAG, " CalcLots reject: equity=", equity, " risk%=", InpRiskPercentPerTrade);
      return false;
     }
   double slDistance = MathAbs(entryPrice - stopLossPrice);
   if(slDistance <= 0.0)
     {
      Print(TAG, " CalcLots reject: SL distance = 0 / invalid SL");
      return false;
     }

   //--- loss per 1.0 lot via OrderCalcProfit with one volume step
   // DIRECTION (critical): the POSITION's own type must be passed.
   // BUY opened at entryPrice and closed at a LOWER stopLossPrice returns
   // a NEGATIVE profit (the loss); SELL closed at a HIGHER stop returns
   // negative too. Passing the opposite type inverts the sign and would
   // reject every valid trade (profitAtSL >= 0 check below).
   double testVol = spec.volStep;
   double profitAtSL = 0.0;
   if(!OrderCalcProfit(orderType, _Symbol, testVol, entryPrice, stopLossPrice, profitAtSL))
     {
      //--- fallback tick math (same-currency only)
      if(spec.profitCurrency != spec.accountCurrency)
        {
         Print(TAG, " CalcLots reject: OrderCalcProfit failed AND currencies differ (",
               spec.profitCurrency, " vs ", spec.accountCurrency, "), err=", GetLastError());
         return false;
        }
      double lossAtSL = (slDistance / spec.tickSize) * spec.tickValue * testVol;
      if(lossAtSL <= 0.0)
        {
         Print(TAG, " CalcLots reject: fallback loss<=0 (tickSize/tickValue invalid)");
         return false;
        }
      profitAtSL = -lossAtSL;
     }
   if(profitAtSL >= 0.0)
     {
      Print(TAG, " CalcLots reject: profit-at-SL not negative: ", profitAtSL);
      return false;
     }
   lossPerLotOut = MathAbs(profitAtSL) / testVol; // loss for 1.0 lot
   if(lossPerLotOut <= 0.0 || !MathIsValidNumber(lossPerLotOut))
     {
      Print(TAG, " CalcLots reject: lossPerLot invalid: ", lossPerLotOut);
      return false;
     }

   riskMoneyOut = equity * InpRiskPercentPerTrade / 100.0;
   double lotsRaw = riskMoneyOut / lossPerLotOut;
   double lots = FloorToVolumeStep(lotsRaw, spec.volStep, spec.volMin);
   if(lots <= 0.0)
     {
      Print(TAG, " CalcLots reject: floored lots below min. raw=", lotsRaw,
            " min=", spec.volMin, " step=", spec.volStep, " -> NO trade (no default lot)");
      return false;
     }
   if(lots > spec.volMax)
     {
      lots = NormalizeDouble(MathFloor(spec.volMax / spec.volStep) * spec.volStep,
                             VolumeDigits(spec.volStep));
      Print(TAG, " CalcLots: capped DOWN to volMax=", lots);
      if(lots < spec.volMin) return false;
     }
   lotsOut = lots;
   return true;
  }

// Loss (positive number, account currency) of an existing position/order
// if its SL is hit. Returns false when SL is missing/invalid: the risk
// of that item is UNKNOWN and callers must fail closed.
bool RiskMoneyAtSL(const ENUM_ORDER_TYPE type, const double volume,
                   const double entryPrice, const double stopPrice,
                   double &riskOut)
  {
   riskOut = 0.0;
   if(volume <= 0.0 || entryPrice <= 0.0 || stopPrice <= 0.0) return false;
   double profit = 0.0;
   if(!OrderCalcProfit(type, _Symbol, volume, entryPrice, stopPrice, profit))
      return false;
   if(!MathIsValidNumber(profit)) return false;
   riskOut = MathAbs(profit);
   return true;
  }

bool IsOurPosition(const ulong ticket)
  {
   if(!PositionSelectByTicket(ticket)) return false;
   return (PositionGetInteger(POSITION_MAGIC) == InpMagicNumber &&
           PositionGetString(POSITION_SYMBOL) == _Symbol);
  }

// Select a position by its STABLE identifier (POSITION_IDENTIFIER).
// The position TICKET can change after a partial close/modification;
// the identifier does not. All persisted bookkeeping keys use it.
bool SelectPositionByIdentifier(const ulong identifier)
  {
   if(identifier == 0) return false;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !PositionSelectByTicket(t)) continue;
      if((ulong)PositionGetInteger(POSITION_IDENTIFIER) == identifier) return true;
     }
   return false;
  }

double OurVolumeForDirection(const ENUM_ORDER_TYPE dir)
  {
   double total = 0.0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !IsOurPosition(t)) continue;
      ENUM_POSITION_TYPE pt = (ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
      if((dir == ORDER_TYPE_BUY && pt == POSITION_TYPE_BUY) ||
         (dir == ORDER_TYPE_SELL && pt == POSITION_TYPE_SELL))
         total += PositionGetDouble(POSITION_VOLUME);
     }
   return total;
  }

bool IsOurPending(const ulong ticket)
  {
   if(!OrderSelect(ticket)) return false;
   long type = OrderGetInteger(ORDER_TYPE);
   if(type != ORDER_TYPE_BUY_STOP && type != ORDER_TYPE_SELL_STOP &&
      type != ORDER_TYPE_BUY_LIMIT && type != ORDER_TYPE_SELL_LIMIT &&
      type != ORDER_TYPE_BUY_STOP_LIMIT && type != ORDER_TYPE_SELL_STOP_LIMIT)
      return false;
   return (OrderGetInteger(ORDER_MAGIC) == InpMagicNumber &&
           OrderGetString(ORDER_SYMBOL) == _Symbol);
  }

bool IsNettingAccount()
  {
   return (AccountInfoInteger(ACCOUNT_MARGIN_MODE) == ACCOUNT_MARGIN_MODE_RETAIL_NETTING);
  }

// Any position/order on THIS symbol whose magic is not this EA's
// (manual trading has magic 0 and counts as foreign).
bool HasForeignSymbolActivity()
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !PositionSelectByTicket(t)) continue;
      if(PositionGetString(POSITION_SYMBOL) == _Symbol &&
         PositionGetInteger(POSITION_MAGIC) != InpMagicNumber) return true;
     }
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      ulong t = OrderGetTicket(i);
      if(t == 0 || !OrderSelect(t)) continue;
      if(OrderGetString(ORDER_SYMBOL) == _Symbol &&
         OrderGetInteger(ORDER_MAGIC) != InpMagicNumber) return true;
     }
   return false;
  }

struct BookCount
  {
   int openPositions;
   int pendingOrders;
   int sameDirection;      // positions+pending matching queried direction
   double aggregateRisk;   // account currency, at SL
   bool   riskKnown;       // false => some risk unknown => fail closed
  };

void CountOurBook(const ENUM_ORDER_TYPE forDirection, BookCount &bc)
  {
   bc.openPositions = 0; bc.pendingOrders = 0; bc.sameDirection = 0;
   bc.aggregateRisk = 0.0; bc.riskKnown = true;

   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong ticket = PositionGetTicket(i);
      if(ticket == 0 || !IsOurPosition(ticket)) continue;
      bc.openPositions++;
      ENUM_POSITION_TYPE ptype = (ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
      double vol    = PositionGetDouble(POSITION_VOLUME);
      double openPx = PositionGetDouble(POSITION_PRICE_OPEN);
      double sl     = PositionGetDouble(POSITION_SL);
      double risk = 0.0;
      ENUM_ORDER_TYPE calcType = (ptype == POSITION_TYPE_BUY) ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
      if(RiskMoneyAtSL(calcType, vol, openPx, sl, risk))
         bc.aggregateRisk += risk;
      else
         bc.riskKnown = false; // SL missing -> unknown risk (fail closed for NEW entries)
      if((forDirection == ORDER_TYPE_BUY && ptype == POSITION_TYPE_BUY) ||
         (forDirection == ORDER_TYPE_SELL && ptype == POSITION_TYPE_SELL))
         bc.sameDirection++;
     }

   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      ulong ticket = OrderGetTicket(i);
      if(ticket == 0 || !IsOurPending(ticket)) continue;
      bc.pendingOrders++;
      ENUM_ORDER_TYPE otype = (ENUM_ORDER_TYPE)OrderGetInteger(ORDER_TYPE);
      double vol    = OrderGetDouble(ORDER_VOLUME_CURRENT);
      double openPx = OrderGetDouble(ORDER_PRICE_OPEN);
      double sl     = OrderGetDouble(ORDER_SL);
      double risk = 0.0;
      ENUM_ORDER_TYPE calcType = (otype == ORDER_TYPE_BUY_STOP || otype == ORDER_TYPE_BUY_LIMIT ||
                                  otype == ORDER_TYPE_BUY_STOP_LIMIT) ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
      if(RiskMoneyAtSL(calcType, vol, openPx, sl, risk))
         bc.aggregateRisk += risk;
      else
         bc.riskKnown = false;
      if((otype == ORDER_TYPE_BUY_STOP || otype == ORDER_TYPE_BUY_LIMIT ||
          otype == ORDER_TYPE_BUY_STOP_LIMIT) && forDirection == ORDER_TYPE_BUY)
         bc.sameDirection++;
      if((otype == ORDER_TYPE_SELL_STOP || otype == ORDER_TYPE_SELL_LIMIT ||
          otype == ORDER_TYPE_SELL_STOP_LIMIT) && forDirection == ORDER_TYPE_SELL)
         bc.sameDirection++;
     }
  }

//+------------------------------------------------------------------+
//| State persistence / recovery                                     |
//+------------------------------------------------------------------+
int ServerDayKey(const datetime t)
  {
   MqlDateTime dt;
   TimeToStruct(t, dt);
   return dt.year * 10000 + dt.mon * 100 + dt.day;
  }

void SaveGlobalState()
  {
   GVSet("PeakEquity", g_peakEquity);
   GVSet("DayStartEquity", g_dayStartEquity);
   GVSetInt("DayKey", g_dayKey);
   GVSetInt("LossStreak", g_lossStreak);
   GVSet("HaltUntil", (double)g_haltUntil);
   GVSet("LastSignalBar", (double)g_lastSignalBarTime);
  }

bool LoadGlobalState()
  {
   double v;
   bool ok = true;
   if(GVGet("PeakEquity", v)) g_peakEquity = v; else { g_peakEquity = AccountInfoDouble(ACCOUNT_EQUITY); ok = false; }
   if(GVGet("DayStartEquity", v)) g_dayStartEquity = v; else { g_dayStartEquity = g_peakEquity; ok = false; }
   long lv;
   if(GVGetInt("DayKey", lv)) g_dayKey = (int)lv; else { g_dayKey = ServerDayKey(TimeTradeServer()); ok = false; }
   if(GVGetInt("LossStreak", lv)) g_lossStreak = (int)lv; else { g_lossStreak = 0; ok = false; }
   if(GVGet("HaltUntil", v)) g_haltUntil = (datetime)v; else { g_haltUntil = 0; ok = false; }
   if(GVGet("LastSignalBar", v)) g_lastSignalBarTime = (datetime)v; else { g_lastSignalBarTime = 0; ok = false; }
   // Missing keys on a genuine first run are normal; missing keys after
   // a restart with open positions are handled per-position below.
   return ok;
  }

void RefreshDayAndPeak()
  {
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   int today = ServerDayKey(TimeTradeServer());
   if(g_dayKey != today)
     {
      g_dayKey = today;
      g_dayStartEquity = equity;
      if(g_peakEquity < equity) g_peakEquity = equity; // peak is all-time for this EA instance
      SaveGlobalState();
     }
   if(equity > g_peakEquity)
     {
      g_peakEquity = equity;
      GVSet("PeakEquity", g_peakEquity);
     }
  }

bool IsHalted(string &reason)
  {
   reason = "";
   datetime now = TimeTradeServer();
   if(now == 0) { reason = "server time unavailable"; return true; }
   if(g_haltUntil > 0 && now < g_haltUntil) { reason = "loss-streak halt active"; return true; }
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   if(g_dayStartEquity > 0.0 && InpMaxDailyLossPercent > 0.0)
     {
      double dailyLossPct = (g_dayStartEquity - equity) / g_dayStartEquity * 100.0;
      if(dailyLossPct >= InpMaxDailyLossPercent) { reason = "daily loss limit"; return true; }
     }
   if(g_peakEquity > 0.0 && InpMaxDrawdownFromPeakPct > 0.0)
     {
      double ddPct = (g_peakEquity - equity) / g_peakEquity * 100.0;
      if(ddPct >= InpMaxDrawdownFromPeakPct) { reason = "drawdown-from-peak limit"; return true; }
     }
   return false;
  }

// Per-position bookkeeping, persisted by POSITION_IDENTIFIER (stable
// across partial closes, unlike the position ticket).
string PosKey(const ulong identifier, const string suffix)
  {
   return "POS" + (string)identifier + "_" + suffix;
  }
bool PosGVSet(const ulong identifier, const string suffix, const double v) { return GVSet(PosKey(identifier, suffix), v); }
bool PosGVGet(const ulong identifier, const string suffix, double &v)      { return GVGet(PosKey(identifier, suffix), v); }

void ReconcileStageFromVolume(const ulong identifier); // fwd decl

// Initial risk/volume are recorded ONLY from trusted evidence: the EA's own
// just-executed open (caller passes the requested SL distance and actual
// filled volume in the same tick). A recovered position whose keys are absent
// gets UNKNOWN (0) -- the CURRENT SL may already have been moved (BE/trailing/
// manual) and must never be guessed as the initial SL. UNKNOWN disables every
// R-dependent action (partial/BE/trailing) for that position.
void RegisterPositionIfNew(const ulong identifier, // POSITION_IDENTIFIER
                           const double trustedInitRiskDist = -1.0,
                           const double trustedInitVol = -1.0)
  {
   if(!SelectPositionByIdentifier(identifier)) return;
   double initRisk = 0.0, initVol = 0.0, stage = 0.0;
   bool hasRiskKey = PosGVGet(identifier, "InitRisk", initRisk); // 0 stored = UNKNOWN sentinel
   bool hasVolKey  = PosGVGet(identifier, "InitVol", initVol);
   bool hasStgKey  = PosGVGet(identifier, "Stage", stage);
   if(hasRiskKey && hasVolKey && hasStgKey)
     {
      if(initRisk > 0.0 && initVol > 0.0) ReconcileStageFromVolume(identifier);
      return;
     }
   if(!hasVolKey)
     {
      initVol = (trustedInitVol > 0.0) ? trustedInitVol : 0.0; // 0 = UNKNOWN
      PosGVSet(identifier, "InitVol", initVol);
     }
   if(!hasRiskKey)
     {
      initRisk = (trustedInitRiskDist > 0.0) ? trustedInitRiskDist : 0.0; // 0 = UNKNOWN, never guessed from current SL
      PosGVSet(identifier, "InitRisk", initRisk);
     }
   if(!hasStgKey) PosGVSet(identifier, "Stage", 0.0);
   Print(TAG, " position registered identifier=", identifier,
         " initRiskDist=", initRisk, " riskKnown=", (initRisk > 0.0),
         " initVol=", initVol, " volKnown=", (initVol > 0.0),
         " trustedEvidence=", (trustedInitRiskDist > 0.0 || trustedInitVol > 0.0));
   if(initRisk > 0.0 && initVol > 0.0) ReconcileStageFromVolume(identifier);
  }

// Planned close volume for one stage increment (same validity rules as
// PlanPartialClose, computed from early helpers). -1 => stage not plannable.
double PlannedCloseVolume(const double curVol, const double targetClose, const SymSpec &spec)
  {
   if(curVol <= 0.0 || targetClose <= 0.0) return -1.0;
   double closeVol = FloorToVolumeStep(targetClose, spec.volStep, spec.volMin);
   if(closeVol <= 0.0) return -1.0;
   double remainder = NormalizeDouble(curVol - closeVol, VolumeDigits(spec.volStep));
   if(remainder < spec.volMin - 1e-9) return -1.0;
   double steps = remainder / spec.volStep;
   if(MathAbs(steps - MathRound(steps)) > 1e-6) return -1.0;
   return closeVol;
  }

// Remaining volume expected after `stage` cumulative planned partial closes,
// or -1 if that stage is not plannable at all (e.g. initial volume 0.01).
double PlannedRemainingAfterStage(const double initVol, const int stage, const SymSpec &spec)
  {
   double f1 = MathMax(0.0, MathMin(1.0, InpPartial1Fraction));
   double f2 = MathMax(0.0, MathMin(1.0, InpPartial2Fraction));
   double cur = initVol;
   if(stage >= 1)
     {
      double c1 = PlannedCloseVolume(cur, initVol * f1, spec);
      if(c1 < 0.0) return -1.0;
      cur = NormalizeDouble(cur - c1, VolumeDigits(spec.volStep));
     }
   if(stage >= 2)
     {
      double desiredCum = initVol * (f1 + (1.0 - f1) * f2);
      double incremental = desiredCum - (initVol - cur);
      double c2 = PlannedCloseVolume(cur, incremental, spec);
      if(c2 < 0.0) return -1.0;
      cur = NormalizeDouble(cur - c2, VolumeDigits(spec.volStep));
     }
   return cur;
  }

// After a restart (or an ambiguous/partial send), infer how many partial
// stages the TERMINAL volume proves have happened, and never move the
// persisted stage backwards.
// Tolerance is ONLY float epsilon (1e-9) against the EXACT planned
// remaining volume -- deliberately NOT one volume step. (Mandatory case:
// initVol=0.04, step=0.01, fractions 0.5/0.5: after stage 1 remaining is
// 0.02, planned-after-stage-2 is 0.01; a +step tolerance would falsely
// record stage 2.) A volume INCREASE (external add/merge) proves nothing
// and never advances the stage. An external DECREASE landing exactly on a
// planned remaining volume is indistinguishable from our own partial --
// a documented limitation (see KNOWN_LIMITATIONS.md).
void ReconcileStageFromVolume(const ulong identifier)
  {
   if(!SelectPositionByIdentifier(identifier)) return;
   double initVol = 0.0, stageD = 0.0;
   if(!PosGVGet(identifier, "InitVol", initVol) || initVol <= 0.0) return; // UNKNOWN init vol: no inference
   if(!PosGVGet(identifier, "Stage", stageD)) stageD = 0.0;
   int stage = (int)MathRound(stageD);
   SymSpec spec;
   if(!GetSymSpec(spec)) return;
   double curVol = PositionGetDouble(POSITION_VOLUME);
   if(curVol > initVol + 1e-9) return; // volume grew externally: proves no stage
   double rem2 = PlannedRemainingAfterStage(initVol, 2, spec);
   double rem1 = PlannedRemainingAfterStage(initVol, 1, spec);
   int inferred = stage;
   if(rem2 >= 0.0 && curVol <= rem2 + 1e-9) inferred = 2;
   else if(rem1 >= 0.0 && curVol <= rem1 + 1e-9) inferred = MathMax(inferred, 1);
   if(inferred > stage)
     {
      PosGVSet(identifier, "Stage", (double)inferred);
      Print(TAG, " stage RECONCILED identifier=", identifier, " ", stage, "->", inferred,
            " (terminalVol=", curVol, " initVol=", initVol, ", exact planned remaining)");
     }
  }

void PruneBookkeeping()
  {
   // Delete persisted keys for positions/orders that no longer exist.
   // Names are COLLECTED FIRST: deleting while enumerating shifts indices
   // and silently skips entries. Best-effort cleanup only.
   string names[];
   int n = 0;
   for(int i = 0; i < GlobalVariablesTotal(); i++)
     {
      string nm = GlobalVariableName(i);
      if(StringFind(nm, g_prefix + "POS") == 0 || StringFind(nm, g_prefix + "PEND") == 0)
        {
         ArrayResize(names, n + 1);
         names[n] = nm;
         n++;
        }
     }
   for(int i = 0; i < n; i++)
     {
      string name = names[i];
      bool isPend = (StringFind(name, g_prefix + "PEND") == 0);
      int skip = StringLen(g_prefix) + (isPend ? 4 : 3); // after PEND / POS
      string rest = StringSubstr(name, skip);
      int us = StringFind(rest, "_");
      if(us <= 0) continue;
      ulong id = (ulong)StringToInteger(StringSubstr(rest, 0, us));
      if(id == 0) continue;
      bool alive = isPend ? OrderSelect(id) : SelectPositionByIdentifier(id);
      if(!alive) GlobalVariableDel(name);
     }
  }

//+------------------------------------------------------------------+
//| Protective filters                                               |
//+------------------------------------------------------------------+
bool GetTickChecked(MqlTick &tick)
  {
   if(!SymbolInfoTick(_Symbol, tick)) return false;
   if(tick.bid <= 0.0 || tick.ask <= 0.0 || tick.ask < tick.bid) return false;
   if(tick.time == 0) return false;
   return true;
  }

FilterResult SpreadFilter(const SymSpec &spec)
  {
   MqlTick tick;
   if(!GetTickChecked(tick)) return FILTER_BLOCK; // no trustworthy quote -> fail closed
   double spreadPts = (tick.ask - tick.bid) / spec.point;
   g_spreadAvgPoints = (g_spreadSamples == 0) ? spreadPts
                       : g_spreadAvgPoints * 0.95 + spreadPts * 0.05;
   g_spreadSamples++;
   double limit = InpMaxSpreadPoints;
   if(limit <= 0.0)
     {
      // default: 10% of ATR in points (needs a sane ATR), else block
      double atrBuf[];
      if(CopyBuffer(g_atrH, 0, 1, 1, atrBuf) < 1 || atrBuf[0] <= 0.0) return FILTER_BLOCK;
      limit = 0.10 * atrBuf[0] / spec.point;
     }
   if(spreadPts > limit) return FILTER_BLOCK;
   // abnormal-spread guard: current spread far above its running average
   if(g_spreadSamples > 50 && spreadPts > 3.0 * MathMax(g_spreadAvgPoints, 1e-9)) return FILTER_BLOCK;
   return FILTER_PASS;
  }

FilterResult SessionFilter()
  {
   if(!InpSessionFilterEnabled) return FILTER_OFF;
   datetime now = TimeTradeServer(); // BROKER SERVER time, documented assumption
   if(now == 0) return FILTER_BLOCK;
   MqlDateTime dt; TimeToStruct(now, dt);
   int h = dt.hour;
   int s = InpSessionStartHourServer, e = InpSessionEndHourServer;
   bool inside;
   if(s <= e) inside = (h >= s && h < e);
   else       inside = (h >= s || h < e); // overnight wrap
   return inside ? FILTER_PASS : FILTER_BLOCK;
  }

FilterResult CorrelationFilter()
  {
   if(!InpCorrelationEnabled) return FILTER_OFF;
   if(InpCorrelationSymbol == "" || InpCorrelationSymbol == _Symbol) return FILTER_BLOCK;
   if(!SymbolSelect(InpCorrelationSymbol, true)) return FILTER_BLOCK;
   int period = MathMax(InpCorrelationPeriod, 10);
   int need = period * 2; // extra history so aligned pairs survive symbol gaps
   double closesA[], closesB[];
   datetime timesA[], timesB[];
   ArraySetAsSeries(closesA, true); ArraySetAsSeries(closesB, true);
   ArraySetAsSeries(timesA, true); ArraySetAsSeries(timesB, true);
   // closed bars only: shift 1. Pairing is by BAR-OPEN TIMESTAMP below,
   // never by array index: two symbols can have different bar sets
   // (holidays/sessions), and index pairing would correlate wrong bars.
   int na = CopyClose(_Symbol, InpSignalTimeframe, 1, need, closesA);
   int nb = CopyClose(InpCorrelationSymbol, InpSignalTimeframe, 1, need, closesB);
   if(na < period || nb < period) return FILTER_BLOCK;
   if(CopyTime(_Symbol, InpSignalTimeframe, 1, need, timesA) < period) return FILTER_BLOCK;
   if(CopyTime(InpCorrelationSymbol, InpSignalTimeframe, 1, need, timesB) < period) return FILTER_BLOCK;
   na = MathMin(na, ArraySize(timesA));
   nb = MathMin(nb, ArraySize(timesB));
   double pairedA[], pairedB[];
   int ia = 0, ib = 0, pairs = 0;
   while(ia < na && ib < nb && pairs < period)
     {
      if(timesA[ia] == timesB[ib])
        {
         ArrayResize(pairedA, pairs + 1); ArrayResize(pairedB, pairs + 1);
         pairedA[pairs] = closesA[ia]; pairedB[pairs] = closesB[ib];
         pairs++; ia++; ib++;
        }
      else if(timesA[ia] > timesB[ib]) ia++; // A has a newer unmatched bar
      else ib++;
     }
   if(pairs < period) return FILTER_BLOCK; // insufficient ALIGNED pairs
   double ma = 0, mb = 0;
   for(int i = 0; i < pairs; i++) { ma += pairedA[i]; mb += pairedB[i]; }
   ma /= pairs; mb /= pairs;
   double cov = 0, va = 0, vb = 0;
   for(int i = 0; i < pairs; i++)
     {
      double da = pairedA[i] - ma, db = pairedB[i] - mb;
      cov += da * db; va += da * da; vb += db * db;
     }
   if(va <= 0.0 || vb <= 0.0) return FILTER_BLOCK;
   double corr = cov / MathSqrt(va * vb);
   if(!MathIsValidNumber(corr)) return FILTER_BLOCK;
   if(MathAbs(corr) < InpCorrelationThreshold) return FILTER_BLOCK;
   return FILTER_PASS;
  }

FilterResult NewsFilter()
  {
   if(!InpNewsFilterEnabled) return FILTER_OFF;
   datetime now = TimeTradeServer();
   if(now == 0) return FILTER_BLOCK;
   datetime from = now - InpNewsMinutesBefore * 60;
   datetime to   = now + InpNewsMinutesAfter * 60;
   MqlCalendarValue values[];
   int count = CalendarValueHistory(values, from, to, NULL, NULL);
   if(count < 0) return FILTER_BLOCK; // calendar query failed -> block (enabled filter)
   // API LIMITATION (documented, NOT_VERIFIED): CalendarValueHistory
   // returning 0 cannot be distinguished on all builds from "calendar
   // unavailable / no permission". Zero events is therefore NOT accepted
   // as proof that no event exists: while this filter is enabled the
   // entry is blocked and the filter status is reported NOT_VERIFIED.
   // Complete fail-closed behaviour is NOT claimed for the news filter.
   if(count == 0)
     {
      Print(TAG, " NEWS FILTER NOT_VERIFIED: calendar returned 0 events; cannot distinguish 'none scheduled' from 'calendar unavailable' -> entry blocked");
      return FILTER_NOT_VERIFIED;
     }
   for(int i = 0; i < count; i++)
     {
      MqlCalendarEvent ev;
      if(!CalendarEventById(values[i].event_id, ev))
        {
         // An unreadable event inside the queried window cannot be proven
         // unimportant: NOT_VERIFIED (entry blocked), never silently PASS.
         Print(TAG, " NEWS FILTER NOT_VERIFIED: unreadable calendar event id=", values[i].event_id);
         return FILTER_NOT_VERIFIED;
        }
      if(InpNewsHighImportanceOnly && ev.importance != CALENDAR_IMPORTANCE_HIGH) continue;
      return FILTER_BLOCK; // CalendarValueHistory already restricted values to [from,to]
     }
   return FILTER_PASS;
  }

//+------------------------------------------------------------------+
//| Signal model (all inputs from CLOSED bars, shift>=1)             |
//| Scores are deterministic and symmetric for BUY/SELL.             |
//+------------------------------------------------------------------+
bool GetIndicatorValue(const int handle, const int shift, double &out)
  {
   double buf[];
   ArraySetAsSeries(buf, true);
   if(CopyBuffer(handle, 0, shift, 1, buf) < 1) return false;
   out = buf[0];
   return (out > 0.0 && MathIsValidNumber(out));
  }

struct SignalResult
  {
   double score;        // [-1,1], signed
   double scorePercent; // |score|*100 -- UNCALIBRATED score, not probability
   bool   valid;        // false => insufficient/invalid data => no trade
   double atr;
   double close1;
   double priorHigh, priorLow;
  };

SignalResult EvaluateSignal()
  {
   SignalResult r;
   r.score = 0; r.scorePercent = 0; r.valid = false; r.atr = 0; r.close1 = 0;
   r.priorHigh = 0; r.priorLow = 0;

   double emaF, emaS, rsi, atr;
   if(!GetIndicatorValue(g_emaFastH, 1, emaF)) return r;
   if(!GetIndicatorValue(g_emaSlowH, 1, emaS)) return r;
   if(!GetIndicatorValue(g_rsiH, 1, rsi)) return r;
   if(!GetIndicatorValue(g_atrH, 1, atr)) return r;
   if(rsi < 0.0 || rsi > 100.0) return r;
   r.atr = atr;

   MqlRates rates[];
   ArraySetAsSeries(rates, true);
   int need = InpBreakoutLookback + 2;
   if(CopyRates(_Symbol, InpSignalTimeframe, 1, need, rates) < need) return r;
   r.close1 = rates[0].close;
   if(r.close1 <= 0.0) return r;

   // Breakout range: bars BEFORE the signal bar (shift>=2). The signal
   // bar itself (shift 1) is deliberately EXCLUDED. Including it would
   // compare close1 against high[1]>=close1, making a buy breakout
   // mathematically impossible -- the classic defect this fixes.
   double hi = -DBL_MAX, lo = DBL_MAX;
   for(int i = 1; i <= InpBreakoutLookback; i++)
     {
      hi = MathMax(hi, rates[i].high);
      lo = MathMin(lo, rates[i].low);
     }
   if(hi <= lo || hi == -DBL_MAX || lo == DBL_MAX) return r;
   r.priorHigh = hi; r.priorLow = lo;

   // --- Trend: EMA alignment on the closed bar
   double trend = 0.0;
   if(emaF > emaS) trend = 1.0; else if(emaF < emaS) trend = -1.0;

   // --- Momentum: RSI mapped symmetrically around 50
   double momentum = MathMax(-1.0, MathMin(1.0, (rsi - 50.0) / 7.0));

   // --- Breakout vs prior range (signal bar can exceed it: satisfiable)
   double breakout = 0.0;
   if(r.close1 > hi) breakout = 1.0; else if(r.close1 < lo) breakout = -1.0;

   // --- Mean reversion: distance of close from slow EMA in ATR units
   double z = (r.close1 - emaS) / atr;
   double meanRev = 0.0;
   if(z < -1.5) meanRev = 1.0;
   else if(z > 1.5) meanRev = -1.0;
   else meanRev = -MathMax(-1.0, MathMin(1.0, z / 1.5));

   double wSum = InpWeightTrend + InpWeightMomentum + InpWeightBreakout + InpWeightMeanReversion;
   if(wSum <= 0.0) return r;
   r.score = (InpWeightTrend * trend + InpWeightMomentum * momentum +
              InpWeightBreakout * breakout + InpWeightMeanReversion * meanRev) / wSum;
   r.score = MathMax(-1.0, MathMin(1.0, r.score));
   r.scorePercent = MathAbs(r.score) * 100.0; // UNCALIBRATED -- not a probability
   r.valid = MathIsValidNumber(r.score);
   return r;
  }

//+------------------------------------------------------------------+
//| Order sending (OrderCheck + retcode verified)                    |
//+------------------------------------------------------------------+
ENUM_ORDER_TYPE_FILLING SelectFilling(const SymSpec &spec)
  {
   if((spec.fillingMode & SYMBOL_FILLING_FOK) == SYMBOL_FILLING_FOK) return ORDER_FILLING_FOK;
   if((spec.fillingMode & SYMBOL_FILLING_IOC) == SYMBOL_FILLING_IOC) return ORDER_FILLING_IOC;
   return ORDER_FILLING_RETURN;
  }

bool CheckTradeRequest(const MqlTradeRequest &req, const string what)
  {
   MqlTradeCheckResult chk;
   if(!OrderCheck(req, chk))
     {
      Print(TAG, " OrderCheck API FAILED for ", what, " err=", GetLastError());
      return false;
     }
   // MQL5 OrderCheck success is retcode 0 ("Done"); TRADE_RETCODE_DONE
   // (10009) belongs to an executed trade-server request, not this pre-check.
   if(chk.retcode != 0)
     {
      Print(TAG, " OrderCheck REJECTED ", what, " retcode=", chk.retcode,
            " comment=", chk.comment, " margin=", chk.margin,
            " freeMargin=", AccountInfoDouble(ACCOUNT_MARGIN_FREE));
      return false;
     }
   return true;
  }

// Per-operation interpretation of trade-server retcodes. PLACED is NOT
// treated as definite market execution or as a completed partial close;
// it is success ONLY for placing a pending order (with an order ticket).
// DONE_PARTIAL is success for nothing by itself: callers must verify the
// ACTUAL executed/remaining volume in the terminal before recording it.
enum SendOutcome
  {
   SEND_FAILED = 0,
   SEND_SUCCESS = 1,            // retcode satisfies this operation AND (where required) volume verified by caller
   SEND_PARTIAL_EXECUTED = 2,   // DONE_PARTIAL: some volume executed, amount to be verified by caller
   SEND_PARTIAL_UNVERIFIED = 3, // some volume may have executed but verified amount < requested: caller must NOT advance stages blindly
   SEND_AMBIGUOUS = 4           // PLACED (non-pending), retcode 0/timeout/unknown: outcome unknown, never success
  };
enum TradeOpKind
  {
   OP_MARKET_OPEN = 0,
   OP_PENDING_PLACE = 1,
   OP_CLOSE_FULL = 2,
   OP_PARTIAL_CLOSE = 3,
   OP_SLTP_MODIFY = 4
  };

SendOutcome InterpretSendResult(const MqlTradeResult &res, const TradeOpKind kind, const string what)
  {
   if(res.retcode == TRADE_RETCODE_DONE)
      return SEND_SUCCESS;
   if(res.retcode == TRADE_RETCODE_DONE_PARTIAL)
     {
      if(kind == OP_MARKET_OPEN || kind == OP_PARTIAL_CLOSE)
         return SEND_PARTIAL_EXECUTED; // caller MUST verify actual volume
      Print(TAG, " DONE_PARTIAL unexpected for ", what, " kind=", (int)kind, " -> AMBIGUOUS");
      return SEND_AMBIGUOUS;
     }
   if(res.retcode == TRADE_RETCODE_PLACED)
     {
      if(kind == OP_PENDING_PLACE && res.order != 0)
         return SEND_SUCCESS; // placing a pending order IS the operation
      Print(TAG, " PLACED is NOT execution proof for ", what, " kind=", (int)kind, " -> AMBIGUOUS");
      return SEND_AMBIGUOUS;
     }
   if(res.retcode == 0)
     {
      Print(TAG, " AMBIGUOUS retcode 0/timeout for ", what, " -> NOT success");
      return SEND_AMBIGUOUS;
     }
   Print(TAG, " OrderSend FAILED ", what, " retcode=", res.retcode,
         " (", res.comment, ") deal=", res.deal, " order=", res.order);
   return SEND_FAILED;
  }

bool OpenMarketPosition(const ENUM_ORDER_TYPE type, const double entryRef,
                        const double slPrice, const double tpPrice,
                        const SymSpec &spec, const double lots)
  {
   MqlTradeRequest req; MqlTradeResult res;
   ZeroMemory(req); ZeroMemory(res);
   MqlTick tick;
   if(!GetTickChecked(tick)) { Print(TAG, " Open: no valid tick"); return false; }
   double price = (type == ORDER_TYPE_BUY) ? tick.ask : tick.bid;

   // margin pre-check
   double marginReq = 0.0;
   if(!OrderCalcMargin(type, _Symbol, lots, price, marginReq))
     { Print(TAG, " Open: OrderCalcMargin failed err=", GetLastError()); return false; }
   double freeMargin = AccountInfoDouble(ACCOUNT_MARGIN_FREE);
   if(marginReq > freeMargin * 0.90)
     { Print(TAG, " Open reject: margin ", marginReq, " > 90% free margin ", freeMargin); return false; }

   req.action = TRADE_ACTION_DEAL;
   req.symbol = _Symbol;
   req.magic = InpMagicNumber;
   req.type = type;
   req.volume = lots;
   req.price = price;
   req.sl = slPrice;
   req.tp = tpPrice;
   req.deviation = 10; // points
   req.type_filling = SelectFilling(spec);
   req.comment = "XAIBF market";

   if(!CheckTradeRequest(req, "market open")) return false;
   double volBefore = OurVolumeForDirection(type);
   if(!OrderSend(req, res)) { Print(TAG, " Open: OrderSend API failed err=", GetLastError()); return false; }
   SendOutcome oc = InterpretSendResult(res, OP_MARKET_OPEN, "market open");
   if(oc == SEND_FAILED || oc == SEND_AMBIGUOUS)
     {
      // PLACED / retcode 0 / timeout: NOT success. If a position does
      // appear later it will be discovered and registered by the scan
      // in ManageOpenPositions; nothing is recorded as executed here.
      Print(TAG, " Open NOT confirmed (outcome=", (int)oc, ") retcode=", res.retcode);
      return false;
     }
   // DONE or DONE_PARTIAL: trust only the terminal's actual volume.
   double actualVol = OurVolumeForDirection(type) - volBefore;
   if(actualVol <= 0.0)
     {
      Print(TAG, " Open NOT confirmed: no position volume increase after retcode=", res.retcode);
      return false;
     }
   if(actualVol < lots - 1e-9)
      Print(TAG, " WARNING partial market fill: requested=", lots, " actual=", actualVol);
   Print(TAG, " OPENED ", EnumToString(type), " requestedVol=", lots, " actualVol=", actualVol,
         " price=", price, " sl=", slPrice, " tp=", tpPrice, " order=", res.order, " deal=", res.deal);
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !IsOurPosition(t)) continue;
      ulong ident = (ulong)PositionGetInteger(POSITION_IDENTIFIER);
      if(ident != 0) RegisterPositionIfNew(ident, MathAbs(price - slPrice), actualVol); // trusted own-open evidence
     }
   return true;
  }

bool OpenPendingOrder(const ENUM_ORDER_TYPE type, const double triggerPrice,
                      const double slPrice, const double tpPrice,
                      const SymSpec &spec, const double lots)
  {
   MqlTradeRequest req; MqlTradeResult res;
   ZeroMemory(req); ZeroMemory(res);
   req.action = TRADE_ACTION_PENDING;
   req.symbol = _Symbol;
   req.magic = InpMagicNumber;
   req.type = type;
   req.volume = lots;
   req.price = triggerPrice;
   req.sl = slPrice;
   req.tp = tpPrice;
   req.type_filling = ORDER_FILLING_RETURN; // required for pending orders
   req.comment = "XAIBF pending";
   if(!CheckTradeRequest(req, "pending open")) return false;
   if(!OrderSend(req, res)) { Print(TAG, " Pending: OrderSend API failed err=", GetLastError()); return false; }
   if(InterpretSendResult(res, OP_PENDING_PLACE, "pending open") != SEND_SUCCESS)
     { Print(TAG, " Pending NOT placed/confirmed retcode=", res.retcode); return false; }
   Print(TAG, " PENDING placed ", EnumToString(type), " vol=", lots,
         " trigger=", triggerPrice, " order=", res.order);
   if(res.order > 0)
     {
      // Trusted evidence for the position this order will create: transferred
      // to POSITION_IDENTIFIER keys in OnTradeTransaction (DEAL_ENTRY_IN via
      // DEAL_ORDER) and deleted there. Without this, pending-origin positions
      // would register UNKNOWN initial risk and lose all R-based management.
      GVSet("PEND" + (string)res.order + "_InitRisk", MathAbs(triggerPrice - slPrice));
      GVSet("PEND" + (string)res.order + "_InitVol", lots);
     }
   return true;
  }

// Partial close addressed by POSITION_IDENTIFIER. Returns:
//  SEND_SUCCESS            - verified: actual closed volume >= requested
//  SEND_PARTIAL_UNVERIFIED  - DONE_PARTIAL / less volume actually closed:
//                             caller must NOT advance the stage blindly;
//                             a persisted cooldown prevents ticket-loop retries
//  SEND_AMBIGUOUS/FAILED   - nothing may be recorded as closed
SendOutcome CloseByIdentifierPartial(const ulong identifier, const double closeVolume,
                                     const string why, double &actualClosedOut)
  {
   actualClosedOut = 0.0;
   if(!SelectPositionByIdentifier(identifier)) return SEND_FAILED;
   ulong posTicket = (ulong)PositionGetInteger(POSITION_TICKET); // current ticket for the request
   double volBefore = PositionGetDouble(POSITION_VOLUME);
   ENUM_POSITION_TYPE ptype = (ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
   SymSpec spec;
   if(!GetSymSpec(spec)) return SEND_FAILED;
   MqlTick tick;
   if(!GetTickChecked(tick)) return SEND_FAILED;
   MqlTradeRequest req; MqlTradeResult res;
   ZeroMemory(req); ZeroMemory(res);
   req.action = TRADE_ACTION_DEAL;
   req.symbol = _Symbol;
   req.magic = InpMagicNumber;
   req.position = posTicket;
   req.volume = closeVolume;
   req.type = (ptype == POSITION_TYPE_BUY) ? ORDER_TYPE_SELL : ORDER_TYPE_BUY;
   req.price = (ptype == POSITION_TYPE_BUY) ? tick.bid : tick.ask;
   req.deviation = 10;
   req.type_filling = SelectFilling(spec);
   req.comment = why;
   if(!CheckTradeRequest(req, "close/partial")) return SEND_FAILED;
   if(!OrderSend(req, res)) { Print(TAG, " Close: OrderSend API failed err=", GetLastError()); return SEND_FAILED; }
   SendOutcome oc = InterpretSendResult(res, OP_PARTIAL_CLOSE, "close/partial");
   // Ground truth = terminal volume for this identifier (ticket may have changed)
   double volAfter = 0.0;
   if(SelectPositionByIdentifier(identifier))
      volAfter = PositionGetDouble(POSITION_VOLUME);
   actualClosedOut = NormalizeDouble(volBefore - volAfter, VolumeDigits(spec.volStep));
   if(actualClosedOut < 0.0) actualClosedOut = 0.0;
   if(oc == SEND_SUCCESS || oc == SEND_PARTIAL_EXECUTED)
     {
      if(actualClosedOut >= closeVolume - 1e-9)
        {
         Print(TAG, " CLOSED(part) VERIFIED identifier=", identifier, " requested=", closeVolume,
               " actualClosed=", actualClosedOut, " remaining=", volAfter, " deal=", res.deal, " why=", why);
         return SEND_SUCCESS;
        }
      Print(TAG, " CLOSE PARTIAL UNVERIFIED identifier=", identifier, " requested=", closeVolume,
            " actualClosed=", actualClosedOut, " retcode=", res.retcode,
            " -> stage NOT advanced; cooldown applies (no blind retry)");
      return SEND_PARTIAL_UNVERIFIED;
     }
   Print(TAG, " CLOSE NOT executed identifier=", identifier, " outcome=", (int)oc,
         " actualClosed=", actualClosedOut, " retcode=", res.retcode);
   return oc;
  }

// Plan a partial close. Returns false when the plan would violate the
// broker minimum volume or leave a sub-minimum remainder; the caller
// then SKIPS the stage (documented safe behaviour) instead of forcing
// an invalid volume. Volume is always floored to the step.
bool PlanPartialClose(const double currentVol, const double targetCloseVol,
                      const SymSpec &spec, double &closeVolOut)
  {
   closeVolOut = 0.0;
   if(currentVol <= 0.0 || targetCloseVol <= 0.0) return false;
   double closeVol = FloorToVolumeStep(targetCloseVol, spec.volStep, spec.volMin);
   if(closeVol <= 0.0) return false; // would be < volMin (e.g. 0.01 initial)
   double remainder = NormalizeDouble(currentVol - closeVol, VolumeDigits(spec.volStep));
   if(remainder < spec.volMin - 1e-9) return false; // never leave sub-minimum dust
   if(remainder > 0.0 && remainder < spec.volMin) return false;
   // remainder must also be a whole number of steps
   double steps = remainder / spec.volStep;
   if(MathAbs(steps - MathRound(steps)) > 1e-6) return false;
   closeVolOut = closeVol;
   return true;
  }

bool ModifySLTP(const ulong identifier, const double newSL, const double newTP)
  {
   if(!SelectPositionByIdentifier(identifier)) return false;
   ulong posTicket = (ulong)PositionGetInteger(POSITION_TICKET);
   MqlTradeRequest req; MqlTradeResult res;
   ZeroMemory(req); ZeroMemory(res);
   req.action = TRADE_ACTION_SLTP;
   req.position = posTicket;
   req.symbol = _Symbol;
   req.magic = InpMagicNumber;
   req.sl = newSL;
   req.tp = newTP;
   if(!CheckTradeRequest(req, "SLTP modify")) return false;
   if(!OrderSend(req, res)) { Print(TAG, " SLTP: OrderSend API failed err=", GetLastError()); return false; }
   if(InterpretSendResult(res, OP_SLTP_MODIFY, "SLTP modify") != SEND_SUCCESS)
     { Print(TAG, " SLTP NOT confirmed (PLACED/partial/ambiguous is not success) retcode=", res.retcode); return false; }
   return true;
  }

//+------------------------------------------------------------------+
//| Position management                                              |
//+------------------------------------------------------------------+
void ManageOpenPositions()
  {
   // On netting without provable exclusive ownership, position management
   // (partial/BE/trailing) could act on merged foreign volume: do not manage.
   if(IsNettingAccount() && !InpNettingExclusiveSymbolMode)
     {
      if(!g_nettingBlockedLogged)
        { Print(TAG, " NETTING: management BLOCKED (exclusive-symbol mode OFF; merged ownership unprovable)"); g_nettingBlockedLogged = true; }
      return;
     }
   if(IsNettingAccount() && InpNettingExclusiveSymbolMode && HasForeignSymbolActivity())
     {
      if(!g_nettingBlockedLogged)
        { Print(TAG, " NETTING: management BLOCKED (foreign symbol activity present)"); g_nettingBlockedLogged = true; }
      return;
     }
   SymSpec spec;
   if(!GetSymSpec(spec)) return; // cannot manage safely without specs; log in caller paths
   MqlTick tick;
   if(!GetTickChecked(tick)) return;
   double atr;
   bool haveATR = GetIndicatorValue(g_atrH, 0, atr); // current bar ATR for management distances
   if(!haveATR) GetIndicatorValue(g_atrH, 1, atr);

   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong ticket = PositionGetTicket(i);
      if(ticket == 0 || !IsOurPosition(ticket)) continue;
      ulong identifier = (ulong)PositionGetInteger(POSITION_IDENTIFIER);
      if(identifier == 0) continue;
      RegisterPositionIfNew(identifier);
      ReconcileStageFromVolume(identifier);
      if(!SelectPositionByIdentifier(identifier)) continue;

      ENUM_POSITION_TYPE ptype = (ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
      double vol   = PositionGetDouble(POSITION_VOLUME);
      double openP = PositionGetDouble(POSITION_PRICE_OPEN);
      double sl    = PositionGetDouble(POSITION_SL);
      double tp    = PositionGetDouble(POSITION_TP);
      double curPx = (ptype == POSITION_TYPE_BUY) ? tick.bid : tick.ask;
      double profitDist = (ptype == POSITION_TYPE_BUY) ? (curPx - openP) : (openP - curPx);

      double initRiskDist = 0.0, initVol = vol, stageD = 0.0;
      PosGVGet(identifier, "InitRisk", initRiskDist);
      PosGVGet(identifier, "InitVol", initVol);
      PosGVGet(identifier, "Stage", stageD);
      int stage = (int)MathRound(stageD);
      bool riskKnown = (initRiskDist > 0.0);

      //--- Partial close (before SL moves; persisted stage + volume reconcile) ---
      // Stage advances ONLY after CloseByIdentifierPartial VERIFIES the
      // actually-closed volume in the terminal. Any ambiguous/partial/
      // unverified result starts a persisted 5-minute cooldown so the
      // request is never retried blindly on the next tick; after the
      // cooldown, ReconcileStageFromVolume re-derives the stage from the
      // real remaining volume before any new request is planned.
      if(InpUsePartialClose && riskKnown && initVol > 0.0 && haveATR && atr > 0.0)
        {
         double cooldownD = 0.0;
         PosGVGet(identifier, "PartialCooldownUntil", cooldownD);
         bool inCooldown = (TimeTradeServer() > 0 && (datetime)cooldownD > TimeTradeServer());
         bool frozen = (spec.freezeLevelPts > 0.0 &&
                        MathAbs(curPx - sl) / spec.point <= spec.freezeLevelPts);
         if(!frozen && !inCooldown)
           {
            bool stageDue = (stage == 0 && profitDist >= InpPartial1TriggerR * initRiskDist) ||
                            (stage == 1 && profitDist >= InpPartial2TriggerR * initRiskDist);
            if(stageDue)
              {
               // Desired CUMULATIVE closed volume for this stage, minus what
               // the terminal proves is already closed -> idempotent retries.
               double fracCum = (stage == 0)
                  ? InpPartial1Fraction
                  : InpPartial1Fraction + (1.0 - InpPartial1Fraction) * InpPartial2Fraction;
               double desiredCumClose = initVol * fracCum;
               double alreadyClosed = MathMax(0.0, initVol - vol);
               double incrementalTarget = desiredCumClose - alreadyClosed;
               double closeVol = 0.0;
               if(PlanPartialClose(vol, incrementalTarget, spec, closeVol))
                 {
                  double actualClosed = 0.0;
                  SendOutcome oc = CloseByIdentifierPartial(identifier, closeVol,
                                       (stage == 0 ? "XAIBF partial1" : "XAIBF partial2"),
                                       actualClosed);
                  if(oc == SEND_SUCCESS)
                    {
                     PosGVSet(identifier, "Stage", (double)(stage + 1));
                     PosGVSet(identifier, "PartialCooldownUntil", 0.0);
                    }
                  else
                    {
                     PosGVSet(identifier, "PartialCooldownUntil",
                              (double)(TimeTradeServer() + 300)); // 5 min, persisted
                     Print(TAG, " partial stage NOT advanced identifier=", identifier,
                           " stage=", stage, " outcome=", (int)oc,
                           " actualClosed=", actualClosed, " -> cooldown 5min, then reconcile");
                    }
                 }
               else
                  Print(TAG, " partial SKIPPED (volume plan invalid) identifier=", identifier,
                        " vol=", vol, " incrementalTarget=", incrementalTarget, " -- safe skip");
              }
           }
        }

      // re-read after possible partial close (ticket may have changed)
      if(!SelectPositionByIdentifier(identifier)) continue;
      sl = PositionGetDouble(POSITION_SL);
      tp = PositionGetDouble(POSITION_TP);
      vol = PositionGetDouble(POSITION_VOLUME);
      curPx = (ptype == POSITION_TYPE_BUY) ? tick.bid : tick.ask;
      profitDist = (ptype == POSITION_TYPE_BUY) ? (curPx - openP) : (openP - curPx);

      double minStopDist = (spec.stopLevelPts + 1.0) * spec.point;
      double newSL = sl;

      //--- Breakeven ---
      if(InpUseBreakEven && riskKnown && haveATR && atr > 0.0 &&
         profitDist >= InpBreakEvenTriggerR * initRiskDist)
        {
         double offset = InpBreakEvenOffsetATR * atr;
         double beSL = (ptype == POSITION_TYPE_BUY) ? openP + offset : openP - offset;
         if(ptype == POSITION_TYPE_BUY)  newSL = MathMax(newSL, beSL);
         else                            newSL = (newSL == 0.0) ? beSL : MathMin(newSL, beSL);
        }
      //--- Trailing ---
      if(InpUseTrailingStop && riskKnown && haveATR && atr > 0.0 &&
         profitDist >= InpTrailTriggerR * initRiskDist)
        {
         double dist = InpTrailDistanceATR * atr;
         double trailSL = (ptype == POSITION_TYPE_BUY) ? curPx - dist : curPx + dist;
         if(ptype == POSITION_TYPE_BUY)  newSL = MathMax(newSL, trailSL);
         else                            newSL = (newSL == 0.0) ? trailSL : MathMin(newSL, trailSL);
        }

      if(newSL != sl && newSL > 0.0)
        {
         // enforce minimum stop distance from current price
         double distNow = MathAbs(curPx - newSL);
         if(distNow >= minStopDist)
           {
            newSL = NormalizeDouble(newSL, spec.digits);
            bool frozen = (spec.freezeLevelPts > 0.0 &&
                           MathAbs(curPx - sl) / spec.point <= spec.freezeLevelPts);
            if(!frozen)
              {
               if(ModifySLTP(identifier, newSL, tp))
                  Print(TAG, " SL moved identifier=", identifier, " newSL=", newSL);
               else
                  Print(TAG, " SL modify FAILED identifier=", identifier, " oldSL=", sl);
              }
           }
        }
     }
  }

//+------------------------------------------------------------------+
//| Entry evaluation (called ONLY on a new closed bar)               |
//+------------------------------------------------------------------+
bool IsNewClosedBar()
  {
   // time of the most recent CLOSED bar (shift 1)
   datetime t1 = iTime(_Symbol, InpSignalTimeframe, 1);
   if(t1 == 0) return false;
   if(t1 == g_lastSignalBarTime) return false;
   g_lastSignalBarTime = t1;
   GVSet("LastSignalBar", (double)t1);
   return true;
  }

void EvaluateEntry()
  {
   SymSpec spec;
   if(!GetSymSpec(spec)) { Print(TAG, " ENTRY BLOCKED: invalid symbol specs"); return; }

   string haltReason;
   if(IsHalted(haltReason)) { Print(TAG, " ENTRY BLOCKED: halted (", haltReason, ")"); return; }

   // NETTING ownership: on netting accounts positions of several sources merge
   // into ONE symbol position; magic alone cannot prove this EA owns it, and
   // aggregate-risk / circuit-breaker attribution would be invalid. Default:
   // block ALL new entries. Exclusive-symbol mode (explicit opt-in) still
   // blocks whenever any foreign activity exists on this symbol right now.
   if(IsNettingAccount())
     {
      if(!InpNettingExclusiveSymbolMode)
        { Print(TAG, " ENTRY BLOCKED: NETTING account and exclusive-symbol mode OFF (ownership unprovable; fail-closed)"); return; }
      if(HasForeignSymbolActivity())
        { Print(TAG, " ENTRY BLOCKED: NETTING exclusive mode but foreign symbol activity exists (ownership unprovable)"); return; }
     }

   // fail-closed protective filters
   if(SpreadFilter(spec) == FILTER_BLOCK)   { Print(TAG, " ENTRY BLOCKED: spread filter"); return; }
   if(CorrelationFilter() == FILTER_BLOCK)  { Print(TAG, " ENTRY BLOCKED: correlation filter (enabled but data invalid/insufficient/threshold)"); return; }
   FilterResult newsRes = NewsFilter();
   if(newsRes == FILTER_BLOCK)         { Print(TAG, " ENTRY BLOCKED: news filter"); return; }
   if(newsRes == FILTER_NOT_VERIFIED)  { Print(TAG, " ENTRY BLOCKED: news filter NOT_VERIFIED (calendar validity unprovable; 0 events not accepted as proof)"); return; }
   if(SessionFilter() == FILTER_BLOCK)      { Print(TAG, " ENTRY BLOCKED: session filter"); return; }

   SignalResult sig = EvaluateSignal();
   if(!sig.valid)
     { Print(TAG, " ENTRY BLOCKED: insufficient/invalid signal data (fail-closed)"); return; }

   // volatility gate (invalid ATR already handled; extreme ATR rejected)
   MqlTick tick;
   if(!GetTickChecked(tick)) { Print(TAG, " ENTRY BLOCKED: invalid tick"); return; }
   double refPrice = sig.close1;
   if(refPrice > 0.0 && InpMaxATRAsPercentOfPrice > 0.0 &&
      (sig.atr / refPrice * 100.0) > InpMaxATRAsPercentOfPrice)
     { Print(TAG, " ENTRY BLOCKED: ATR too large (volatility gate)"); return; }

   double threshold = MathAbs(InpScoreThreshold);
   ENUM_ORDER_TYPE dir;
   bool wantTrade = true;
   if(sig.score >= threshold)       dir = ORDER_TYPE_BUY;
   else if(sig.score <= -threshold) dir = ORDER_TYPE_SELL;
   else wantTrade = false;

   Print(TAG, " Signal score=", DoubleToString(sig.score, 4),
         " ScorePercent(UNCALIBRATED, not probability)=", DoubleToString(sig.scorePercent, 2),
         " close1=", sig.close1, " priorRange=[", sig.priorLow, ",", sig.priorHigh, "]",
         " ATR=", sig.atr, " liveTrading=", InpEnableLiveTrading);

   if(!wantTrade) return;
   if(!InpEnableLiveTrading)
     {
      Print(TAG, " SIGNAL ONLY (InpEnableLiveTrading=false): would trade ",
            EnumToString(dir), " -- NO order sent");
      return;
     }

   bool isBuy = (dir == ORDER_TYPE_BUY);

   //--- aggregate book limits (open + pending, same direction) ---
   BookCount bc;
   CountOurBook(dir, bc);
   if(!bc.riskKnown)
     { Print(TAG, " ENTRY BLOCKED: aggregate risk UNKNOWN (position/pending without valid SL) fail-closed"); return; }
   if(bc.openPositions >= InpMaxOpenPositions)
     { Print(TAG, " ENTRY BLOCKED: max open positions reached"); return; }
   if(bc.pendingOrders >= InpMaxPendingOrders && InpAllowPendingOrders)
     { Print(TAG, " ENTRY BLOCKED: max pending orders reached"); return; }
   if(bc.sameDirection >= InpMaxSameDirection)
     { Print(TAG, " ENTRY BLOCKED: max same-direction reached"); return; }

   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   if(equity <= 0.0) { Print(TAG, " ENTRY BLOCKED: equity unavailable"); return; }

   bool usePending = InpAllowPendingOrders;
   double entryRef, slPrice, tpPrice;
   ENUM_ORDER_TYPE orderType = dir;

   if(!usePending)
     {
      entryRef = isBuy ? tick.ask : tick.bid;
      double slDist = FloorDistanceToTick(InpSL_ATR_Multiple * sig.atr, spec.tickSize);
      double minDist = (spec.stopLevelPts + 1.0) * spec.point;
      if(slDist < minDist) slDist = MathCeil(minDist / spec.tickSize) * spec.tickSize;
      if(slDist <= 0.0) { Print(TAG, " ENTRY BLOCKED: invalid SL distance"); return; }
      slPrice = isBuy ? entryRef - slDist : entryRef + slDist;
      tpPrice = isBuy ? entryRef + slDist * InpTP_R_Multiple
                      : entryRef - slDist * InpTP_R_Multiple;
      slPrice = NormalizeDouble(slPrice, spec.digits);
      tpPrice = NormalizeDouble(tpPrice, spec.digits);
     }
   else
     {
      // pending stop beyond prior range, SL on far side of signal-candle range
      double buffer = 0.1 * sig.atr;
      if(isBuy)
        {
         entryRef = sig.priorHigh + buffer;
         orderType = ORDER_TYPE_BUY_STOP;
         slPrice = sig.priorLow - buffer;
         double slDist = entryRef - slPrice;
         tpPrice = entryRef + slDist * InpTP_R_Multiple;
        }
      else
        {
         entryRef = sig.priorLow - buffer;
         orderType = ORDER_TYPE_SELL_STOP;
         slPrice = sig.priorHigh + buffer;
         double slDist = slPrice - entryRef;
         tpPrice = entryRef - slDist * InpTP_R_Multiple;
        }
      entryRef = NormalizeDouble(entryRef, spec.digits);
      slPrice  = NormalizeDouble(slPrice, spec.digits);
      tpPrice  = NormalizeDouble(tpPrice, spec.digits);
      if((isBuy && (slPrice >= entryRef || tpPrice <= entryRef)) ||
         (!isBuy && (slPrice <= entryRef || tpPrice >= entryRef)))
        { Print(TAG, " ENTRY BLOCKED: pending SL/TP geometry invalid"); return; }
     }

   //--- lot size (reject on any failure; never a default lot) ---
   double lots = 0.0, riskMoney = 0.0, lossPerLot = 0.0;
   ENUM_ORDER_TYPE calcDir = isBuy ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   if(!CalcLots(calcDir, entryRef, slPrice, spec, lots, riskMoney, lossPerLot))
     { Print(TAG, " ENTRY BLOCKED: lot calculation rejected"); return; }

   //--- aggregate risk AFTER adding this trade ---
   double projectedRiskPct = (bc.aggregateRisk + riskMoney) / equity * 100.0;
   if(projectedRiskPct > InpMaxTotalRiskPercent)
     {
      Print(TAG, " ENTRY BLOCKED: aggregate risk ", DoubleToString(projectedRiskPct, 3),
            "% would exceed max ", InpMaxTotalRiskPercent, "%");
      return;
     }

   //--- duplicate guard: at most one entry decision per closed bar is
   // enforced by IsNewClosedBar; this also rejects a second entry while
   // an identical position was opened on this same bar.
   bool sent = usePending ? OpenPendingOrder(orderType, entryRef, slPrice, tpPrice, spec, lots)
                          : OpenMarketPosition(dir, entryRef, slPrice, tpPrice, spec, lots);
   if(!sent)
      Print(TAG, " ENTRY NOT SENT/FAILED (see OrderCheck/retcode lines above) dir=", EnumToString(dir));
  }

//+------------------------------------------------------------------+
//| Circuit breaker: final-deal accounting                           |
//| A loss is counted ONLY when a position is fully closed. Partial  |
//| closes do not touch the streak. Net P/L sums profit+commission+  |
//| swap+fee over ALL deals sharing the position id, exactly once    |
//| (persisted "Closed<posId>" guard prevents double counting       |
//| after restarts / repeated transaction events).                   |
//+------------------------------------------------------------------+
void OnTradeTransaction(const MqlTradeTransaction &trans,
                        const MqlTradeRequest &request,
                        const MqlTradeResult &result)
  {
   if(trans.type != TRADE_TRANSACTION_DEAL_ADD) return;
   ulong deal = trans.deal;
   if(deal == 0 || !HistoryDealSelect(deal)) return;
   long entry = HistoryDealGetInteger(deal, DEAL_ENTRY);
   if(entry == DEAL_ENTRY_IN)
     {
      // Pending-origin (or any) position creation: if a PEND trusted record
      // exists for DEAL_ORDER, transfer it to this position identifier.
      if(HistoryDealGetInteger(deal, DEAL_MAGIC) != InpMagicNumber) return;
      ulong identIn = (ulong)HistoryDealGetInteger(deal, DEAL_POSITION_ID);
      ulong ordIn = (ulong)HistoryDealGetInteger(deal, DEAL_ORDER);
      double pRisk = 0.0, pVol = 0.0;
      if(identIn != 0 && ordIn != 0 &&
         GVGet("PEND" + (string)ordIn + "_InitRisk", pRisk) &&
         GVGet("PEND" + (string)ordIn + "_InitVol", pVol))
        {
         double existing;
         if(!PosGVGet(identIn, "InitRisk", existing)) PosGVSet(identIn, "InitRisk", pRisk);
         if(!PosGVGet(identIn, "InitVol", existing)) PosGVSet(identIn, "InitVol", pVol);
         GVDel("PEND" + (string)ordIn + "_InitRisk");
         GVDel("PEND" + (string)ordIn + "_InitVol");
         Print(TAG, " pending-origin trusted risk transferred identifier=", identIn,
               " order=", ordIn, " initRiskDist=", pRisk, " initVol=", pVol);
        }
      return;
     }
   if(entry != DEAL_ENTRY_OUT && entry != DEAL_ENTRY_OUT_BY) return;
   ulong posId = (ulong)HistoryDealGetInteger(deal, DEAL_POSITION_ID);
   if(posId == 0) return;
   if(HistoryDealGetInteger(deal, DEAL_MAGIC) != InpMagicNumber) return;
   if(HistoryDealGetString(deal, DEAL_SYMBOL) != _Symbol) return;

   double guard;
   if(GVGet("Closed" + (string)posId, guard)) return; // already accounted

   // Position identity is POSITION_IDENTIFIER == DEAL_POSITION_ID (stable).
   // The position TICKET may differ (it changes after partial closes), so
   // never test PositionSelectByTicket(posId) here.
   if(SelectPositionByIdentifier(posId)) return; // still open (e.g. partial) -> NOT final

   // final net P/L across every deal of this position -- but ONLY if every
   // deal belongs to this EA. On netting accounts a merged position's history
   // can contain foreign deals; counting them would corrupt the loss streak.
   if(!HistorySelectByPosition(posId)) return;
   double net = 0.0, gross = 0.0, comm = 0.0, swap = 0.0, fee = 0.0;
   bool allDealsOurs = true;
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      ulong d = HistoryDealGetTicket(i);
      if(d == 0) continue;
      if(HistoryDealGetInteger(d, DEAL_MAGIC) != InpMagicNumber) allDealsOurs = false;
      gross += HistoryDealGetDouble(d, DEAL_PROFIT);
      comm  += HistoryDealGetDouble(d, DEAL_COMMISSION);
      swap  += HistoryDealGetDouble(d, DEAL_SWAP);
      fee   += HistoryDealGetDouble(d, DEAL_FEE);
     }
   GVSet("Closed" + (string)posId, 1.0); // guard against replays either way
   if(!allDealsOurs)
     {
      Print(TAG, " CB NOT COUNTED positionIdentifier=", posId,
            ": history contains foreign-magic deals (possible netting merge); ownership unverified");
      return;
     }
   net = gross + comm + swap + fee;

   Print(TAG, " FINAL position result positionIdentifier=", posId,
         " gross=", DoubleToString(gross, 2),
         " commission=", DoubleToString(comm, 2),
         " swap=", DoubleToString(swap, 2),
         " fee=", DoubleToString(fee, 2),
         " NET=", DoubleToString(net, 2));

   if(net < 0.0)
     {
      g_lossStreak++;
      if(g_lossStreak >= MathMax(InpMaxLossStreak, 1))
        {
         g_haltUntil = TimeTradeServer() + InpHaltDurationMinutes * 60;
         Print(TAG, " CIRCUIT BREAKER: loss streak ", g_lossStreak,
               " -> halt until ", TimeToString(g_haltUntil));
        }
     }
   else if(net > 0.0)
     {
      g_lossStreak = 0;
     }
   // net == 0: streak unchanged (documented)
   SaveGlobalState();
  }

//+------------------------------------------------------------------+
//| Lifecycle                                                        |
//+------------------------------------------------------------------+
int OnInit()
  {
   g_prefix = BuildNamespacePrefix(); // TAG_Login_Server_Symbol_Timeframe_Magic[_Suffix]_
   MigrateLegacyGVKeys();             // copies (never deletes) pre-existing legacy keys
   g_peakEquity = 0; g_dayStartEquity = 0; g_dayKey = 0;
   g_lossStreak = 0; g_haltUntil = 0; g_lastSignalBarTime = 0;
   g_spreadAvgPoints = 0; g_spreadSamples = 0; g_nettingBlockedLogged = false;

   //--- input sanity: refuse to start with nonsense risk geometry
   if(InpRiskPercentPerTrade <= 0.0 || InpMaxTotalRiskPercent <= 0.0 ||
      InpRiskPercentPerTrade > InpMaxTotalRiskPercent)
     { Print(TAG, " INIT FAILED: risk percentages invalid"); return INIT_FAILED; }
   if(InpEMAFastPeriod <= 0 || InpEMASlowPeriod <= InpEMAFastPeriod ||
      InpRSIPeriod <= 0 || InpATRPeriod <= 0 || InpBreakoutLookback < 2)
     { Print(TAG, " INIT FAILED: indicator periods invalid"); return INIT_FAILED; }
   if(InpSL_ATR_Multiple <= 0.0 || InpTP_R_Multiple <= 0.0)
     { Print(TAG, " INIT FAILED: SL/TP multiples invalid"); return INIT_FAILED; }
   if(InpMaxOpenPositions < 1 || InpMaxSameDirection < 1)
     { Print(TAG, " INIT FAILED: position limits invalid"); return INIT_FAILED; }
   if(InpCorrelationEnabled && InpCorrelationSymbol == "")
     { Print(TAG, " INIT FAILED: correlation enabled but no symbol"); return INIT_FAILED; }

   SymSpec spec;
   if(!GetSymSpec(spec))
     { Print(TAG, " INIT FAILED: symbol specs invalid for ", _Symbol); return INIT_FAILED; }

   // hedging vs netting is logged; management keys positions by POSITION_IDENTIFIER so both work,
   // but netting accounts merge same-symbol positions (documented).
   long marginMode = AccountInfoInteger(ACCOUNT_MARGIN_MODE);
   if(IsNettingAccount())
      Print(TAG, " NETTING account: entries/management ", InpNettingExclusiveSymbolMode ?
            "allowed ONLY in exclusive-symbol mode (blocked while foreign activity exists)" :
            "BLOCKED (exclusive-symbol mode OFF) -- magic alone never proves ownership on netting");
   Print(TAG, " GV namespace=", g_prefix);
   Print(TAG, " OnInit symbol=", _Symbol,
         " accountMarginMode=", marginMode,
         " (RETAIL_HEDGING=", ACCOUNT_MARGIN_MODE_RETAIL_HEDGING,
         " RETAIL_NETTING=", ACCOUNT_MARGIN_MODE_RETAIL_NETTING, ")",
         " liveTrading=", InpEnableLiveTrading);

   g_emaFastH = iMA(_Symbol, InpSignalTimeframe, InpEMAFastPeriod, 0, MODE_EMA, PRICE_CLOSE);
   g_emaSlowH = iMA(_Symbol, InpSignalTimeframe, InpEMASlowPeriod, 0, MODE_EMA, PRICE_CLOSE);
   g_rsiH     = iRSI(_Symbol, InpSignalTimeframe, InpRSIPeriod, PRICE_CLOSE);
   g_atrH     = iATR(_Symbol, InpSignalTimeframe, InpATRPeriod);
   if(g_emaFastH == INVALID_HANDLE || g_emaSlowH == INVALID_HANDLE ||
      g_rsiH == INVALID_HANDLE || g_atrH == INVALID_HANDLE)
     { Print(TAG, " INIT FAILED: indicator handle creation failed"); return INIT_FAILED; }

   //--- restore persisted state (restart recovery)
   bool restored = LoadGlobalState();
   g_stateLoaded = restored;
   RefreshDayAndPeak();
   PruneBookkeeping();
   // re-register any surviving positions (recovered initial risk/vol/stage)
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong t = PositionGetTicket(i);
      if(t != 0 && IsOurPosition(t))
        {
         ulong ident = (ulong)PositionGetInteger(POSITION_IDENTIFIER);
         if(ident != 0) RegisterPositionIfNew(ident);
        }
     }
   Print(TAG, " OnInit done. stateRestored=", restored,
         " peakEquity=", g_peakEquity, " dayStartEquity=", g_dayStartEquity,
         " lossStreak=", g_lossStreak, " haltUntil=", TimeToString(g_haltUntil),
         " liveTrading=", InpEnableLiveTrading);
   if(!InpEnableLiveTrading)
      Print(TAG, " SIGNAL-ONLY MODE: no orders will be sent (default).");
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason)
  {
   SaveGlobalState();
   if(g_emaFastH != INVALID_HANDLE) IndicatorRelease(g_emaFastH);
   if(g_emaSlowH != INVALID_HANDLE) IndicatorRelease(g_emaSlowH);
   if(g_rsiH != INVALID_HANDLE) IndicatorRelease(g_rsiH);
   if(g_atrH != INVALID_HANDLE) IndicatorRelease(g_atrH);
   Print(TAG, " OnDeinit reason=", reason);
  }

void OnTick()
  {
   RefreshDayAndPeak();
   ManageOpenPositions();          // management runs even while halted
   if(IsNewClosedBar())
      EvaluateEntry();            // entries: closed bars only, once per bar
  }
//+------------------------------------------------------------------+
