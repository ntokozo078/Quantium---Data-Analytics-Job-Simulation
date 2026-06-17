# Quantium Retail Analytics: Chips Category Review

## 📌 Project Overview
This repository contains my work for the **Quantium Data Analytics Virtual Experience Program** (via Forage). As a data analyst working for Quantium's retail analytics team, the goal of this project was to analyze customer purchasing behavior, evaluate the performance of a new trial store layout, and present actionable, data-driven recommendations to the Category Manager for the upcoming half-year strategic plan.

## 🗂️ Table of Contents
- [Datasets](#datasets)
- [Project Architecture (Tasks)](#project-architecture)
  - [Task 1: Data Preparation & Customer Analytics](#task-1-data-preparation--customer-analytics)
  - [Task 2: Experimentation & Uplift Testing](#task-2-experimentation--uplift-testing)
  - [Task 3: Analytics & Commercial Application](#task-3-analytics--commercial-application)
- [Key Business Insights & Recommendations](#key-business-insights--recommendations)
- [Tools & Technologies](#tools--technologies)
- [How to Run](#how-to-run)

## 📊 Datasets
The analysis was performed using two core datasets provided by Quantium:
* **`QVI_transaction_data.csv`**: Transactional data detailing product purchases, quantities, total sales, and store numbers.
* **`QVI_purchase_behaviour.csv`**: Customer demographic data, including Lifestage (e.g., Young Singles/Couples, Retirees) and Premium Customer status (Budget, Mainstream, Premium).

## 🏗️ Project Architecture

### Task 1: Data Preparation & Customer Analytics
* **Data Cleaning:** Handled Excel integer dates, filtered out non-chip products (Salsa), and removed commercial outliers (e.g., a customer who purchased 200 packets in a single transaction).
* **Feature Engineering:** Extracted `Pack Size` and `Brand Name` from unstructured product descriptions.
* **Exploratory Data Analysis (EDA):** Merged transaction and customer data to evaluate overall sales drivers.
* **Statistical Testing:** Conducted a two-sample independent t-test to prove that Mainstream Young Singles/Couples are willing to pay a statistically significant higher price per unit compared to their Budget and Premium counterparts.

### Task 2: Experimentation & Uplift Testing (A/B Testing)
* **Objective:** Evaluate the impact of a new store layout rolled out in Trial Stores 77, 86, and 88.
* **Control Store Selection:** Developed a custom algorithm combining **Pearson Correlation** and **Magnitude Distance** metrics to map each trial store to a perfectly matched control store based on pre-trial sales and customer footfall.
* **Performance Assessment:** Scaled control store performance and calculated a 95% Confidence Interval. 
* **Results:** Proved statistically significant sales and customer uplift in Trial Stores 77 and 86 during the trial period (Feb-Apr 2019). 

### Task 3: Analytics & Commercial Application
* Translated technical findings into a commercially viable presentation for the client (Julia, the Category Manager).
* Utilized the **Pyramid Principle** to structure the presentation: starting with the core recommendation, followed by supporting arguments, and ending with data-driven evidence.

## 💡 Key Business Insights & Recommendations
1.  **Target High-Value Segments:** *Mainstream Young Singles/Couples* and *Mainstream Retirees* are the primary drivers of category sales. 
2.  **Brand & Size Affinity:** The target demographic indexes highly for **Kettle** and **Doritos** brands, specifically in the **175g** and **150g** pack sizes.
3.  **Layout Rollout:** The trial store layout was highly successful in standard demographic locations (Stores 77 & 86), driving a **15% to 20% uplift** in sales and customer volume. **Recommendation:** Roll out this trial layout to all stores with a high density of Mainstream Young/Midage Singles and Couples.

## 🛠️ Tools & Technologies
* **Language:** Python 3
* **Libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy.stats`
* **Environment:** Databricks / Jupyter Notebook
* **Reporting:** PowerPoint / Pyramid Principle Framework

## 🚀 How to Run
1. Clone this repository:
   ```bash
   git clone [https://github.com/ntokozo078/Quantium---Data-Analytics-Job-Simulation.git](https://github.com/ntokozo078/Quantium---Data-Analytics-Job-Simulation.git)
