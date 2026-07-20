# 🚀 Delta AI Trading Bot - हिंदी

एक उन्नत क्रिप्टो ट्रेडिंग बॉट जिसमें AI सिग्नल, ऑटो ट्रेडिंग और जोखिम प्रबंधन शामिल है।

## ✅ विशेषताएं

- **Delta Exchange API** - वास्तविक समय बाजार डेटा
- **AI Buy/Sell Signal** - मशीन लर्निंग आधारित भविष्यवाणियाँ
- **Auto Trading** - स्वचालित ट्रेड निष्पादन
- **Stop Loss / Take Profit** - स्वचालित जोखिम प्रबंधन
- **Live Chart** - इंटरएक्टिव प्राइस चार्ट
- **Risk Management** - पोर्टफोलियो सुरक्षा
- **हिंदी इंटरफ़ेस** - पूर्ण हिंदी समर्थन

## 📦 इंस्टॉलेशन

### 1. Python पैकेज इंस्टॉल करें

```bash
pip install -r requirements.txt
```

### 2. एनवायरनमेंट सेटअप करें

```bash
# .env.example को कॉपी करें
cp .env.example .env

# अपने API कीज जोड़ें
nano .env
```

### 3. API Credentials सेट करें

`.env` फ़ाइल में अपने Delta Exchange API कीज डालें:

```
DELTA_API_KEY=your_api_key_here
DELTA_API_SECRET=your_api_secret_here
SANDBOX_MODE=True
```

## 🎯 उपयोग

### बेसिक रन

```bash
python main.py
```

### कस्टम सेटिंग्स के साथ

```python
bot = DeltaTradingBot()
bot.run(duration_minutes=120)  # 2 घंटे के लिए चलाएं
```

## ⚙️ कॉन्फ़िगरेशन

| पैरामीटर | डिफ़ॉल्ट | विवरण |
|----------|----------|--------|
| SYMBOL | BTC/USD | ट्रेडिंग पेयर |
| TIMEFRAME | 5m | कैंडलस्टिक टाइमफ्रेम |
| TRADE_AMOUNT | 0.001 | प्रति ट्रेड राशि (BTC) |
| STOP_LOSS_PERCENT | 2.0 | स्टॉप लॉस प्रतिशत |
| TAKE_PROFIT_PERCENT | 5.0 | टेक प्रॉफिट प्रतिशत |
| MAX_RISK_PER_TRADE | 1.0 | अधिकतम जोखिम (%) |

## 🤖 AI मॉडल

बॉट एक **Random Forest Classifier** का उपयोग करता है जो निम्नलिखित संकेतकों पर आधारित है:

- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- Simple Moving Averages (SMA 20, 50)
- Volume

## 📊 आउटपुट

- **Console Logs** - रियल-टाइम ट्रेड अपडेट (हिंदी में)
- **live_chart.html** - इंटरएक्टिव प्राइस चार्ट
- **trading_bot.log** - विस्तृत लॉग फ़ाइल

## ⚠️ चेतावनी

यह बॉट केवल शैक्षिक उद्देश्यों के लिए है। वास्तविक पैसे के साथ ट्रेडिंग करने से पहले:

1. हमेशा **Sandbox Mode** में टेस्ट करें
2. छोटी राशि से शुरू करें
3. अपने जोखिम प्रबंधन नियमों का पालन करें
4. पिछले प्रदर्शन भविष्य के परिणामों की गारंटी नहीं हैं

## 📝 लाइसेंस

MIT License - मुक्त रूप से उपयोग और संशोधित करें

## 🆘 सहायता

किसी भी समस्या के लिए `trading_bot.log` फ़ाइल जांचें या GitHub पर issue खोलें।

---

**ट्रेडिंग में जोखिम होता है। केवल वही राशि निवेश करें जिसे आप खो सकते हैं।**
