# **QuantChallenge25**

This repository contains the complete solution for the **Quant Challenge 2025**. The project is divided into two distinct but related components:

1. **Market Research & Prediction:** A machine learning model developed in a Jupyter Notebook (research.ipynb) to predict target variables based on anonymised time-series data.  
2. **Live Algorithmic Trading:** An automated market-making bot (template.py) designed to trade on a real-time basketball win probability market.

## **Table of Contents**

* [Part 1: Market Research (Machine Learning)](https://www.google.com/search?q=%23part-1-market-research-machine-learning)  
  * [Objective](https://www.google.com/search?q=%23objective)  
  * [Methodology](https://www.google.com/search?q=%23methodology)  
  * [Key Findings](https://www.google.com/search?q=%23key-findings)  
  * [Model Performance](https://www.google.com/search?q=%23model-performance)  
* [Part 2: Algorithmic Trading](https://www.google.com/search?q=%23part-2-algorithmic-trading)  
  * [Objective](https://www.google.com/search?q=%23objective-1)  
  * [Strategy: The Dynamic Fair Value Quoter](https://www.google.com/search?q=%23strategy-the-dynamic-fair-value-quoter)  
  * [Core Implementation](https://www.google.com/search?q=%23core-implementation)  
* [Project Structure](https://www.google.com/search?q=%23project-structure)  
* [Getting Started](https://www.google.com/search?q=%23getting-started)  
  * [Prerequisites](https://www.google.com/search?q=%23prerequisites)  
  * [Installation](https://www.google.com/search?q=%23installation)  
* [Usage](https://www.google.com/search?q=%23usage)  
  * [Running the Research Notebook](https://www.google.com/search?q=%23running-the-research-notebook)  
  * [Running the Trading Algorithm](https://www.google.com/search?q=%23running-the-trading-algorithm)

## **Part 1: Market Research (Machine Learning)**

This component focuses on predicting two target variables, Y1 and Y2, from a dataset of 15 anonymised time-series features (time, A-N).

### **Objective**

The goal is to build a regression model that accurately predicts Y1 and Y2 for a hidden test set. The model must learn the relationships and patterns from the provided train.csv and generalise well to the test.csv data.

### **Methodology**

The approach, detailed in research.ipynb, follows a structured machine learning workflow:

1. **Exploratory Data Analysis (EDA):** Initial analysis began with calculating the correlation matrix between all features and the two target variables. This revealed that Y1 and Y2 have distinct and largely separate feature dependencies.  
2. **Feature Selection:** Based on the correlation analysis, two separate feature sets were created: one optimised for predicting Y1 and another for Y2. This decision is crucial as it allows each model to focus only on the most relevant signals.  
3. **Model Selection:** We evaluated two powerful tree-based models: **Random Forest Regressor** and **XGBoost Regressor**. XGBoost was ultimately chosen as the primary model due to its typically higher performance ceiling in regression tasks.  
4. **Hyperparameter Tuning:** A rigorous tuning process was conducted using GridSearchCV with 3-fold cross-validation. The search focused on optimising key parameters such as n\_estimators, max\_depth, and learning\_rate to maximise the neg\_mean\_squared\_error metric.  
5. **Final Model Training:** After identifying the optimal hyperparameters, final models for Y1 and Y2 were trained on 100% of the preprocessed training data.

### **Key Findings**

A key insight from the EDA was the lack of feature overlap between the two targets. For instance, features C, E, and G showed a strong positive correlation with Y1, while having a negligible or negative correlation with Y2. This strongly justified the decision to train separate, specialised models for each target variable rather than using a single multi-output model.

### **Model Performance**

The final XGBoost model, trained with optimised hyperparameters and separate feature sets, achieved a cross-validated R² score of **0.69**.

## **Part 2: Algorithmic Trading**

This component involves a live trading bot that operates on a market where contract prices reflect the win probability of a basketball team.

### **Objective**

The objective is to design and implement a profitable, fully automated trading strategy that can react in real-time to live game events, manage risk, and comply with all exchange rules.

### **Strategy: The Dynamic Fair Value Quoter**

The algorithm operates as a **dynamic market maker**. The core principle is to calculate an internal, private "fair value" of the win probability contract and then place both a BUY and a SELL order around this value to profit from the spread.

### **Core Implementation**

The strategy is implemented within the Strategy class in template.py and is entirely event-driven.

1. **Fair Value Calculation (\_update\_fair\_value):** The "brain" of the bot. It uses a mathematical model based on the **score difference** and **time remaining** to calculate the real-time win probability. A lead becomes more valuable as the game clock runs down.  
2. **Trade Execution (\_execute\_trading\_logic):** The "hands" of the bot. Upon any change in fair value, this function first cancels all old orders. It then places a new BUY order (bid) slightly below the fair value and a new SELL order (ask) slightly above it.  
3. **Event-Driven Reflexes (on\_game\_event\_update):** This is the main trigger. When a new game event arrives, it immediately calls the valuation and execution functions, ensuring the bot's orders are always based on the latest information.  
4. **Risk Management (\_can\_place\_order):** A critical safety feature that uses a timestamp queue (collections.deque) to track recent orders. This mechanism prevents the bot from breaching the 30 orders-per-minute exchange limit, thus avoiding penalties.

## **Project Structure**

.  
├── data/  
│   ├── train.csv  
│   └── test.csv  
├── research.ipynb      \# ML model development and analysis  
├── template.py         \# Algorithmic trading bot strategy  
└── README.md           \# This documentation

## **Getting Started**

### **Prerequisites**

* Python 3.9 or higher  
* Pip package manager  
* Jupyter Notebook or JupyterLab

### **Installation**

1. **Clone the repository:**  
   git clone \[https://github.com/your-username/QuantChallenge2025.git\](https://github.com/your-username/QuantChallenge2025.git)  
   cd QuantChallenge2025

2. **Create and activate a virtual environment:**  
   python \-m venv .venv  
   source .venv/bin/activate  \# On Windows, use: .venv\\Scripts\\activate

3. **Install the required packages:**  
   pip install pandas scikit-learn xgboost matplotlib jupyterlab

## **Usage**

### **Running the Research Notebook**

1. Ensure your virtual environment is activated.  
2. Start JupyterLab:  
   jupyter lab  
3. Open `research.ipynb` in the JupyterLab interface. You can run the cells sequentially to reproduce the data analysis, model training, and final submission file generation.

### **Running the Trading Algorithm**

The `template.py` file contains the `Strategy` class and is designed to be run by the competition's simulation engine. The engine will instantiate the class and call its callback functions (e.g., `on_game_event_update`, `on_orderbook_update`) with live market and game data during a simulation.
