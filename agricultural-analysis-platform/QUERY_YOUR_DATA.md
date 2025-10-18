# Querying Your Real Data

Now that you have real data ingested, here's how to access it:

## Connect to Database

```powershell
# Connect to TimescaleDB (temporal data)
docker exec -it temporal-db psql -U postgres -d temporal_data

# Or if running locally:
psql -h localhost -p 5435 -U postgres -d temporal_data
# Password: temporal_pass_2024
```

## Sample Queries

### 1. View Latest NDVI Data

```sql
-- Get all NDVI measurements for your land
SELECT 
    timestamp,
    ndvi_value,
    satellite_source,
    metadata->>'cloud_cover' as cloud_cover,
    metadata->>'resolution' as resolution,
    created_at
FROM raw_ndvi_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
ORDER BY timestamp DESC;
```

**Expected Output:**
```
     timestamp      | ndvi_value | satellite_source | cloud_cover | resolution |         created_at         
--------------------+------------+------------------+-------------+------------+----------------------------
 2025-09-18 00:00:00|      0.720 | Sentinel-2       | 12.5        | 10m        | 2025-10-18 19:49:53.123456
 2025-09-23 00:00:00|      0.754 | Sentinel-2       | 8.3         | 10m        | 2025-10-18 19:49:53.234567
 ...
```

### 2. View Weather Data

```sql
-- Get weather data for the last 7 days
SELECT 
    timestamp,
    temperature,
    humidity,
    precipitation,
    wind_speed,
    weather_source
FROM raw_weather_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
    AND timestamp > NOW() - INTERVAL '7 days'
ORDER BY timestamp DESC;
```

**Expected Output:**
```
     timestamp      | temperature | humidity | precipitation | wind_speed | weather_source
--------------------+-------------+----------+---------------+------------+----------------
 2025-10-18 12:00:00|       18.5  |    72.0  |          0.0  |      15.3  | Open-Meteo
 2025-10-17 12:00:00|       17.2  |    68.5  |          2.3  |      12.1  | Open-Meteo
 ...
```

### 3. View Soil Data

```sql
-- Get soil properties for your land
SELECT 
    ph_level,
    moisture_content,
    organic_matter,
    nitrogen,
    phosphorus,
    potassium,
    soil_source,
    created_at
FROM raw_soil_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
ORDER BY created_at DESC
LIMIT 1;
```

**Expected Output:**
```
 ph_level | moisture_content | organic_matter | nitrogen | phosphorus | potassium | soil_source |         created_at         
----------+------------------+----------------+----------+------------+-----------+-------------+----------------------------
      6.8 |             35.5 |            3.2 |     45.0 |       28.0 |     180.0 | SoilGrids   | 2025-10-18 19:49:53.456789
```

### 4. Combined Analysis Query

```sql
-- Combine NDVI and weather data for correlation analysis
WITH latest_weather AS (
    SELECT 
        DATE(timestamp) as date,
        AVG(temperature) as avg_temp,
        SUM(precipitation) as total_precip,
        AVG(humidity) as avg_humidity
    FROM raw_weather_data
    WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
    GROUP BY DATE(timestamp)
),
latest_ndvi AS (
    SELECT 
        DATE(timestamp) as date,
        AVG(ndvi_value) as avg_ndvi
    FROM raw_ndvi_data
    WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
    GROUP BY DATE(timestamp)
)
SELECT 
    n.date,
    n.avg_ndvi,
    w.avg_temp,
    w.total_precip,
    w.avg_humidity
FROM latest_ndvi n
LEFT JOIN latest_weather w ON n.date = w.date
ORDER BY n.date DESC;
```

### 5. Time-Series Analysis

```sql
-- Get NDVI trend over time
SELECT 
    DATE_TRUNC('week', timestamp) as week,
    AVG(ndvi_value) as avg_ndvi,
    MIN(ndvi_value) as min_ndvi,
    MAX(ndvi_value) as max_ndvi,
    COUNT(*) as measurement_count
FROM raw_ndvi_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
GROUP BY DATE_TRUNC('week', timestamp)
ORDER BY week DESC;
```

