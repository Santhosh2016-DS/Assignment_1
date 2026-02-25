import pymysql
import streamlit as st
import pandas as pd
import sqlalchemy as sqlalchemy
from sqlalchemy import create_engine

def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="12345",
        database="eq",
        cursorclass=pymysql.cursors.DictCursor
    )

engine = create_engine ("mysql+pymysql://root:12345@localhost/eq")
st.set_page_config(
    page_title="USGS Earthquake Dashboard",
    layout="wide"
)

queries = {
"1.Top 10 strongest earthquakes (mag).":
"""select
 * from eq 
order by mag desc limit 10;""",

"2.10 deepest earthquakes (depth_km).":
"""select
 * from eq 
order by depth_km desc limit 10;""",

"3.Shallow earthquakes < 50 km and mag > 7.5.":
"""select * 
from eq 
where depth_km < 50 and mag > 7.5;""",

"4.Average depth per continent.":
"""select
CASE
        WHEN country IN ('India', 'China', 'Japan') THEN 'Asia'
        WHEN country IN ('United States', 'Canada') THEN 'North America'
        WHEN country IN ('Brazil', 'Chile') THEN 'South America'
        WHEN country IN ('France', 'Germany') THEN 'Europe'
        WHEN country IN ('Australia') THEN 'Oceania'
        WHEN country IN ('Nigeria', 'Kenya') THEN 'Africa'
        ELSE 'Other'
    END AS continent, avg(depth_km) from eq group by continent;""",

"5.Average magnitude per magnitude type (magType).":
"""select 
avg( magnitude), 
magType from eq 
group by magtype;""",

"6.Year with most earthquakes.":
"""select 
count(year) as year_wise,year, type 
from eq where type = 'earthquake' 
group by year order by year_wise desc limit 1;""",

"7.Month with highest number of earthquakes.":
"""SELECT 
COUNT(CASE WHEN type = 'earthquake' THEN 1 END) AS month_wise_count, 
month, year 
FROM eq GROUP BY year, month 
order by month_wise_count desc limit 1;""",

"8.Day of week with most earthquakes.":
"""SELECT 
COUNT(CASE WHEN type = 'earthquake' THEN 1 END) AS day_wise_count, 
month, year ,day, country
FROM eq GROUP BY year, month , day , country
order by day_wise_count desc limit 1;""",

"9.Count of earthquakes per hour of day.":
"""SELECT 
COUNT(CASE WHEN type = 'earthquake' THEN 1 END) AS hour_wise_count, 
year, month, day, time, country
FROM eq GROUP BY year, month , day , country, time
order by hour_wise_count desc limit 2;""",

"10.Most active reporting network (net).":

"""SELECT 
net, COUNT(*) AS event_count
FROM eq
GROUP BY net
ORDER BY event_count DESC
LIMIT 1;""",

"11.Top 5 places with highest casualties.":
"""SELECT 
place, MAX(sig) AS max_significance
FROM eq
GROUP BY place
ORDER BY max_significance DESC
LIMIT 5;""",

"12.Total estimated economic loss per continent.":
"""SELECT 
    CASE
        WHEN country IN ('India', 'China', 'Japan') THEN 'Asia'
        WHEN country IN ('United States', 'Canada') THEN 'North America'
        WHEN country IN ('Brazil', 'Chile') THEN 'South America'
        WHEN country IN ('France', 'Germany') THEN 'Europe'
        WHEN country IN ('Australia') THEN 'Oceania'
        WHEN country IN ('Nigeria', 'Kenya') THEN 'Africa'
        ELSE 'Other'
    END AS continent,
    SUM(sig) AS total_impact_score
FROM eq
GROUP BY continent
ORDER BY total_impact_score DESC;""",

"13.Average economic loss by alert level.":
"""select 
alert , AVG(sig) as ecnomic_loss 
from eq where alert is not null 
group by alert 
order by ecnomic_loss desc;""",

"14.Count of reviewed vs automatic earthquakes (status).":
"""select 
status, count(*) as count from eq group by status order by count desc;""",

"15.Count by earthquake type (type).":
"""select 
type, count(*) as earthquake_type from eq group by type order by earthquake_type desc;""",

"16.Number of earthquakes by data type (types).":
"""select 
types, count(*) as earthquake from eq group by types order by earthquake desc;""",

"17.Average RMS and gap per continent.":
"""select 
case
WHEN country IN ('India', 'China', 'Japan') THEN 'Asia'
        WHEN country IN ('United States', 'Canada') THEN 'North America'
        WHEN country IN ('Brazil', 'Chile') THEN 'South America'
        WHEN country IN ('France', 'Germany') THEN 'Europe'
        WHEN country IN ('Australia') THEN 'Oceania'
        WHEN country IN ('Nigeria', 'Kenya') THEN 'Africa'
        ELSE 'Other'
    END AS continent,
    AVG (rms) as Average_rms, avg(gap) as Average_gap
    from eq
    group by continent
    order by Average_rms, Average_gap desc;""",
    
"18.Events with high station coverage (nst > threshold).":
"""select 
* from eq where nst > 100 order by nst desc;""",

"19.Number of tsunamis triggered per year.":
"""Select 
year, count(*) as tsunami_count from eq where tsunami = 1 group by year order by year;""",

"20.Count earthquakes by alert levels (red, orange, etc.).":
"""select 
alert, count(*) as earthquake_count from eq where alert is not null group by alert;""",

"21.Find the top 5 countries with the highest average magnitude of earthquakes in past 10 years":
"""select 
country,avg(magnitude) as Average_magnitude from eq where year >= 2015 group by country order by average_magnitude desc limit 5;""",

"22.Find countries that have experienced both shallow and deep earthquakes within the same month.":
"""SELECT 
country, COUNT(*) AS months_with_both
FROM (
    SELECT country, year, month
    FROM eq
    GROUP BY country, year, month
    HAVING 
        SUM(CASE WHEN depth_km < 70 THEN 1 ELSE 0 END) > 0
        AND
        SUM(CASE WHEN depth_km > 300 THEN 1 ELSE 0 END) > 0
) t
GROUP BY country
ORDER BY months_with_both DESC;""",

"23.List the 3 most seismically active regions by combining both frequency and average magnitude.":
"""SELECT 
    country,
    COUNT(*) AS total_events,
    AVG(magnitude) AS avg_magnitude,
    COUNT(*) * AVG(magnitude) AS activity_score
FROM eq
WHERE magnitude IS NOT NULL
GROUP BY country
HAVING COUNT(*) >= 20 
ORDER BY activity_score DESC
LIMIT 3;""",

"24.For each country, calculate the average depth of earthquakes within ±5° latitude range of the equator.":
"""SELECT 
country,COUNT(*) AS total_events,
AVG(depth_km) AS avg_depth_km
FROM eq WHERE latitude BETWEEN -5 AND 5
AND depth_km IS NOT NULL
GROUP BY country
ORDER BY avg_depth_km DESC;""",

"25.Identify countries having the highest ratio of shallow to deep earthquakes.":
"""SELECT 
    country,
    SUM(CASE WHEN depth_km < 70 THEN 1 ELSE 0 END) AS shallow_count,
    SUM(CASE WHEN depth_km > 300 THEN 1 ELSE 0 END) AS deep_count,
    ROUND(
        SUM(CASE WHEN depth_km < 70 THEN 1 ELSE 0 END) * 1.0 /
        NULLIF(SUM(CASE WHEN depth_km > 300 THEN 1 ELSE 0 END), 0),
        2
    ) AS shallow_to_deep_ratio
FROM eq
WHERE depth_km IS NOT NULL
GROUP BY country
HAVING SUM(CASE WHEN depth_km > 300 THEN 1 ELSE 0 END) > 0
   AND COUNT(*) >= 20   -- avoids small-sample bias
ORDER BY shallow_to_deep_ratio DESC;""",

"26.Find the average magnitude difference between earthquakes with tsunami alerts and those without.":
"""SELECT 
tsunami, COUNT(*) AS total_events,
AVG(magnitude) AS avg_magnitude
FROM eq
WHERE magnitude IS NOT NULL
GROUP BY tsunami;""",

"27.Using the gap and rms columns, identify events with the lowest data reliability (highest average error margins).":
"""WITH stats AS (
    SELECT 
        id,
        time,
        place,
        magnitude,
        gap,
        rms,
        (gap / (SELECT MAX(gap) FROM eq)) +
        (rms / (SELECT MAX(rms) FROM eq)) AS normalized_error
    FROM eq
    WHERE gap IS NOT NULL AND rms IS NOT NULL
)
SELECT *
FROM stats
ORDER BY normalized_error DESC
LIMIT 10;""",

"28.Find pairs of consecutive earthquakes (by time) that occurred within 50 km of each other and within 1 hour.":
"""WITH ordered AS (
    SELECT 
        id,
        time,
        latitude,
        longitude,
        magnitude,
        LEAD(id) OVER (ORDER BY time) AS next_id,
        LEAD(time) OVER (ORDER BY time) AS next_time,
        LEAD(latitude) OVER (ORDER BY time) AS next_lat,
        LEAD(longitude) OVER (ORDER BY time) AS next_lon
    FROM eq
)
SELECT 
    id AS event_1,
    next_id AS event_2,
    time AS time_1,
    next_time AS time_2,
    ROUND(
        6371 * ACOS(
            COS(RADIANS(latitude)) *
            COS(RADIANS(next_lat)) *
            COS(RADIANS(next_lon) - RADIANS(longitude)) +
            SIN(RADIANS(latitude)) *
            SIN(RADIANS(next_lat))
        ), 2
    ) AS distance_km
FROM ordered
WHERE next_time IS NOT NULL
  AND TIMESTAMPDIFF(HOUR, time, next_time) <= 1
  AND (
        6371 * ACOS(
            COS(RADIANS(latitude)) *
            COS(RADIANS(next_lat)) *
            COS(RADIANS(next_lon) - RADIANS(longitude)) +
            SIN(RADIANS(latitude)) *
            SIN(RADIANS(next_lat))
        )
      ) <= 50
ORDER BY time;""",

"29.Determine the regions with the highest frequency of deep-focus earthquakes (depth > 300 km).":
"""SELECT 
    country,
    COUNT(*) AS deep_earthquake_count
FROM eq
WHERE depth_km > 300
GROUP BY country
ORDER BY deep_earthquake_count DESC
LIMIT 10;"""
}

st.title("🌍 Global Earthquake Analysis Dashboard")
st.markdown("Analyze USGS earthquake data using pre-built SQL queries.")

# Sidebar
st.sidebar.header("📊 Select Analytical Question")

selected_query = st.sidebar.selectbox("Choose Analysis",list(queries.keys())
)

if st.sidebar.button("Run Analysis"):
    querie = queries[selected_query]
    df = pd.read_sql(querie, engine)

    st.success("Query executed successfully ✅")
    st.subheader(selected_query)

    if df.empty:
        st.warning("No data found for this query.")
    else:
        st.dataframe(df, use_container_width=True)