from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


#STAGE 1, File Sort Out

klasor= Path(__file__).parent
dosya_yolu= klasor / "Online_Retail.csv"

df= pd.read_csv(dosya_yolu, encoding="ISO-8859-1")
df= df.drop_duplicates()

#We're filtering out the non-product stock codes.
atilacakamagozdenkacanstokkodlari= (df.StockCode.isin(["POST", "C2", "DOT", "M", "m", "BANK CHARGES", "AMAZONFEE", "S", "B"])) | (df.StockCode.str.startswith('gift'))

#At first we did add the invoices that starswith C to the hatasartı (trash data list)
#but invoices startswith C also can have returns, so to make the Revenue
#calculation  correct left C ones in normal list and then we increment
#each C value's (buy and return has same Description) quantity.
#So the last quantity is the pure one that filtered from return quantity.
hatasarti= (df["UnitPrice"]<=0) | (df.Description.isnull()) | (atilacakamagozdenkacanstokkodlari)

hatalilar= df.loc[hatasarti]
normaller= df.loc[~(hatasarti)]

normaller["Description"] = normaller["Description"].str.title().str.strip()
normaller["Ciro"]= normaller["Quantity"] * normaller["UnitPrice"]

hatali_satir= len(hatalilar)
normaller_satir= len(normaller)
toplam_satir= len(df)

#We're correcting that is wrongones (hatalilar) + right ones rows equals to total rows.

print("Are Tables Row Counts Equal?:", "Evet" if toplam_satir== normaller_satir + hatali_satir else "Hayır")

isimtablo= normaller.groupby(['Description'])[["Ciro", "Quantity"]].sum()

#Last year's debt may effect this years, so we add this condition.
isimtablo= isimtablo.loc[isimtablo.Ciro >0]

isimtablo= isimtablo.sort_values(by=['Ciro'], ascending= False).reset_index()
isimtablo['Pay']= ((isimtablo['Ciro']) / (isimtablo['Ciro'].sum())) * 100
isimtablo['KumulatifPay']= isimtablo['Pay'].cumsum()

#Creating the ABC summary. 

isimtablo.loc[isimtablo['KumulatifPay'] > 95, 'Etiket'] = 'C'
isimtablo.loc[(isimtablo['KumulatifPay'] <= 95) & (isimtablo['KumulatifPay']>80), 'Etiket'] = 'B'
isimtablo.loc[isimtablo['KumulatifPay'] <= 80, 'Etiket'] = 'A'

print(isimtablo.loc[0:14])


abc_ozet = isimtablo.groupby("Etiket").agg({
    "Description": "count",
    "Ciro": "sum"
})

abc_ozet["Urun_Yuzde"] = round((abc_ozet["Description"] / abc_ozet["Description"].sum()) * 100, 2)
abc_ozet["Ciro_Yuzde"] = round((abc_ozet["Ciro"] / abc_ozet["Ciro"].sum()) * 100, 2)

print("Cleaned New List:\nABC SUMMARY", abc_ozet)


#STAGE 3: CHART BY TIME 

normaller['InvoiceDate']= pd.to_datetime(normaller['InvoiceDate'])

normaller['Yil_Ay']= normaller['InvoiceDate'].dt.to_period('M')
normaller['Saat']= normaller['InvoiceDate'].dt.hour
normaller['Gun']= normaller['InvoiceDate'].dt.day_name()

aylaragoreciro= normaller.groupby('Yil_Ay').agg({'Ciro': 'sum', 'InvoiceNo': 'nunique'}).reset_index()

print("Revenue According to Months:", aylaragoreciro.head(20).to_string())

#We find the busy hours and days of the company.
gunleregoreciro= normaller.groupby('Gun').agg({'Ciro': 'sum', 'InvoiceNo': 'nunique'}).reset_index()
gunleregoreciro['OrtalamaSatis']= round((gunleregoreciro.Ciro) / (gunleregoreciro.InvoiceNo), 2) 
saatleregoreciro= normaller.groupby('Saat').agg({'Ciro': 'sum', 'InvoiceNo': 'nunique'}).reset_index()

print('Per Day:\n', gunleregoreciro.head(10), '\n\nPer Hour:\n', saatleregoreciro.head(24))

#STAGE 4: RFM Customer Segmentation

rfm_veri= normaller.loc[normaller.CustomerID.notnull()]

analiztarihi= rfm_veri['InvoiceDate'].max() + pd.Timedelta(days=1)

rfm_veri= rfm_veri.groupby('CustomerID').agg({'InvoiceDate': 'max', 'InvoiceNo': 'nunique', 'Ciro': 'sum'})
#We didn't removed empty customerID's at first because we have need the whole income
#but this time we're reviewing by customer, so we are deleting null rows.