### 6. Data Completeness Check

```sql
-- Check how much data you have
SELECT 
    'NDVI' as data_type,
    COUNT(*) as record_count,
    MIN(timestamp) as earliest,
    MAX(timestamp) as latest
FROM raw_ndvi_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'

UNION ALL

SELECT 
    'Weather' as data_type,
    COUNT(*) as record_count,
    MIN(timestamp) as earliest,
    MAX(timestamp) as latest
FROM raw_weather_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'

UNION ALL

SELECT 
    'Soil' as data_type,
    COUNT(*) as record_count,
    MIN(timestamp) as earliest,
    MAX(timestamp) as latest
FROM raw_soil_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca';
```

**Expected Output:**
```
 data_type | record_count |      earliest       |       latest        
-----------+--------------+---------------------+---------------------
 NDVI      |            5 | 2025-09-18 00:00:00 | 2025-10-13 00:00:00
 Weather   |           31 | 2025-09-19 12:00:00 | 2025-10-18 12:00:00
 Soil      |            1 | 2025-10-18 19:49:53 | 2025-10-18 19:49:53
```

## Export Data to CSV

```sql
-- Export NDVI data to CSV
\copy (SELECT * FROM raw_ndvi_data WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca' ORDER BY timestamp) TO 'ndvi_data.csv' CSV HEADER;

-- Export weather data to CSV
\copy (SELECT * FROM raw_weather_data WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca' ORDER BY timestamp) TO 'weather_data.csv' CSV HEADER;

-- Export soil data to CSV
\copy (SELECT * FROM raw_soil_data WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca' ORDER BY timestamp) TO 'soil_data.csv' CSV HEADER;
```

## Python Script to Query Data

```python
import asyncpg
import asyncio
import json

async def query_ndvi_data(land_id):
    conn = await asyncpg.connect(
        host='localhost',
        port=5435,
        user='postgres',
        password='temporal_pass_2024',
        database='temporal_data'
    )
    
    rows = await conn.fetch("""
        SELECT 
            timestamp,
            ndvi_value,
            metadata
        FROM raw_ndvi_data
        WHERE land_id = $1
        ORDER BY timestamp DESC
    """, land_id)
    
    for row in rows:
        print(f"Date: {row['timestamp']}, NDVI: {row['ndvi_value']}")
        print(f"Metadata: {json.dumps(row['metadata'], indent=2)}")
        print("-" * 50)
    
    await conn.close()

# Run it
asyncio.run(query_ndvi_data('95d55263-93a5-46c2-adad-f945d977bcca'))
```

## Visualize with psql

```sql
-- Simple ASCII chart of NDVI values
SELECT 
    DATE(timestamp) as date,
    ROUND(ndvi_value, 2) as ndvi,
    REPEAT('█', (ndvi_value * 50)::int) as chart
FROM raw_ndvi_data
WHERE land_id = '95d55263-93a5-46c2-adad-f945d977bcca'
ORDER BY timestamp;
```

**Expected Output:**
```
    date    | ndvi |                    chart                    
------------+------+---------------------------------------------
 2025-09-18 | 0.72 | ████████████████████████████████████
 2025-09-23 | 0.75 | █████████████████████████████████████
 2025-09-28 | 0.68 | ██████████████████████████████████
```

## Next Steps

1. **Verify Data Quality**: Run the queries above to check your data
2. **Set Up ML Pipeline**: Use this data to train/test your ML models
3. **Create Dashboards**: Visualize trends over time
4. **Automate Ingestion**: Set up scheduled jobs to fetch data regularly

---

## Troubleshooting

### "No data returned"
- Check the land_id is correct
- Verify data ingestion was successful
- Check the timestamp range

### "Connection refused"
- Ensure TimescaleDB container is running: `docker ps`
- Check port 5435 is not blocked
- Verify credentials in config

### "Permission denied"
- You may need to connect as superuser
- Or grant permissions: `GRANT SELECT ON ALL TABLES IN SCHEMA public TO your_user;`

---

Enjoy your real agricultural data! 🌾📊
