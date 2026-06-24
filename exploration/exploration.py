import pandas as pd

df = pd.read_csv("data/hotel_bookings.csv")

print('DataFrame shape:', df.shape)
print('DataFrame columns:', df.columns)
print(df.iloc[0])
print(df.isnull().sum())

df.drop('company', axis=1, inplace=True)
df.drop('reservation_status', axis=1, inplace=True)

df['children'] = df['children'].fillna(0)
df['country'] = df['country'].fillna("unknown")
print(df["agent"].unique())
print(df.isnull().sum())

print(df.info())
print(df[df['agent'].isna()][['market_segment', 'distribution_channel', 'agent']])

df['agent'] = df['agent'].fillna(0)
print(df.isnull().sum())

colonnes = [
    'adr', 
    'lead_time', 
    'stays_in_weekend_nights', 
    'stays_in_week_nights',
    'adults',
    'children',
    'days_in_waiting_list'
]

for col in colonnes:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    outliers = df[(df[col] < lower) | (df[col] > upper)]
    
    print(f"{'='*40}")
    print(f"📊 {col}")
    print(f"   Min: {df[col].min()} | Max: {df[col].max()}")
    print(f"   Limite haute IQR: {upper:.1f}")
    print(f"   Outliers: {len(outliers)} ({len(outliers)/len(df)*100:.1f}%)")


df = df[(df['adr'] >= 0) & (df['adr'] < 3000)]
df = df[(df['adults'] >= 1) & (df['adults'] <= 20)]
df = df[df['stays_in_week_nights'] <= 30]
df = df[df['lead_time'] <= 500]
print(f"Après : {df.shape[0]} lignes")

print(df["adr"].unique())

# Supprimer les lignes avec 0 nuits et non annulées
df = df[~((df['stays_in_week_nights'] == 0) & 
          (df['stays_in_weekend_nights'] == 0) & 
          (df['is_canceled'] == 0))]


print(f"Après : {df.shape[0]} lignes")
print(f"Supprimées : {622} lignes")
df['date'] = pd.to_datetime(
    df['arrival_date_year'].astype(str) + '-' +
    df['arrival_date_month'] + '-' +
    df['arrival_date_day_of_month'].astype(str),
    format='mixed'
)

df.to_csv('data/hotel_bookings_clean.csv', 
          index=False,
          sep=';',
          encoding='utf-8')

