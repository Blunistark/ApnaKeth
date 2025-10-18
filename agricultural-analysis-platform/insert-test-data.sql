-- Insert test NDVI data for our test land parcel
INSERT INTO raw_ndvi_data (land_id, timestamp, ndvi_value, satellite_source, metadata)
VALUES 
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW(), 0.72, 'Sentinel-2', '{"cloud_cover": 5, "resolution": "10m"}'),
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW() - INTERVAL '1 day', 0.71, 'Sentinel-2', '{"cloud_cover": 8, "resolution": "10m"}'),
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW() - INTERVAL '2 days', 0.69, 'Sentinel-2', '{"cloud_cover": 12, "resolution": "10m"}');

-- Insert test weather data
INSERT INTO raw_weather_data (land_id, timestamp, temperature, humidity, precipitation, wind_speed, weather_source)
VALUES 
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW(), 25.5, 65.0, 0.0, 12.5, 'OpenWeather'),
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW() - INTERVAL '1 day', 26.2, 62.0, 2.5, 10.0, 'OpenWeather'),
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW() - INTERVAL '2 days', 24.8, 68.0, 0.5, 8.5, 'OpenWeather');

-- Insert test soil data
INSERT INTO raw_soil_data (land_id, timestamp, ph_level, moisture_content, organic_matter, nitrogen, phosphorus, potassium, soil_source)
VALUES 
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW(), 6.8, 35.5, 3.2, 45.0, 28.0, 180.0, 'FAO'),
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW() - INTERVAL '1 day', 6.9, 38.0, 3.1, 44.0, 27.5, 175.0, 'FAO'),
  ('51002738-8f37-44ec-bbe1-17e1048c88f1', NOW() - INTERVAL '2 days', 6.7, 32.5, 3.3, 46.0, 29.0, 185.0, 'FAO');
