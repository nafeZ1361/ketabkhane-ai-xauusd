import unittest

from xauusd_research.ml_engine.feedback_loop import AdaptiveFeedbackLoop, TradeRecord
from xauusd_research.ml_engine.regime_tree import MarketRegime


def trade(i, pnl, gross, regime):
    return TradeRecord(trade_id=f"t{i}", entry_time="2024-01-01T00:00:00", exit_time="2024-01-01T01:00:00",
                       direction=1, entry_price=100.0, exit_price=100.0 + pnl, pnl=pnl, gross_pnl=gross,
                       costs=0.1, entry_regime=regime, exit_regime=regime, bars_held=10)


class FeedbackDenominatorTests(unittest.TestCase):
    def test_chop_share_is_measured_over_losses_not_all_trades(self):
        loop = AdaptiveFeedbackLoop()
        base = loop.params.min_trend_confidence
        for i in range(9):  # winners must not dilute the loss-share
            loop.diagnose_trade(trade(i, 1.0, 1.1, MarketRegime.BULL_TREND))
        loop.diagnose_trade(trade(99, -1.0, -0.9, MarketRegime.CHOPPY_RANGE))
        # the only loss is a chop whipsaw: 100% of losses, so the adjustment must fire
        adapted = loop.adapt_parameters()
        self.assertGreater(adapted.min_trend_confidence, base)

    def test_no_losses_means_no_chop_adjustment(self):
        loop = AdaptiveFeedbackLoop()
        base = loop.params.min_trend_confidence
        for i in range(5):
            loop.diagnose_trade(trade(i, 1.0, 1.1, MarketRegime.BULL_TREND))
        self.assertEqual(loop.adapt_parameters().min_trend_confidence, base)


if __name__ == "__main__":
    unittest.main()
