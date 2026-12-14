-- 1. Rata-rata PM2.5 per kota
SELECT city, ROUND(AVG(pm2_5), 2) AS avg_pm25, ROUND(MAX(pm2_5), 2) AS max_pm25
FROM fact_air_quality JOIN dim_city USING (city_key)
GROUP BY city ORDER BY avg_pm25 DESC;

-- 2. Pola per jam
SELECT hour_key, ROUND(AVG(pm2_5), 2) AS avg_pm25
FROM fact_air_quality GROUP BY hour_key ORDER BY hour_key;

-- 3. Pola per bulan
SELECT year, month, ROUND(AVG(pm2_5), 2) AS avg_pm25
FROM fact_air_quality JOIN dim_date USING (date_key)
GROUP BY year, month ORDER BY year, month;
