import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class SignalGenerator:
    
    def __init__(self):
        self.signal_threshold = 0.6  # 60% confidence to generate signal
    
    def calculate_signal_strength(self, m5_data, m15_data, h1_data, 
                                  m5_ind, m15_ind, h1_ind):
        """
        Calculate signal strength based on multiple timeframes and indicators
        Returns: (direction, strength, reasons)
        """
        reasons = []
        bullish_score = 0
        bearish_score = 0
        total_checks = 0
        
        # Get current candles
        m5_current = m5_ind.iloc[-1]
        m15_current = m15_ind.iloc[-1]
        h1_current = h1_ind.iloc[-1]
        
        # --- M5 Analysis (Primary Entry Trigger) ---
        
        # RSI on M5
        total_checks += 1
        if m5_current['rsi'] < 30:
            bullish_score += 1
            reasons.append("M5 RSI oversold at {:.1f}".format(m5_current['rsi']))
        elif m5_current['rsi'] > 70:
            bearish_score += 1
            reasons.append("M5 RSI overbought at {:.1f}".format(m5_current['rsi']))
        
        # Bollinger Bands on M5
        total_checks += 1
        if m5_current['close'] < m5_current['bb_lower']:
            bullish_score += 1
            reasons.append("M5 price bounced off lower Bollinger Band")
        elif m5_current['close'] > m5_current['bb_upper']:
            bearish_score += 1
            reasons.append("M5 price rejected at upper Bollinger Band")
        
        # Stochastic on M5
        total_checks += 1
        if m5_current['stoch_k'] < 20 and m5_current['stoch_k'] > m5_current['stoch_d']:
            bullish_score += 1
            reasons.append("M5 Stochastic bullish crossover in oversold zone")
        elif m5_current['stoch_k'] > 80 and m5_current['stoch_k'] < m5_current['stoch_d']:
            bearish_score += 1
            reasons.append("M5 Stochastic bearish crossover in overbought zone")
        
        # Candlestick pattern on M5
        total_checks += 1
        pattern = m5_current['pattern']
        if pattern in ['bullish_engulfing', 'hammer']:
            bullish_score += 1
            reasons.append(f"M5 bullish pattern: {pattern}")
        elif pattern in ['bearish_engulfing', 'shooting_star']:
            bearish_score += 1
            reasons.append(f"M5 bearish pattern: {pattern}")
        
        # --- M15 Confirmation ---
        
        # RSI on M15
        total_checks += 1
        if m15_current['rsi'] < 40:
            bullish_score += 0.7
            reasons.append("M15 RSI supports bullish ({:.1f})".format(m15_current['rsi']))
        elif m15_current['rsi'] > 60:
            bearish_score += 0.7
            reasons.append("M15 RSI supports bearish ({:.1f})".format(m15_current['rsi']))
        
        # Price vs BB Middle on M15
        total_checks += 1
        if m15_current['close'] > m15_current['bb_middle']:
            bullish_score += 0.5
            reasons.append("M15 price above BB middle (bullish)")
        else:
            bearish_score += 0.5
            reasons.append("M15 price below BB middle (bearish)")
        
        # --- H1 Trend Detection ---
        
        # ADX on H1 (trend strength)
        total_checks += 1
        if h1_current['adx'] > 25:
            if h1_current['di_plus'] > h1_current['di_minus']:
                bullish_score += 1
                reasons.append("H1 strong uptrend (ADX: {:.1f})".format(h1_current['adx']))
            else:
                bearish_score += 1
                reasons.append("H1 strong downtrend (ADX: {:.1f})".format(h1_current['adx']))
        else:
            reasons.append("H1 weak trend (ADX: {:.1f})".format(h1_current['adx']))
        
        # Price vs BB on H1
        total_checks += 1
        if h1_current['close'] > h1_current['bb_middle']:
            bullish_score += 0.5
            reasons.append("H1 price in upper BB range")
        else:
            bearish_score += 0.5
            reasons.append("H1 price in lower BB range")
        
        # Determine direction and strength
        if bullish_score > bearish_score:
            direction = "BUY"
            strength = bullish_score / total_checks
        elif bearish_score > bullish_score:
            direction = "SELL"
            strength = bearish_score / total_checks
        else:
            direction = None
            strength = 0
        
        return direction, strength, reasons
    
    def calculate_levels(self, direction, current_price, m5_data, m15_data):
        """Calculate entry, stop loss, and take profit levels"""
        m5_atr = (m5_data['high'] - m5_data['low']).tail(14).mean()
        
        if direction == "BUY":
            entry = current_price
            stop_loss = entry - (1.5 * m5_atr)
            tp1 = entry + (1.5 * m5_atr)
            tp2 = entry + (2.5 * m5_atr)
            tp3 = entry + (4 * m5_atr)
        else:  # SELL
            entry = current_price
            stop_loss = entry + (1.5 * m5_atr)
            tp1 = entry - (1.5 * m5_atr)
            tp2 = entry - (2.5 * m5_atr)
            tp3 = entry - (4 * m5_atr)
        
        return {
            'entry': entry,
            'stop_loss': stop_loss,
            'tp1': tp1,
            'tp2': tp2,
            'tp3': tp3
        }
    
    def determine_risk_level(self, strength, news_alert, h1_trend, m15_trend):
        """Determine risk classification"""
        if news_alert:
            return "High-Risk (News Event)"
        
        if strength > 0.75 and h1_trend != "neutral" and m15_trend == h1_trend:
            return "Conservative"
        elif strength > 0.65:
            return "Swing"
        else:
            return "Scalp"
    
    def generate_signal(self, h1_data, m15_data, m5_data, 
                       h1_ind, m15_ind, m5_ind, news_alert):
        """
        Main signal generation function
        Returns signal dict or None
        """
        try:
            # Calculate signal strength
            direction, strength, reasons = self.calculate_signal_strength(
                m5_data, m15_data, h1_data,
                m5_ind, m15_ind, h1_ind
            )
            
            # Check if signal meets threshold
            if direction is None or strength < self.signal_threshold:
                logger.debug(f"Signal strength {strength:.2f} below threshold {self.signal_threshold}")
                return None
            
            # Get current price
            current_price = m5_data.iloc[-1]['close']
            
            # Calculate trading levels
            levels = self.calculate_levels(direction, current_price, m5_data, m15_data)
            
            # Get trends
            from indicators import TechnicalIndicators
            ti = TechnicalIndicators()
            h1_trend = ti.get_trend(h1_ind)
            m15_trend = ti.get_trend(m15_ind)
            m5_trend = ti.get_trend(m5_ind)
            
            # Determine risk level
            risk_level = self.determine_risk_level(strength, news_alert, h1_trend, m15_trend)
            
            # Format reasons
            reason_text = " + ".join(reasons[:4])  # Top 4 reasons
            
            # Build signal
            signal = {
                'direction': direction,
                'entry': levels['entry'],
                'stop_loss': levels['stop_loss'],
                'tp1': levels['tp1'],
                'tp2': levels['tp2'],
                'tp3': levels['tp3'],
                'h1_trend': h1_trend.upper(),
                'm15_trend': m15_trend.upper(),
                'm5_trend': m5_trend.upper(),
                'risk_level': risk_level,
                'reason': reason_text,
                'news_alert': news_alert if news_alert else "",
                'timestamp': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S'),
                'strength': strength
            }
            
            logger.info(f"Signal generated: {direction} with strength {strength:.2f}")
            return signal
            
        except Exception as e:
            logger.error(f"Error generating signal: {e}", exc_info=True)
            return None