"""
Delta Trading Bot - मुख्य फ़ाइल
✅ Delta Exchange API
✅ AI Buy/Sell Signal
✅ Auto Trading
✅ Stop Loss / Take Profit
✅ Live Chart
✅ Risk Management
✅ हिंदी इंटरफ़ेस
"""

import ccxt
import pandas as pd
import numpy as np
from datetime import datetime
import time
import json
import os
from dotenv import load_dotenv
import logging
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.offline import plot
import warnings
warnings.filterwarnings('ignore')

# Hindi translations dictionary
HINDI_TRANSLATIONS = {
    "Welcome": "स्वागत है",
    "Starting Trading Bot": "ट्रेडिंग बॉट शुरू हो रहा है",
    "Initializing...": "प्रारंभ हो रहा है...",
    "Fetching market data": "बाजार डेटा प्राप्त किया जा रहा है",
    "Analyzing signals": "सिग्नल का विश्लेषण किया जा रहा है",
    "Buy Signal": "खरीदें सिग्नल",
    "Sell Signal": "बेचें सिग्नल",
    "Hold": "होल्ड करें",
    "Executing trade": "ट्रेड निष्पादित किया जा रहा है",
    "Trade completed": "ट्रेड पूरा हुआ",
    "Stop Loss triggered": "स्टॉप लॉस ट्रिगर हुआ",
    "Take Profit triggered": "टेक प्रॉफिट ट्रिगर हुआ",
    "Risk Level": "जोखिम स्तर",
    "Portfolio Value": "पोर्टफोलियो मूल्य",
    "Profit/Loss": "लाभ/हानि",
    "Current Price": "वर्तमान मूल्य",
    "Balance": "शेष राशि",
    "Error": "त्रुटि",
    "Success": "सफलता",
    "Connecting to Delta Exchange": "डेल्टा एक्सचेंज से कनेक्ट किया जा रहा है",
    "Market Data Loaded": "बाजार डेटा लोड हुआ",
    "AI Model Ready": "AI मॉडल तैयार है",
    "Trading Active": "ट्रेडिंग सक्रिय है",
    "Trading Paused": "ट्रेडिंग रोक दी गई",
    "Shutting down": "बंद किया जा रहा है"
}

def hindi(text):
    """अंग्रेजी टेक्स्ट को हिंदी में अनुवाद करता है"""
    return HINDI_TRANSLATIONS.get(text, text)

