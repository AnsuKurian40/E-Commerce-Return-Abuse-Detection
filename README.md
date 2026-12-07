# E-Commerce Return Abuse Detection Using Machine Learning

## Project Overview

E-commerce platforms face challenges in identifying customers who misuse return and refund policies. This project develops a machine-learning-based system to classify e-commerce return requests into four categories:

- **Legitimate** – Genuine customer return requests.
- **Policy Abuser** – Customers exhibiting patterns of return policy misuse.
- **Fraudulent Return** – Return requests showing potentially fraudulent behaviour.
- **Wardrobing** – Purchasing products for temporary use before returning them.

The system analyzes customer information, order history, payment details, and return-related attributes to identify potentially abusive return patterns and support further investigation.

A Streamlit dashboard provides an interactive interface for return classification, model performance analysis, and feature importance visualization.

## Dataset

- **Total Records:** 60,000
- **Input Features:** 25
- **Target Classes:** 4

The dataset contains numerical, categorical, and binary attributes related to customer behaviour, transactions, and return requests.

## Features Used for Prediction

The model uses 25 input features grouped into three categories.

### 1. Numerical Features (11)
- Age
- Account Age (Days)
- Average Order Value
- Refund Amount Requested
- Total Orders (Lifetime)
- Total Returns (Lifetime)
- Customer Support Contacts
- Previous Dispute Count
- Order Year
- Order Month
- Order Day

### 2. Categorical Features (8)
- Customer Segment
- Country
- Platform
- Device Type
- Payment Method
- Product Category
- Return Reason
- Shipping Carrier

### 3. Binary Features (6)
- High-Value Item Indicator
- Discount Used
- Photo Evidence Provided
- Address Changed Before Delivery
- Multiple Accounts Flag
- Refund to a Different Account

## Project Workflow

1. **Data Inspection:** Examined dataset structure, feature types, missing values, and duplicates.
2. **Data Cleaning:** Applied median imputation for numerical features and mode imputation for categorical features.
3. **Exploratory Data Analysis:** Analyzed feature distributions and relationships using visualizations.
4. **Feature Engineering:** Extracted country information from delivery addresses and generated date-based features.
5. **Data Preprocessing:** Applied StandardScaler to numerical features and OneHotEncoder to categorical features while retaining binary indicators.
6. **Model Training:** Used a stratified 70:30 train-test split to maintain class distribution.
7. **Model Evaluation:** Compared five machine-learning algorithms.
8. **Model Deployment:** Integrated the selected Random Forest model into an interactive Streamlit application.

## Machine Learning Models

Five classification algorithms were evaluated:

| Algorithm | Description |
|---|---|
| K-Nearest Neighbours | Distance-based classification |
| Gaussian Naive Bayes | Probabilistic classification |
| Bernoulli Naive Bayes | Classification using binary features |
| Decision Tree | Tree-based classification |
| Random Forest | Ensemble-based classification |

**Final Model: Random Forest Classifier**

Random Forest was selected for deployment due to its superior performance among the evaluated models.

## Model Performance

The final Random Forest model achieved the following results on the held-out test dataset:

| Evaluation Metric | Score |
|---|---:|
| Accuracy | **97.03%** |
| Macro F1-Score | **0.92** |
| Weighted F1-Score | **0.97** |

The model performance is also supported by confusion matrix visualization and feature importance analysis.

## Streamlit Application

The project includes an interactive Streamlit dashboard with five main sections:

- **Home:** Introduction and overview of the system.
- **Return Prediction:** Interactive interface for classifying return requests.
- **Model Performance:** Evaluation metrics and model performance analysis.
- **Feature Importance:** Visualization of the features contributing to model predictions.
- **Project Information:** Details about the dataset, methodology, and project.

## Technology Stack

- **Programming Language:** Python
- **Machine Learning:** Scikit-learn
- **Data Manipulation:** Pandas, NumPy
- **Data Visualization:** Matplotlib, Seaborn, Altair
- **Web Application:** Streamlit
- **Model Persistence:** Joblib
- **Development Environment:** Jupyter Notebook, VS Code

## Project Structure

```text
E_Customer_Return_Abuse_Project/
│
├── app.py
├── IMPLEMENTATION_CODE.ipynb
├── return_abuse_model.pkl
├── confusion_matrix.png
├── feature_importance.xlsx
├── ecommerce_return_abuse_dataset.xlsx
├── Project_Description.pdf
├── User_Interface.pdf
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/AnsuKurian40/ReturnGuard.git
```

### 2. Navigate to the Project Directory

```bash
cd ReturnGuard
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Streamlit Application

```bash
streamlit run app.py
```

The application will open in your default browser.

## Key Highlights

- Multi-class classification of e-commerce return requests.
- Analysis of 25 customer and transaction-related features.
- Data preprocessing and feature engineering.
- Comparative evaluation of five machine-learning algorithms.
- Random Forest model achieving 97.03% test accuracy.
- Interactive Streamlit dashboard for return prediction and model analysis.

## Future Improvements

- Evaluate the model on additional real-world return datasets.
- Explore methods to improve minority-class classification.
- Integrate the prediction system with an e-commerce order management platform.
- Develop continuous monitoring for changing return abuse patterns.

---

**Project:** E-Commerce Return Abuse Detection Using Machine Learning

**Author:** Ansu Kurian
