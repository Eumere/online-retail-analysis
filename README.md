
# Online Retail Data Analysis (ABC/Pareto, Time Series & RFM)

End-to-end exploratory and customer analytics project on the **UCI Online Retail** dataset (UK-based B2B wholesaler, Dec 2010 – Dec 2011) using Python, Pandas, and Matplotlib.

## Methodology & Data Cleaning
- **Duplicate Removal:** Dropped exact duplicate transaction rows.
- **Non-Product Filtering:** Removed administrative stock codes (`POST`, `DOT`, `M`, `BANK CHARGES`, `AMAZONFEE`, `gift*`, etc.) and invalid/zero-priced records.
- **True Net Revenue:** Kept cancelled invoices (`InvoiceNo` starting with `'C'`) during aggregation so returns automatically offset prior sales, then filtered out zero/negative net balances (`> £0.01` for customer-level RFM to avoid floating-point artifacts).

---

## Key Findings

### 1. ABC (Pareto) Product Analysis
- **A Group (~21% of products):** Generates **80%** of total net revenue. Stockouts in this tier directly hit cash flow.
- **B Group (~26% of products):** Contributes the next **15%** of revenue (80%–95% band).
- **C Group (~53% of products):** More than half of the catalog generates **less than 5%** of total revenue, representing high inventory holding costs.

![ABC / Pareto Revenue Curve](Pareto_Analysis.png)

---

### 2. Monthly Net Revenue Trend
- Revenue remains steady around **£500K – £750K** through spring and summer, then surges in Q4, peaking in **November 2011 at ~£1.42M** driven by pre-holiday wholesale restocking.
- The sharp drop in **December 2011** reflects a partial month (dataset ends on December 9, 2011).

![Monthly Net Revenue Trend](Monthly_Turnover_Graphic.png)

---

### 3. RFM Customer Segmentation
Analyzed **4,320 active registered customers** (~£8.26M tracked net revenue; ~£1.5M comes from unregistered guest orders):
- **Core Revenue Drivers:** `Champion` (640) and `Loyal_Customer` (798) represent only **33%** of the customer base but generate **77.4% (£6.39M)** of tracked revenue.
- **Urgent Retention Target:** `Cant_Loose` consists of just **69 high-value customers** (avg. 9.7 orders, £2,359 spend) who haven't ordered in ~133 days—ideal for direct sales outreach.
- **Low ROI Segment:** `Hibernating` is the largest group (1,052 customers, avg. 213 days inactive, 1.2 orders) and does not justify heavy marketing spend.

![RFM Segment Revenue Distribution](Customer_Review_Graphic.png)

---

## Business Recommendations
- **Protect Core Revenue (A-Group & VIPs):** Maintain strict safety stock for the top ~21% of products (80% of revenue) and secure `Champion` & `Loyal_Customer` accounts (77.4% of tracked revenue) with priority fulfillment or volume pricing.
- **Urgent Account Outreach (`Cant_Loose`):** Have sales reps directly contact the 69 lapsed high-value buyers (~£2,359 avg. spend, ~133 days inactive) with tailored restock offers—this is the highest-ROI retention target.
- **Cut Dead Inventory (C-Group):** Audit the bottom 53% of SKUs generating under 5% of revenue; discontinue slow movers or clear them via bundles to lower holding costs.
- **Prepare Early for Q4 Peak:** Scale warehouse stock and fulfillment capacity by late September to meet the Q4 wholesale surge peaking in November (~£1.42M).
- **Cap Spend on `Hibernating`:** Avoid heavy marketing or sales effort on the 1,052 low-frequency inactive accounts; limit outreach to low-cost automated emails.


---

## How to Run
1. Download the `Online_Retail.csv` dataset from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail) and place it in the project root.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the analysis script:
   ```bash
   python main.py
   ```