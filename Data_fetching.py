import pandas as pd
import requests
from datetime import datetime as dt
import calendar
import re
import pymysql
import sqlalchemy as sqlalchemy
from sqlalchemy import create_engine


URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

start_year = dt.now().year - 5   # last 5 year data
end_year = dt.now().year

all_records = []

for year in range(start_year, end_year + 1):
  for month in range(1, 13):
    start_date = f'{year}-{month:02d}-01'
    if month == 12:
      end_date = f'{year + 1}-01-01'
    else:
      end_date = f'{year}-{month + 1:02d}-01'

    params = {
        'format': 'geojson',
        'starttime': start_date,
        'endtime': end_date,
        'minmagnitude': 3
    }

    response = requests.get(URL, params=params)
    if response.status_code != 200:
        print(f"⚠️ Failed for {start_date}: {response.text[:200]}")
        continue

    try:
      data = response.json()
    except Exception as e:
        print(f"⚠️ JSON error for {start_date}: {e}")
        continue

    for feature in data['features']:
      properties = feature['properties']
      coordinates = feature['geometry']['coordinates']

      records = {'id' : feature.get('id'),
                 'time' : pd.to_datetime(properties.get("time"), unit="ms"),
                 'updated' : pd.to_datetime(properties.get("updated"), unit="ms"),
                 'magnitude' : properties['mag'],
                 'magType' : properties.get('magType'),
                 'place' : properties['place'],
                 'status' : properties['status'],
                 'tsunami' : properties['tsunami'],
                 'longitude' : coordinates[0],
                 'latitude' : coordinates[1],
                 'depth_km' : coordinates[2],
                 'alert' : properties.get('alert'),
                 'felt' : properties.get('felt'),
                 'cdi' : properties.get('cdi'),
                 'mmi' : properties.get('mmi'),
                 'sig' : properties.get('sig'),
                 'net' : properties.get('net'),
                 'code' : properties.get('code'),
                 'ids' : properties.get('ids'),
                 'sources' : properties.get('sources'),
                 'types' : properties.get('types'),
                 'mag' : properties.get('mag'),
                 'magError' : properties.get('magError'),
                 'depthError' : properties.get('depthError'),
                 'magNst' : properties.get('magNst'),
                 'nst' : properties.get('nst'),
                 'dmin' : properties.get('dmin'),
                 'rms' : properties.get('rms'),
                 'gap' : properties.get('gap'),
                 'type' : properties.get('type')
                 }
      all_records.append(records)

df = pd.DataFrame(all_records)
    
def extraceted_country (place):
  Extract_country = re.search(r",\s*([^,]+)$",place)
  if Extract_country:
    return Extract_country.group(1)
  else:
    return None
df['country'] = df['place'].apply(extraceted_country)

df['sources'] = df['sources'].str.removesuffix(',')
df['sources'] = df['sources'].str.removeprefix(',')
df['types'] = df['types'].str.removesuffix(',')
df['types'] = df['types'].str.removeprefix(',')
df['dmin'] = df['dmin'].fillna(df['dmin'] == 0)
df['dmin'] = df['dmin'].astype(float)
df['nst'] = df['nst'].fillna(df['nst'].median())
df['nst'] = df['nst'].astype(float)
df['rms'] = df['rms'].fillna(df['rms'].mean())
df['rms'] = df['rms'].astype(float)
df['gap'] = df['gap'].fillna(df['gap'].median())
df['gap'] = df['gap'].astype(float)
df['year'] = df['time'].dt.year
df['month'] = df['time'].dt.month
df['day'] = df['time'].dt.day
df['alert'] = df['alert'].str.lower()

df

try:
  Connection = pymysql.connect(host = 'localhost', 
                                     user = 'root', 
                                     password = '12345', 
                                     database = 'eq',
                                     cursorclass = pymysql.cursors.DictCursor)
    
  print('Connected to MySql successfully!')

    # Fetching of results
  engine = create_engine("mysql+pymysql://root:12345@localhost/eq")

    # insert data to MySql

  df.to_sql(name = 'eq',
              con = engine,
              if_exists = 'append',
              index = False)

except Exception as e:
    print(str(e))