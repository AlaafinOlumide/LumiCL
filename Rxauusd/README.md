# XAUUSD Trading Bot

A 24/7 automated trading bot for Gold (XAUUSD) that analyzes multiple timeframes and sends trading signals to Telegram.

## Features

- **Multi-Timeframe Analysis**: M5, M15, and H1 charts
- **Technical Indicators**: Bollinger Bands, RSI, Stochastic Oscillator, ADX, Candlestick Patterns
- **Telegram Notifications**: Real-time signals with entry, stop loss, and take profit levels
- **News Integration**: Monitors high-impact news events
- **Active Trading Hours**: Operates during optimal market hours (GMT)
- **24/7 Deployment Ready**: Designed for Render.com

## Trading Hours (GMT)

- Session 1: 00:00 - 03:00 (Asian session)
- Session 2: 07:00 - 11:00 (London session)
- Session 3: 12:00 - 20:00 (London/NY session)

## Prerequisites

### API Keys Required

1. **Telegram Bot Token**
   - Go to Telegram and search for [@BotFather](https://t.me/botfather)
   - Send `/newbot` and follow instructions
   - Copy the bot token provided

2. **Telegram Chat ID**
   - Start a chat with your bot
   - Send any message
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find your `chat_id` in the response

3. **Twelve Data API Key**
   - Sign up at [TwelveData](https://twelvedata.com/)
   - Get your free API key from dashboard
   - Free tier: 800 requests/day (sufficient for this bot)

4. **News API Key** (Optional but recommended)
   - Sign up at [NewsAPI](https://newsapi.org/)
   - Get your free API key
   - Free tier: 100 requests/day

## Installation

### Local Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd xauusd-trading-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

4. **Run the bot**
```bash
python main.py
```

### Deploy on Render

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your-github-repo>
git push -u origin main
```

2. **Create Render Account**
   - Sign up at [Render.com](https://render.com/)

3. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: xauusd-trading-bot
     - **Environment**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `python main.py`

4. **Add Environment Variables**
   - Go to "Environment" tab
   - Add all variables from `.env.example`:
     - `TELEGRAM_BOT_TOKEN`
     - `TELEGRAM_CHAT_ID`
     - `TWELVE_DATA_API_KEY`
     - `NEWS_API_KEY` (optional)

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Bot will start automatically!

## Project Structure

```
xauusd-trading-bot/
├── main.py                 # Main bot logic and loop
├── data_collector.py       # Twelve Data API integration
├── indicators.py           # Technical indicators calculation
├── signal_generator.py     # Signal generation logic
├── high_impact_news.py     # News monitoring
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore file
└── README.md              # This file
```

## Signal Format

Each Telegram signal includes:

- **Direction**: BUY/SELL with emoji
- **Entry Price**: Specific entry level
- **Stop Loss**: Risk management level
- **Take Profit Levels**: TP1, TP2, TP3
- **Trend Analysis**: H1, M15, M5 trends
- **Risk Level**: Scalp, Swing, Conservative, or High-Risk
- **Reason for Trade**: Clear explanation of signal logic
- **News Alert**: Warning if high-impact news detected
- **Timestamp**: Signal generation time (GMT)

## Example Signal

```
🟢 BUY XAUUSD Signal 🟢

📊 Entry Price: 2034.50
🛑 Stop Loss: 2029.20
🎯 Take Profit 1: 2039.80
🎯 Take Profit 2: 2044.25
🎯 Take Profit 3: 2051.70

📈 Trend Analysis:
• H1: BULLISH
• M15: BULLISH
• M5: BULLISH

⚡ Risk Level: Conservative

💡 Reason for Trade:
M5 RSI oversold at 28.5 + M5 price bounced off lower Bollinger Band + M15 RSI supports bullish (42.3) + H1 strong uptrend (ADX: 32.1)

🕐 Signal Time: 2025-01-16 14:35:22 GMT
```

## Configuration

### Adjusting Signal Sensitivity

Edit `signal_generator.py`:

```python
self.signal_threshold = 0.6  # Lower = more signals, Higher = fewer but stronger
```

### Modifying Trading Hours

Edit `main.py` in the `is_trading_hours()` method:

```python
if (0 <= hour < 3) or (7 <= hour < 11) or (12 <= hour < 20):
    return True
```

### Changing Indicator Parameters

Edit `indicators.py` to adjust:
- Bollinger Bands period/deviation
- RSI period
- Stochastic K/D periods
- ADX period

## Monitoring

- Check logs: `trading_bot.log`
- Monitor Telegram for signals
- Check Render dashboard for uptime

## Troubleshooting

### No Signals Generated
- Check if current time is within trading hours
- Verify API keys are correct
- Check logs for errors
- Ensure Twelve Data API has available requests

### Telegram Not Working
- Verify bot token is correct
- Ensure chat_id is accurate
- Check if bot is added to the chat

### API Rate Limits
- Twelve Data free tier: 800 requests/day
- Bot checks every 60 seconds = ~1440 checks/day
- With 3 timeframes = ~150 API calls/day (well within limits)

## Disclaimer

**This bot is for educational purposes only.**

- Not financial advice
- Past performance doesn't guarantee future results
- Always use proper risk management
- Test thoroughly before live trading
- Author not responsible for any trading losses

## License

MIT License - Feel free to modify and use

## Support

For issues or questions:
- Check the logs first
- Review Render deployment logs
- Verify all API keys are valid
- Ensure sufficient API quota remains

## Future Enhancements

Potential improvements:
- Database for signal history
- Performance tracking
- Multiple symbol support
- Advanced risk management
- Backtesting module
- Web dashboard

---

**Happy Trading! 📈**