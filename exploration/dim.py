import pandas as pd


df = pd.read_csv('data/hotel_bookings_clean.csv', sep=';')

df['total_nights'] = df['stays_in_week_nights'] + df['stays_in_weekend_nights']
df['total_revenue'] = df['adr'] * df['total_nights']



dim_hotel = df[['hotel']].drop_duplicates().reset_index(drop=True)
dim_hotel['hotel_id'] = dim_hotel.index + 1
dim_hotel = dim_hotel[['hotel_id', 'hotel']]

dim_meal = df[['meal']].drop_duplicates().reset_index(drop=True)
dim_meal['meal_id'] = dim_meal.index + 1
dim_meal['meal_description'] = dim_meal['meal'].map({
    'BB': 'Bed & Breakfast',
    'HB': 'Half Board',
    'FB': 'Full Board',
    'SC': 'No Meal',
    'Undefined': 'No Meal'
})
dim_meal = dim_meal[['meal_id', 'meal', 'meal_description']]
dim_market = df[['market_segment', 'distribution_channel']]\
    .drop_duplicates().reset_index(drop=True)
dim_market['market_id'] = dim_market.index + 1
dim_market = dim_market[['market_id', 'market_segment', 'distribution_channel']]


dim_customer = df[['country', 'customer_type', 'is_repeated_guest']]\
    .drop_duplicates().reset_index(drop=True)
dim_customer['customer_id'] = dim_customer.index + 1
dim_customer = dim_customer[['customer_id', 'country', 'customer_type', 'is_repeated_guest']]


dim_room = df[['reserved_room_type', 'assigned_room_type', 'deposit_type']]\
    .drop_duplicates().reset_index(drop=True)
dim_room['room_id'] = dim_room.index + 1
dim_room['room_changed'] = (
    dim_room['reserved_room_type'] != dim_room['assigned_room_type']
).astype(int)
dim_room = dim_room[['room_id', 'reserved_room_type', 'assigned_room_type', 
                      'deposit_type', 'room_changed']]

dim_date = df[['date', 'arrival_date_year', 'arrival_date_month',
               'arrival_date_week_number', 'arrival_date_day_of_month']]\
    .drop_duplicates().reset_index(drop=True)
dim_date['date_id'] = dim_date.index + 1

dim_date['quarter'] = pd.to_datetime(dim_date['date']).dt.quarter
dim_date['season'] = pd.to_datetime(dim_date['date']).dt.month.map({
    12: 'Winter',  1: 'Winter',  2: 'Winter',
     3: 'Spring',  4: 'Spring',  5: 'Spring',
     6: 'Summer',  7: 'Summer',  8: 'Summer',
     9: 'Autumn', 10: 'Autumn', 11: 'Autumn'
})

dim_date = dim_date[['date_id', 'date', 'arrival_date_year', 'arrival_date_month',
                      'arrival_date_week_number', 'arrival_date_day_of_month',
                      'quarter', 'season']]
fact = df.copy()

fact = fact.merge(dim_hotel[['hotel_id', 'hotel']], on='hotel')
fact = fact.merge(dim_meal[['meal_id', 'meal']], on='meal')
fact = fact.merge(dim_market[['market_id', 'market_segment', 'distribution_channel']],
                  on=['market_segment', 'distribution_channel'])
fact = fact.merge(dim_customer[['customer_id', 'country', 'customer_type', 'is_repeated_guest']],
                  on=['country', 'customer_type', 'is_repeated_guest'])
fact = fact.merge(dim_room[['room_id', 'reserved_room_type', 'assigned_room_type', 'deposit_type']],
                  on=['reserved_room_type', 'assigned_room_type', 'deposit_type'])
fact = fact.merge(dim_date[['date_id', 'date']], on='date')

fact_reservations = fact[[
    'hotel_id', 'meal_id', 'market_id', 'customer_id', 'room_id', 'date_id',
    'is_canceled', 'lead_time',
    'stays_in_week_nights', 'stays_in_weekend_nights', 'total_nights',
    'adults', 'children', 'babies',
    'adr', 'total_revenue',
    'agent', 'days_in_waiting_list', 'booking_changes',
    'previous_cancellations', 'previous_bookings_not_canceled',
    'required_car_parking_spaces', 'total_of_special_requests',
    'reservation_status_date'
]].reset_index(drop=True)

fact_reservations['reservation_id'] = fact_reservations.index + 1


dim_hotel.to_csv('data/dim_hotel.csv',             index=False, sep=';', encoding='utf-8')
dim_meal.to_csv('data/dim_meal.csv',               index=False, sep=';', encoding='utf-8')
dim_market.to_csv('data/dim_market.csv',           index=False, sep=';', encoding='utf-8')
dim_customer.to_csv('data/dim_customer.csv',       index=False, sep=';', encoding='utf-8')
dim_room.to_csv('data/dim_room.csv',               index=False, sep=';', encoding='utf-8')
dim_date.to_csv('data/dim_date.csv',               index=False, sep=';', encoding='utf-8')
fact_reservations.to_csv('data/fact_reservations.csv', index=False, sep=';', encoding='utf-8')

