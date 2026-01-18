import os
import time
import logging
from datetime import datetime, timezone
from dotenv import load_dotenv
from telegram import Bot
from data_collector import TwelveDataCollector
from indicators import TechnicalIndicators
from signal_generator import SignalGenerator
from high_impact_news import NewsMonitor

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class XAUUSDTradingBot:
    def __init__(self):
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.twelve_data_key = os.getenv('TWELVE_DATA_API_KEY')
        
        if not all([self.telegram_token, self.telegram_chat_id, self.twelve_data_key]):
            raise ValueError("Missing required environment variables")
        
        self.bot = Bot(token=self.telegram_token)
        self.data_collector = TwelveDataCollector(self.twelve_data_key)
        self.indicators = TechnicalIndicators()
        self.signal_generator = SignalGenerator()
        self.news_monitor = NewsMonitor()
        
        self.last_signal_time = None
        self.min_signal_interval = 300  # 5 minutes between signals
        
        logger.info("XAUUSD Trading Bot initialized successfully")
    
    def is_trading_hours(self):
        """Check if current time is within trading hours (GMT)"""
        current_time = datetime.now(timezone.utc)
        hour = current_time.hour
        
        # Session 1: 00:00 - 03:00
        # Session 2: 07:00 - 11:00
        # Session 3: 12:00 - 20:00
        if (0 <= hour < 3) or (7 <= hour < 11) or (12 <= hour < 20):
            return True
        return False
    
    def format_telegram_message(self, signal):
        """Format trading signal for Telegram"""
        direction_emoji = "🟢" if signal['direction'] == 'BUY' else "🔴"
        
        message = f"""
{direction_emoji} *{signal['direction']} XAUUSD Signal* {direction_emoji}

📊 *Entry Price:* {signal['entry']:.2f}
🛑 *Stop Loss:* {signal['stop_loss']:.2f}
🎯 *Take Profit 1:* {signal['tp1']:.2f}
🎯 *Take Profit 2:* {signal['tp2']:.2f}
🎯 *Take Profit 3:* {signal['tp3']:.2f}

📈 *Trend Analysis:*
• H1: {signal['h1_trend']}
• M15: {signal['m15_trend']}
• M5: {signal['m5_trend']}

⚡ *Risk Level:* {signal['risk_level']}

💡 *Reason for Trade:*
{signal['reason']}

{signal['news_alert']}

🕐 *Signal Time:* {signal['timestamp']} GMT
        """
        
        return message.strip()
    
    def send_telegram_signal(self, signal):
        """Send signal to Telegram"""
        try:
            message = self.format_telegram_message(signal)
            self.bot.send_message(
                chat_id=self.telegram_chat_id,
                text=message,
                parse_mode='Markdown'
            )
            logger.info(f"Signal sent: {signal['direction']} at {signal['entry']}")
            return True
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    def analyze_and_signal(self):
        """Main analysis and signal generation logic"""
        try:
            # Check if it's trading hours
            if not self.is_trading_hours():
                logger.debug("Outside trading hours, skipping analysis")
                return
            
            # Check minimum interval between signals
            current_time = time.time()
            if self.last_signal_time and (current_time - self.last_signal_time) < self.min_signal_interval:
                return
            
            # Collect data for all timeframes
            logger.info("Collecting market data...")
            h1_data = self.data_collector.get_data('1h', outputsize=100)
            m15_data = self.data_collector.get_data('15min', outputsize=100)
            m5_data = self.data_collector.get_data('5min', outputsize=100)
            
            if h1_data is None or m15_data is None or m5_data is None:
                logger.warning("Failed to collect data for one or more timeframes")
                return
            
            # Calculate indicators for each timeframe
            logger.info("Calculating indicators...")
            h1_indicators = self.indicators.calculate_all(h1_data)
            m15_indicators = self.indicators.calculate_all(m15_data)
            m5_indicators = self.indicators.calculate_all(m5_data)
            
            # Check for high-impact news
            news_alert = self.news_monitor.check_upcoming_news()
            
            # Generate signal
            signal = self.signal_generator.generate_signal(
                h1_data, m15_data, m5_data,
                h1_indicators, m15_indicators, m5_indicators,
                news_alert
            )
            
            if signal:
                logger.info(f"Signal generated: {signal['direction']}")
                if self.send_telegram_signal(signal):
                    self.last_signal_time = current_time
            else:
                logger.debug("No signal generated")
                
        except Exception as e:
            logger.error(f"Error in analyze_and_signal: {e}", exc_info=True)
    
    def run(self):
        """Main bot loop"""
        logger.info("Starting XAUUSD Trading Bot...")
        
        # Send startup message
        try:
            self.bot.send_message(
                chat_id=self.telegram_chat_id,
                text="🤖 *XAUUSD Trading Bot Started*\n\nBot is now monitoring the market 24/7.",
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Error sending startup message: {e}")
        
        while True:
            try:
                self.analyze_and_signal()
                time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                logger.info("Bot stopped by user")
                break
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}", exc_info=True)
                time.sleep(60)

if __name__ == "__main__":
    bot = XAUUSDTradingBot()
    bot.run()