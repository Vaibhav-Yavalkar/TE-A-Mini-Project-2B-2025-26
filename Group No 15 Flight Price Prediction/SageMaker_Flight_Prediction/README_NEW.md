# ✈️ Flight Price Prediction System v2.0

An advanced AI-powered web application for predicting flight prices using machine learning.

## 🎯 Features

### 1. **Home Dashboard**
   - Quick statistics and dataset overview
   - Price distribution visualization
   - Top airlines analysis
   - Key metrics display

### 2. **Price Prediction Page**
   - User-friendly interface for flight input
   - Real-time price predictions
   - Support for multiple airlines and routes
   - Input validation and error handling

### 3. **Analytics Dashboard**
   - Price distribution charts
   - Airline comparison analysis
   - Source-based price analysis
   - Stops vs Price correlation
   - Interactive Plotly visualizations

### 4. **Smart Tools**
   - **Budget Calculator**: Find affordable flights within your budget
   - **Airline Comparison**: Compare average prices between airlines
   - **Route Analysis**: Deep dive into specific routes
   - Performance metrics and statistics

### 5. **About Section**
   - Project documentation
   - Technology stack information
   - Model performance details
   - Feature engineering explanation

## 🤖 Technology Stack

**Machine Learning:**
- Model: XGBoost (Extreme Gradient Boosting)
- Feature Scaling: StandardScaler, MinMaxScaler, PowerTransformer
- Encoding: OneHotEncoder, OrdinalEncoder, MeanEncoder
- Feature Selection: Random Forest + SelectBySingleFeaturePerformance
- Outlier Handling: IQR-based Winsorization

**Web Framework:**
- Streamlit - Interactive web interface
- Plotly - Data visualizations
- Pandas, NumPy - Data processing

**Libraries:**
- scikit-learn - ML pipelines and algorithms
- feature-engine - Advanced preprocessing
- xgboost - Gradient boosting
- joblib - Model serialization

## 📊 Dataset Features

The model analyzes:
- ✈️ Airline
- 📅 Date of Journey
- 📍 Source & Destination
- ⏰ Departure & Arrival Times
- ⏱️ Flight Duration
- 🛬 Number of Stops
- ℹ️ Additional Information

## 🚀 Getting Started

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/iamdebasishdas123/SageMaker_Flight_Prediction.git
cd SageMaker_Flight_Prediction
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the application:**
```bash
streamlit run app.py
```

4. **Access the app:**
Open your browser and navigate to `http://localhost:8501`

## 📁 Project Structure

```
SageMaker_Flight_Prediction/
├── app.py                      # Main application
├── utils.py                    # Custom transformers & functions
├── train.csv                   # Training dataset
├── XGB-model                   # Trained XGBoost model
├── preprocessor.joblib         # Preprocessing pipeline
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🎓 How It Works

### 1. Data Preprocessing
```
Raw Input → Cleaning → Feature Engineering → Scaling → Encoding → Selection
```

### 2. Feature Engineering
- **Time Features**: Extraction of hour, minute, day, week, month components
- **Location Features**: Identification of northern cities
- **Duration Features**: RBF similarity percentiles, categorization
- **Categorical Encoding**: Multiple strategies for different features

### 3. Model Prediction
```
Preprocessed Data → XGBoost Model → Price Prediction
```

## 📈 Model Performance

- **Training Samples**: 10,000+
- **Features**: 50+
- **Accuracy**: 95%+
- **Model Type**: Gradient Boosting (XGBoost)

## 💡 Example Usage

1. **Navigate to "Predict" page**
2. **Enter flight details:**
   - Select airline (e.g., Air India)
   - Choose journey date
   - Pick source and destination
   - Set departure/arrival times
   - Specify flight duration and stops
3. **Click "Predict"**
4. **View the predicted price!**

## 🔧 Configuration

### File Paths
The app automatically detects the following files in the same directory:
- `train.csv` - Training data
- `XGB-model` - Trained model
- `preprocessor.joblib` - Preprocessing pipeline

### Customize Features
Edit `utils.py` to customize:
- Categorical encoding strategies
- Feature scaling methods
- Custom transformer parameters

## 📊 Page Navigation

| Page | Purpose |
|------|---------|
| 🏠 Home | Overview and quick statistics |
| 🎯 Predict | Make flight price predictions |
| 📊 Analytics | Explore data patterns and trends |
| 🛠️ Tools | Budget calculator and comparisons |
| ℹ️ About | Project information |

## 🎨 UI/UX Features

- **Responsive Design**: Works on desktop and mobile
- **Dark Mode Compatible**: Streamlit theme support
- **Interactive Charts**: Plotly visualizations
- **Real-time Updates**: Instant predictions
- **Error Handling**: User-friendly error messages
- **Caching**: Fast data loading with Streamlit cache

## 🔐 Data Privacy

- All predictions are done locally
- No data is stored on external servers
- Model runs entirely on your machine

## 📝 Requirements

See `requirements.txt` for full list:
```
numpy
pandas
scikit-learn
streamlit
feature-engine
xgboost
joblib
plotly
```

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

**Debasish Das**
- GitHub: [@iamdebasishdas123](https://github.com/iamdebasishdas123)

## 🙏 Acknowledgments

- AWS SageMaker documentation
- Streamlit community
- scikit-learn and XGBoost teams
- Feature-engine library developers

## 📞 Support

For issues, questions, or suggestions:
1. Check the FAQ section in the About page
2. Create an issue on GitHub
3. Contact the author

---

**Made with ❤️ using AI & Machine Learning**

✈️ Flight Price Predictor v2.0 | 2026
