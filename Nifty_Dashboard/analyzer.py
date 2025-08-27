import pandas as pd
import numpy as np
from datetime import datetime, time, timedelta
import yfinance as yf
import warnings
from colorama import Fore, Style, init

warnings.filterwarnings('ignore')
init(autoreset=True)

class NiftyMasterAnalyzer:
    def __init__(self):
        self.symbol = '^NSEI'
        self.sgx_symbol = 'NQ=F'
        self.indicators = {}
        self.now = datetime.now()
        self.current_date = self.now.strftime('%Y-%m-%d')
        self.strike_interval = 50
        self.market_open = self.check_market_open()

    def check_market_open(self):
        current_time = self.now.time()
        if self.now.weekday() < 5:
            if (current_time > time(9, 15) and current_time < time(15, 30)):
                return True
            elif (current_time == time(9, 15) or 
                 (current_time >= time(9, 15) and current_time <= time(15, 30))):
                return True
        return False

    def get_correct_trading_days(self):
        try:
            nifty = yf.Ticker(self.symbol)
            hist = nifty.history(period='10d')
            trading_days = hist.index.strftime('%Y-%m-%d').tolist()
            current_in_data = self.current_date in trading_days

            if current_in_data and self.market_open:
                current_idx = trading_days.index(self.current_date)
                prev_idx = current_idx - 1 if current_idx > 0 else 0
                current_date = trading_days[current_idx]
                prev_date = trading_days[prev_idx]
            else:
                current_date = trading_days[-1]
                prev_date = trading_days[-2] if len(trading_days) > 1 else trading_days[-1]
            return current_date, prev_date
        except Exception as e:
            return self.current_date, (self.now - timedelta(days=1)).strftime('%Y-%m-%d')

    def fetch_nifty_data(self):
        try:
            current_date, prev_date = self.get_correct_trading_days()
            nifty = yf.Ticker(self.symbol)
            hist = nifty.history(period='10d')
            current_data = hist.loc[hist.index == current_date]
            prev_data = hist.loc[hist.index == prev_date]
            if len(current_data) == 0 or len(prev_data) == 0:
                return False
            current_data = current_data.iloc[0]
            prev_data = prev_data.iloc[0]
            change_pct = ((current_data['Close'] - prev_data['Close']) / prev_data['Close']) * 100
            self.indicators['Nifty Live'] = {
                'date': current_date,
                'open': current_data['Open'],
                'high': current_data['High'],
                'low': current_data['Low'],
                'lastPrice': current_data['Close'],
                'previousClose': prev_data['Close'],
                'change': current_data['Close'] - prev_data['Close'],
                'pChange': change_pct,
                'totalTradedVolume': current_data['Volume'],
                'source': 'YFinance',
                'previous_date': prev_date
            }
            return True
        except:
            return False

    def fetch_global_markets(self):
        try:
            indices = {'^GSPC': 'S&P 500','^DJI': 'Dow Jones','^IXIC': 'NASDAQ','^VIX': 'VIX'}
            global_data = {}
            for symbol, name in indices.items():
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='2d')
                    if len(hist) >= 2:
                        current = hist['Close'].iloc[-1]
                        previous = hist['Close'].iloc[-2]
                        change = ((current - previous) / previous) * 100
                        global_data[name] = {
                            'current': current,'previous': previous,
                            'change': change,'trend': 'BULLISH' if change > 0 else 'BEARISH'
                        }
                except:
                    continue
            self.indicators['Global Markets'] = global_data
            return True
        except:
            return False

    def fetch_derivatives_data(self):
        try:
            if 'Nifty Live' not in self.indicators:
                return False
            nifty_data = self.indicators['Nifty Live']
            current_price = nifty_data['lastPrice']
            change = nifty_data['pChange']
            if change > 1.0:
                pcr = 0.85; max_pain = round(current_price / self.strike_interval) * self.strike_interval - 100
                oi_scenario = "LONG_BUILDUP"; oi_sentiment = "BULLISH"
            elif change < -1.0:
                pcr = 1.25; max_pain = round(current_price / self.strike_interval) * self.strike_interval + 100
                oi_scenario = "SHORT_BUILDUP"; oi_sentiment = "BEARISH"
            else:
                pcr = 1.05; max_pain = round(current_price / self.strike_interval) * self.strike_interval
                oi_scenario = "NEUTRAL"; oi_sentiment = "NEUTRAL"
            self.indicators['Derivatives'] = {
                'pcr': pcr,'max_pain': max_pain,
                'oi_scenario': oi_scenario,'oi_sentiment': oi_sentiment,
                'current_price': current_price,'strike_interval': self.strike_interval
            }
            return True
        except:
            return False

    def calculate_technical_indicators(self):
        try:
            nifty = yf.Ticker(self.symbol)
            hist = nifty.history(period='30d')
            hist['MA20'] = hist['Close'].rolling(window=20).mean()
            hist['MA50'] = hist['Close'].rolling(window=50).mean()
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            hist['RSI'] = 100 - (100 / (1 + rs))
            current_rsi = hist['RSI'].iloc[-1]
            ma20 = hist['MA20'].iloc[-1]
            ma50 = hist['MA50'].iloc[-1]
            if 'Nifty Live' in self.indicators:
                current_price = self.indicators['Nifty Live']['lastPrice']
                if current_price > ma20 > ma50: trend = "BULLISH"
                elif current_price < ma20 < ma50: trend = "BEARISH"
                else: trend = "NEUTRAL"
                self.indicators['Technical'] = {
                    'current_price': current_price,'ma20': ma20,'ma50': ma50,
                    'rsi': current_rsi,'trend': trend,
                    'price_vs_ma20': 'ABOVE' if current_price > ma20 else 'BELOW',
                    'price_vs_ma50': 'ABOVE' if current_price > ma50 else 'BELOW'
                }
            return True
        except:
            return False

    def determine_overall_trend(self):
        trend_scores = {'BULLISH': 0,'BEARISH': 0,'NEUTRAL': 0}
        reasons = []
        if 'Nifty Live' in self.indicators:
            change = self.indicators['Nifty Live']['pChange']
            if change > 0.5: trend_scores['BULLISH'] += 1; reasons.append(f"Price up {change:+.2f}%")
            elif change < -0.5: trend_scores['BEARISH'] += 1; reasons.append(f"Price down {change:+.2f}%")
            else: trend_scores['NEUTRAL'] += 1; reasons.append("Price relatively unchanged")
        if 'Technical' in self.indicators:
            tech = self.indicators['Technical']
            if tech['trend'] == 'BULLISH': trend_scores['BULLISH'] += 1; reasons.append("Technical trend bullish")
            elif tech['trend'] == 'BEARISH': trend_scores['BEARISH'] += 1; reasons.append("Technical trend bearish")
            else: trend_scores['NEUTRAL'] += 1; reasons.append("Technical trend neutral")
            if tech['rsi'] < 30: trend_scores['BULLISH'] += 1; reasons.append("Oversold (RSI < 30)")
            elif tech['rsi'] > 70: trend_scores['BEARISH'] += 1; reasons.append("Overbought (RSI > 70)")
        if 'Global Markets' in self.indicators:
            global_data = self.indicators['Global Markets']
            bullish_global = sum(1 for d in global_data.values() if d['change'] > 0)
            bearish_global = sum(1 for d in global_data.values() if d['change'] < 0)
            if bullish_global > bearish_global: trend_scores['BULLISH'] += 1; reasons.append("Global markets mostly positive")
            elif bearish_global > bullish_global: trend_scores['BEARISH'] += 1; reasons.append("Global markets mostly negative")
            else: trend_scores['NEUTRAL'] += 1; reasons.append("Global markets mixed")
        if 'Derivatives' in self.indicators:
            deriv = self.indicators['Derivatives']
            if deriv['oi_sentiment'] == 'BULLISH': trend_scores['BULLISH'] += 1; reasons.append(f"Derivatives: {deriv['oi_scenario']} (Bullish)")
            elif deriv['oi_sentiment'] == 'BEARISH': trend_scores['BEARISH'] += 1; reasons.append(f"Derivatives: {deriv['oi_scenario']} (Bearish)")
            else: trend_scores['NEUTRAL'] += 1; reasons.append("Derivatives sentiment neutral")
            if deriv['pcr'] < 0.9: trend_scores['BULLISH'] += 1; reasons.append(f"Bullish PCR ({deriv['pcr']})")
            elif deriv['pcr'] > 1.1: trend_scores['BEARISH'] += 1; reasons.append(f"Bearish PCR ({deriv['pcr']})")
        if trend_scores['BULLISH'] > trend_scores['BEARISH'] and trend_scores['BULLISH'] > trend_scores['NEUTRAL']:
            overall_trend = "BULLISH"
        elif trend_scores['BEARISH'] > trend_scores['BULLISH'] and trend_scores['BEARISH'] > trend_scores['NEUTRAL']:
            overall_trend = "BEARISH"
        else:
            overall_trend = "NEUTRAL"
        confidence = max(trend_scores.values()) / sum(trend_scores.values()) * 100
        return overall_trend, confidence, reasons, trend_scores

    def get_market_outlook_summary(self):
        """Main function that will be used by dashboard & notifier"""
        self.fetch_nifty_data()
        self.fetch_global_markets()
        self.fetch_derivatives_data()
        self.calculate_technical_indicators()
        overall_trend, confidence, reasons, trend_scores = self.determine_overall_trend()
        summary = []
        summary.append("📊 NIFTY Market Insight")
        summary.append(f"Overall Trend: {overall_trend}")
        summary.append(f"Confidence: {confidence:.1f}%")
        summary.append(f"Signals → Bullish: {trend_scores['BULLISH']}, Bearish: {trend_scores['BEARISH']}, Neutral: {trend_scores['NEUTRAL']}")
        summary.append("\nKey Factors:")
        for i, reason in enumerate(reasons, 1):
            summary.append(f"{i}. {reason}")
        summary.append("\nTrading Insight:")
        if overall_trend == "BULLISH":
            summary.append("• Bias towards LONG positions")
            summary.append("• Look for buying opportunities on dips")
        elif overall_trend == "BEARISH":
            summary.append("• Bias towards SHORT positions")
            summary.append("• Look for selling opportunities on rallies")
        else:
            summary.append("• Market in consolidation phase")
            summary.append("• Consider range-bound strategies")
        summary.append("\n⚠️ Disclaimer: Educational use only. Trade at your own risk.")
        return "\n".join(summary)

# Wrapper function for dashboard
def get_market_outlook():
    analyzer = NiftyMasterAnalyzer()
    return analyzer.get_market_outlook_summary()
