//+------------------------------------------------------------------+
//| Guardian Server Clock Probe                                      |
//| Read-only diagnostic: no orders, positions, or account fields.   |
//+------------------------------------------------------------------+
#property strict
#property script_show_inputs

input int Samples = 5;
input int IntervalSeconds = 1;
input string OutputFile = "GuardianClockProbe.csv";

void OnStart()
{
   if(Samples < 1 || Samples > 1000 || IntervalSeconds < 1 || IntervalSeconds > 3600)
   {
      Print("Invalid probe settings.");
      return;
   }

   int handle = FileOpen(OutputFile, FILE_WRITE|FILE_CSV|FILE_COMMON|FILE_ANSI, ',');
   if(handle == INVALID_HANDLE)
   {
      PrintFormat("FileOpen failed: %d", GetLastError());
      return;
   }

   FileWrite(handle,
      "sample",
      "time_trade_server",
      "time_current_last_quote",
      "time_gmt_pc_derived",
      "time_local_pc",
      "server_minus_gmt_seconds",
      "local_minus_gmt_seconds",
      "server_minus_local_seconds");

   for(int i = 0; i < Samples && !IsStopped(); i++)
   {
      datetime server_time = TimeTradeServer();
      datetime quote_time = TimeCurrent();
      datetime gmt_time = TimeGMT();
      datetime local_time = TimeLocal();

      FileWrite(handle,
         i + 1,
         TimeToString(server_time, TIME_DATE|TIME_SECONDS),
         TimeToString(quote_time, TIME_DATE|TIME_SECONDS),
         TimeToString(gmt_time, TIME_DATE|TIME_SECONDS),
         TimeToString(local_time, TIME_DATE|TIME_SECONDS),
         (long)(server_time - gmt_time),
         (long)(local_time - gmt_time),
         (long)(server_time - local_time));

      FileFlush(handle);
      if(i + 1 < Samples)
         Sleep(IntervalSeconds * 1000);
   }

   FileClose(handle);
   PrintFormat("Guardian clock probe saved to Common Files: %s", OutputFile);
   PrintFormat("Common data path: %s", TerminalInfoString(TERMINAL_COMMONDATA_PATH));
   Print("NOTE: TimeGMT depends on the computer's configured clock/timezone; verify Windows time sync.");
}
