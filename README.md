# 🚗 Car Insurance Data Storytelling & Optimum Customer Analysis

An interactive **Streamlit data storytelling web application** designed to help car insurance executives and underwriting teams discover their **Optimum Customer Segment**. The application translates complex portfolio data (10,300+ customer records) into a clear, narrative-driven exploration centered around two primary categories:
1. **Customer Characteristics** (Socioeconomic, Demographics, Location & Family Risk)
2. **Car Properties** (Vehicle Type, Usage, Valuation & Age)

---

## 📌 Executive Project Summary

Insurance profitability hinges on managing adverse selection—identifying low-claim risk customers while appropriately pricing or mitigating high-claim risk clients. Across our portfolio, the **baseline claim frequency rate is 26.7%**.

This project walks stakeholders step-by-step through data insights to construct the **Optimum Customer Profile**, demonstrating how combining specific customer traits and vehicle properties reduces claim rates to **~7.5%**.

### Key Statistical Insights:

#### 1. Customer Characteristics
* **Education & Occupation**: Higher education strongly correlates with reduced risk. **Doctors (11.5% claim rate)** and **Managers (13.5%)** present dramatically lower claims than **Students (37.9%)** and **Blue Collar workers (35.1%)**.
* **Family & Household**: Single parents (`PARENT1 = Yes`) experience a **44.8% claim rate**, and households with teenagers driving (`KIDSDRIV > 0`) show significantly higher claim frequency.
* **Geography**: Policyholders in **Rural areas incur only a 6.5% claim rate** vs. **31.7% in Urban areas** due to lower traffic density and commuter stress.

#### 2. Car Properties
* **Vehicle Type**: **Minivans are the safest vehicle category (17.3% claim rate)**, driven mostly by family commuters, while **Sports Cars (34.6%)** and **Pickups (31.3%)** exhibit elevated risk.
* **Vehicle Usage**: **Personal / Private vehicle use (22.0% claim rate)** is vastly safer than **Commercial vehicle use (34.6%)**.

---

## 🎯 Customer Tiering & Segmentation

The application classifies policyholders into four distinct risk tiers:

| Tier | Name | Key Traits | Claim Rate | Strategic Underwriting Action |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | **Optimum Elite** | Married, Doctor/Manager, PhD/Masters, Rural, Minivan, Private Use | **~7.5%** | Premium discounts (15%), high retention priority |
| **Tier 2** | **Preferred Low-Risk** | Professional/Lawyer, Bachelors/Masters, SUV/Van, Private Use | **~18.5%** | Standard rate approval, cross-selling |
| **Tier 3** | **Moderate Risk** | Clerical/Sales, High School, Urban, Commercial SUV/Pickup | **~30.1%** | Higher deductibles, moderate premium surcharge |
| **Tier 4** | **High Risk / Red Flag** | Student/Blue Collar, Single Parent with Teen Drivers, Sports Car | **>50.0%** | Strict underwriting review, specialized coverage |

---

## 📱 Web Application Features

* **Executive Dashboard & Hero Header**: Clean light theme layout built with custom CSS (`style.css`), metric cards, and responsive headers.
* **Interactive Story Chapters**: Structured navigation taking users step-by-step from Executive Baseline to Category Deep-Dives and final Tiering.
* **Interactive Underwriting Simulator**: Real-time scoring widget where users adjust customer demographics and car attributes to compute:
  * **Proprietary Risk Score (0 - 100)**
  * **Predicted Claim Probability (%)**
  * **Customer Tier Badge**
  * **Strategic Underwriting Recommendation**
* **Data Explorer**: Interactive tabular view with multi-dimensional filtering options.

---

## 🛠️ Project Structure

```
Car Insurance 7/
├── app.py                     # Main Streamlit web application
├── style.css                  # Custom Light Theme CSS design stylesheet
├── car_insurance_claim.csv    # Portfolio dataset (10,302 records)
├── Car Insurance.ipynb        # Exploratory Data Analysis (EDA) notebook
├── requirements.txt           # Python dependencies and exact versions
└── README.md                  # Project overview and documentation
```

---

## 🚀 How to Run Locally

### Prerequisites
Make sure Python is installed. You can install the required dependencies using:

```bash
pip install -r requirements.txt
```

### Launching Streamlit
Run the following command in your terminal from the project folder:

```bash
python -m streamlit run app.py
```

After running the command, open your browser and go to `http://localhost:8501`.