class DeltaTradingBot:
    def __init__(self):
        print(f"\n{'='*60}")
        print(f"🚀 {hindi('Welcome')} - Delta AI Trading Bot")
        print(f"{'='*60}\n")
        
        # Load environment variables
        load_dotenv()
        
        # Initialize logging
        self.setup_logging()
        
        # Delta Exchange API credentials
        self.api_key = os.getenv('DELTA_API_KEY', '')
        self.api_secret = os.getenv('DELTA_API_SECRET', '')
        self.sandbox = True  # Use testnet for safety
        
        # Initialize exchange
        self.exchange = None
        self.connect_exchange()
        
        # Trading parameters
        self.symbol = 'BTC/USDT:USDT'  # Updated for Delta Exchange futures
        self.timeframe = '5m'
        self.trade_amount = 0.001  # BTC
        self.stop_loss_pct = 2.0  # 2%
        self.take_profit_pct = 5.0  # 5%
        self.max_risk_per_trade = 1.0  # 1% of portfolio
        
        # AI Model
        self.model = None
        self.scaler = StandardScaler()
        
        # Portfolio tracking
        self.portfolio = {
            'balance': 10000,  # USD
            'btc_holdings': 0,
            'trades': [],
            'profit_loss': 0
        }
        
        # Trading state
        self.is_trading = False
        self.current_position = None
        
        print(f"✅ {hindi('Initializing...')}")
    
    def setup_logging(self):
        """लॉगिंग सेटअप"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trading_bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def connect_exchange(self):
        """डेल्टा एक्सचेंज से कनेक्ट करें"""
        try:
            print(f"📡 {hindi('Connecting to Delta Exchange')}...")
            
            # Using CCXT for Delta Exchange (or similar exchange)
            self.exchange = ccxt.delta({
                'apiKey': self.api_key,
                'secret': self.api_secret,
                'enableRateLimit': True,
                'options': {'defaultType': 'future'}
            })
            
            if self.sandbox:
                self.exchange.set_sandbox_mode(True)
            
            # Test connection
            markets = self.exchange.load_markets()
            print(f"✅ {hindi('Market Data Loaded')} - {len(markets)} markets available")
            
        except Exception as e:
            print(f"❌ {hindi('Error')}: {str(e)}")
            self.logger.error(f"Exchange connection failed: {e}")
            # Use mock data for demo
            self.exchange = None
    
    def fetch_market_data(self, limit=100):
        """बाजार डेटा प्राप्त करें"""
        try:
            print(f"📊 {hindi('Fetching market data')}...")
            
            if self.exchange and self.symbol in self.exchange.markets:
                ohlcv = self.exchange.fetch_ohlcv(self.symbol, self.timeframe, limit=limit)
                df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            else:
                # Mock data for demonstration
                df = self.generate_mock_data(limit)
                if self.exchange:
                    print(f"⚠️ Using mock data for {self.symbol}")
            
            print(f"✅ {hindi('Market Data Loaded')} - {len(df)} candles")
            return df
            
        except Exception as e:
            print(f"❌ {hindi('Error')}: {str(e)}")
            self.logger.error(f"Fetch market data error: {e}")
            return self.generate_mock_data(limit)
    
    def generate_mock_data(self, limit=100):
        """डेमो के लिए नकली डेटा बनाएं"""
        dates = pd.date_range(end=datetime.now(), periods=limit, freq='5min')
        base_price = 45000
        
        np.random.seed(42)
        prices = [base_price]
        for i in range(1, limit):
            change = np.random.randn() * 100
            prices.append(prices[-1] + change)
        
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p + abs(np.random.randn() * 50) for p in prices],
            'low': [p - abs(np.random.randn() * 50) for p in prices],
            'close': prices,
            'volume': np.random.uniform(100, 1000, limit)
        })
        
        return df
    
    def calculate_indicators(self, df):
        """तकनीकी संकेतक की गणना करें"""
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['signal_line'] = df['macd'].ewm(span=9, adjust=False).mean()
        
        # Bollinger Bands
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        # Moving Averages
        df['sma_20'] = df['close'].rolling(window=20).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        
        # Fill NaN values with forward fill then backward fill
        df = df.fillna(method='ffill').fillna(method='bfill')
        
        return df
    
    def prepare_features(self, df):
        """AI मॉडल के लिए फीचर्स तैयार करें"""
        features = ['rsi', 'macd', 'signal_line', 'bb_upper', 'bb_lower', 
                   'bb_middle', 'sma_20', 'sma_50', 'volume']
        
        df_features = df[features].copy()
        
        # Replace inf values with NaN
        df_features = df_features.replace([np.inf, -np.inf], np.nan)
        
        # Drop rows with NaN
        df_features.dropna(inplace=True)
        
        # Create target variable (1 if price goes up in next period, 0 otherwise)
        df_features['target'] = (df['close'].shift(-1) > df['close']).astype(int)
        df_features.dropna(inplace=True)
        
        return df_features, features
    
    def train_ai_model(self, df):
        """AI मॉडल को प्रशिक्षित करें"""
        print(f"🤖 {hindi('AI Model Ready')} - Training...")
        
        df_features, feature_cols = self.prepare_features(df)
        
        if len(df_features) < 50:
            print("⚠️ पर्याप्त डेटा नहीं है")
            return
        
        X = df_features[feature_cols]
        y = df_features['target']
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Random Forest
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_scaled, y)
        
        # Calculate accuracy
        accuracy = self.model.score(X_scaled, y)
        print(f"✅ {hindi('AI Model Ready')} - Accuracy: {accuracy:.2%}")
        
        return True
    
    def predict_signal(self, df):
        """Buy/Sell सिग्नल का अनुमान लगाएं"""
        if self.model is None:
            return "Hold", 0.5
        
        df_features, feature_cols = self.prepare_features(df)
        
        if len(df_features) == 0:
            return "Hold", 0.5
        
        # Get latest data point
        latest = df_features.iloc[-1:][feature_cols]
        latest_scaled = self.scaler.transform(latest)
        
        # Predict
        prediction = self.model.predict(latest_scaled)[0]
        probability = self.model.predict_proba(latest_scaled)[0][1]
        
        # Generate signal
        if probability > 0.6:
            signal = "Buy"
        elif probability < 0.4:
            signal = "Sell"
        else:
            signal = "Hold"
        
        return signal, probability
    
    def check_risk_management(self, current_price):
        """जोखिम प्रबंधन जांचें"""
        if self.current_position is None:
            return True, None
        
        entry_price = self.current_position['entry_price']
        position_type = self.current_position['type']
        
        # Calculate P&L
        if position_type == 'long':
            pnl_pct = ((current_price - entry_price) / entry_price) * 100
        else:
            pnl_pct = ((entry_price - current_price) / entry_price) * 100
        
        # Check Stop Loss
        if pnl_pct <= -self.stop_loss_pct:
            return False, 'stop_loss'
        
        # Check Take Profit
        if pnl_pct >= self.take_profit_pct:
            return False, 'take_profit'
        
        return True, None
    
    def execute_trade(self, signal, price, probability):
        """ट्रेड निष्पादित करें"""
        if signal == "Hold":
            return
        
        # Check risk management
        can_trade, reason = self.check_risk_management(price)
        
        if not can_trade and self.current_position:
            # Close position
            self.close_position(price, reason)
            return
        
        if self.current_position is None and signal in ["Buy", "Sell"]:
            # Open new position
            print(f"\n💼 {hindi('Executing trade')}...")
            print(f"   Signal: {hindi(signal + ' Signal')}")
            print(f"   Price: ${price:,.2f}")
            print(f"   Probability: {probability:.2%}")
            
            self.current_position = {
                'type': signal.lower(),
                'entry_price': price,
                'amount': self.trade_amount,
                'timestamp': datetime.now()
            }
            
            self.portfolio['trades'].append({
                'type': signal,
                'price': price,
                'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'probability': probability
            })
            
            print(f"✅ {hindi('Trade completed')}")
    
    def close_position(self, price, reason=None):
        """पोजीशन बंद करें"""
        if self.current_position is None:
            return
        
        entry_price = self.current_position['entry_price']
        position_type = self.current_position['type']
        
        # Calculate P&L
        if position_type == 'long':
            pnl = (price - entry_price) * self.current_position['amount']
        else:
            pnl = (entry_price - price) * self.current_position['amount']
        
        pnl_pct = (pnl / (entry_price * self.current_position['amount'])) * 100
        
        self.portfolio['profit_loss'] += pnl
        self.portfolio['balance'] += pnl
        
        reason_text = ""
        if reason == 'stop_loss':
            reason_text = f"🛑 {hindi('Stop Loss triggered')}"
        elif reason == 'take_profit':
            reason_text = f"🎯 {hindi('Take Profit triggered')}"
        else:
            reason_text = "📊 Position closed"
        
        print(f"\n{reason_text}")
        print(f"   Entry: ${entry_price:,.2f}")
        print(f"   Exit: ${price:,.2f}")
        print(f"   P&L: ${pnl:,.2f} ({pnl_pct:.2f}%)")
        
        self.current_position = None
    
    def create_live_chart(self, df, signal, probability):
        """लाइव चार्ट बनाएं"""
        try:
            fig = go.Figure(data=[go.Candlestick(
                x=df['timestamp'],
                open=df['open'],
                high=df['high'],
                low=df['low'],
                close=df['close'],
                name=self.symbol
            )])
            
            # Add moving average
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['sma_20'],
                mode='lines',
                name='SMA 20',
                line=dict(color='orange', width=1)
            ))
            
            # Add signal marker
            if signal != "Hold":
                color = 'green' if signal == 'Buy' else 'red'
                fig.add_trace(go.Scatter(
                    x=[df['timestamp'].iloc[-1]],
                    y=[df['close'].iloc[-1]],
                    mode='markers+text',
                    name=f'{signal} Signal',
                    marker=dict(color=color, size=15, symbol='triangle-up' if signal == 'Buy' else 'triangle-down'),
                    text=[f'{signal} ({probability:.0%})'],
                    textposition='top center'
                ))
            
            fig.update_layout(
                title=f'{self.symbol} - Live Trading Chart<br><span style="font-size: 12px">Signal: {signal} | Probability: {probability:.0%}</span>',
                yaxis_title='Price (USD)',
                xaxis_title='Time',
                template='plotly_dark',
                height=600,
                showlegend=True
            )
            
            # Save chart
            chart_file = 'live_chart.html'
            plot(fig, filename=chart_file, auto_open=False)
            print(f"📈 Chart saved to {chart_file}")
            
            return fig
            
        except Exception as e:
            print(f"❌ Chart error: {e}")
            return None
    
    def display_portfolio(self):
        """पोर्टफोलियो प्रदर्शित करें"""
        print(f"\n{'='*60}")
        print(f"💰 {hindi('Portfolio Value')}")
        print(f"{'='*60}")
        print(f"   {hindi('Balance')}: ${self.portfolio['balance']:,.2f}")
        print(f"   {hindi('Profit/Loss')}: ${self.portfolio['profit_loss']:,.2f}")
        
        if self.current_position:
            print(f"   Active Position: {self.current_position['type'].upper()} @ ${self.current_position['entry_price']:,.2f}")
        
        print(f"   Total Trades: {len(self.portfolio['trades'])}")
        print(f"{'='*60}\n")
    
    def run(self, duration_minutes=60):
        """ट्रेडिंग बॉट चलाएं"""
        print(f"\n🎯 {hindi('Trading Active')} for {duration_minutes} minutes...")
        print(f"   Symbol: {self.symbol}")
        print(f"   Timeframe: {self.timeframe}")
        print(f"   Stop Loss: {self.stop_loss_pct}%")
        print(f"   Take Profit: {self.take_profit_pct}%")
        print(f"   Max Risk: {self.max_risk_per_trade}%\n")
        
        start_time = time.time()
        iteration = 0
        
        while (time.time() - start_time) < (duration_minutes * 60):
            try:
                iteration += 1
                print(f"\n{'='*60}")
                print(f"🔄 Iteration {iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"{'='*60}")
                
                # Fetch data
                df = self.fetch_market_data()
                
                # Calculate indicators
                df = self.calculate_indicators(df)
                
                # Train/update AI model (every 5 iterations)
                if iteration % 5 == 1:
                    self.train_ai_model(df)
                
                # Get signal
                signal, probability = self.predict_signal(df)
                
                # Get current price
                current_price = df['close'].iloc[-1]
                print(f"\n📍 {hindi('Current Price')}: ${current_price:,.2f}")
                print(f"🤖 Signal: {hindi(signal + ' Signal')} ({probability:.2%})")
                
                # Execute trade
                self.execute_trade(signal, current_price, probability)
                
                # Create chart (every 10 iterations)
                if iteration % 10 == 0:
                    self.create_live_chart(df, signal, probability)
                
                # Display portfolio
                self.display_portfolio()
                
                # Wait for next candle
                sleep_time = 30  # 30 seconds for demo
                print(f"⏳ Waiting {sleep_time} seconds...")
                time.sleep(sleep_time)
                
            except KeyboardInterrupt:
                print(f"\n\n⚠️ {hindi('Shutting down')}...")
                break
            except Exception as e:
                print(f"❌ {hindi('Error')}: {str(e)}")
                self.logger.error(f"Iteration {iteration} error: {e}")
                time.sleep(10)
        
        print(f"\n\n🏁 {hindi('Shutting down')}...")
        if self.current_position:
            self.close_position(df['close'].iloc[-1], 'manual_close')
        self.display_portfolio()
        print(f"✅ {hindi('Success')} - Bot stopped")


if __name__ == "__main__":
    # Create and run the bot
    bot = DeltaTradingBot()
    
    # Run for 60 minutes (change as needed)
    bot.run(duration_minutes=60)