#We have to make the revenue>0.01, so the zero's that python
#doesn't see as zeros will be diminish.
rfm_veri= rfm_veri.loc[rfm_veri.Ciro>0.01]
rfm_veri= rfm_veri.rename(columns={'InvoiceDate': 'Recency', 'InvoiceNo': 'Frequency', 'Ciro': 'Monetary'})


#dt.days prevents later process errors.

rfm_veri['Recency']= (analiztarihi - rfm_veri.Recency).dt.days

#Splitting customers by points

rfm_veri['R_Skor']= pd.qcut(rfm_veri["Recency"], 5, labels=[5,4,3,2,1])

#A little check up to frequency shows that more than %25 customers only
#shopped 1 time.
#Our pd.qcut function splits into 5 parts.
#So function raises error when processing that frequency.
#to prevent this, we use .rank(method) so it orders columns.
rfm_veri['F_Skor']= pd.qcut(rfm_veri["Frequency"].rank(method='first'), 5, labels=[1,2,3,4,5])
rfm_veri['M_Skor']= pd.qcut(rfm_veri["Monetary"], 5, labels=[1,2,3,4,5])

#Merging R and F to create the RF Point column

rfm_veri['RF_Point']= rfm_veri.R_Skor.astype('str') + rfm_veri.F_Skor.astype('str')

#We're dividing customers to Status levelss according to their recency-frequency score.

def segment(veri):
    if (veri.R_Skor==1 or veri.R_Skor==2) and (veri.F_Skor==1 or veri.F_Skor==2):
        return 'Hibernating'
    elif (veri.R_Skor==1 or veri.R_Skor==2) and (veri.F_Skor==3 or veri.F_Skor==4):
        return 'Risky'
    elif (veri.R_Skor==1 or veri.R_Skor==2) and veri.F_Skor==5:
        return 'Cant_Loose'
    elif veri.R_Skor==3 and (veri.F_Skor==1 or veri.F_Skor==2):
        return 'About_to_Go'
    elif veri.R_Skor==3 and veri.F_Skor==3:
        return 'Need_Attention'
    elif (veri.R_Skor==3 or veri.R_Skor==4) and (veri.F_Skor==4 or veri.F_Skor==5):
        return 'Loyal_Customer'
    elif veri.R_Skor==4 and veri.F_Skor==1:
        return 'Promising'
    elif veri.R_Skor==5 and veri.F_Skor==1:
        return 'Brand_New'
    elif (veri.R_Skor==4 or veri.R_Skor==5) and (veri.F_Skor==2 or veri.F_Skor==3):
        return 'Potential_Loyalist'
    else:
        return 'Champion'


rfm_veri['Status']= rfm_veri.apply(segment, axis='columns')
print(rfm_veri)

RFM_Overview= rfm_veri.groupby('Status').agg({'Recency': ['count','mean'], 'Frequency':'mean', 'Monetary': ['mean', 'sum']})


#STAGE 5,  creating graphics according to charts 

#LINE GRAPHIC

plt.figure(figsize=(10, 5))
plt.plot(aylaragoreciro['Yil_Ay'].astype(str), aylaragoreciro['Ciro'], marker='o')

plt.title("Monthly_Revenue")
plt.xlabel('Year_Month')
plt.ylabel('Revenue')
plt.xticks(rotation=45)
plt.grid(True)
plt.gca().yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'£{x:,.0f}'))
plt.tight_layout()
plt.savefig('Monthly_Turnover_Graphic.png')
plt.close()

#RFM Segment-Revenue Distribution

RFM_Overview= RFM_Overview.sort_values(by=[('Monetary', 'sum')])
print(RFM_Overview)


#FIRST WE CREATE A GRAPHIC

plt.figure(figsize=(10, 5))
plt.barh(RFM_Overview.index, RFM_Overview[('Monetary','sum')])

plt.title("Customer_Status_Graphic")
plt.xlabel('Monetary')
plt.ylabel('Customers_Level')
plt.xticks(rotation=45)
plt.grid(True, axis= 'x')
plt.gca().xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'£{x:,.0f}'))
plt.tight_layout()
plt.savefig('Customer_Review_Graphic.png')
plt.close()


#Drawing Pareto Curve

#we're using isimtablo

plt.figure(figsize=(10, 5))
plt.plot((isimtablo.index+1) / len(isimtablo) * 100, isimtablo.KumulatifPay)

plt.title('Pareto_Graphic')
plt.ylabel('Cumulative_Share')
plt.xlabel('Product_Percentage')
plt.xticks(rotation=45)
plt.grid(True)
plt.gca().xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'%{x:,.2f}'))
plt.gca().yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'%{x:,.2f}'))
plt.axhline(80, color='red', linestyle='--')
plt.axhline(95, color='orange', linestyle='--')
plt.tight_layout()
plt.savefig('Pareto_Analysis.png')
plt.close()
