import requests
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class TwelveDataCollector:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.twelvedata.com"
        self.symbol = "XAU/USD"
    
    def get_data(self, interval, outputsize=100):
        """
        Fetch OHLCV data from Twelve Data API
        
        Args:
            interval: Time interval (1min, 5min, 15min, 30min, 1h, 4h, 1day)
            outputsize: Number of data points to retrieve
        
        Returns:
            pandas DataFrame with OHLCV data
        """
        try:
            endpoint = f"{self.base_url}/time_series"
            params = {
                'symbol': self.symbol,
                'interval': interval,
                'outputsize': outputsize,
                'apikey': self.api_key,
                'format': 'JSON'
            }
            
            response = requests.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'values' not in data:
                logger.error(f"Invalid response from Twelve Data: {data}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(data['values'])
            
            # Convert datetime and numeric columns
            df['datetime'] = pd.to_datetime(df['datetime'])
            df['open'] = pd.to_numeric(df['open'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            df['close'] = pd.to_numeric(df['close'])
            df['volume'] = pd.to_numeric(df['volume'])
            
            # Sort by datetime (oldest first)
            df = df.sort_values('datetime').reset_index(drop=True)
            
            logger.info(f"Successfully fetched {len(df)} candles for {interval} timeframe")
            return df
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Error processing data: {e}")
            return None
    
    def get_current_price(self):
        """Get current real-time price"""
        try:
            endpoint = f"{self.base_url}/price"
            params = {
                'symbol': self.symbol,
                'apikey': self.api_key
            }
            
            response = requests.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'price' in data:
                return float(data['price'])
            return None
            
        except Exception as e:
            logger.error(f"Error fetching current price: {e}")
            return None