import streamlit as st
import pandas as pd
import mysql.connector

# ----------------------------
# DATABASE CONNECTION
# ----------------------------

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="debt_analysis"
)

mycursor = conn.cursor()

# ----------------------------
# QUERY DICTIONARY
# ----------------------------

queries = {

    "1. Distinct Countries": """
        SELECT DISTINCT country_name
        FROM debt_data;
    """,

    "2. Total Countries": """
        SELECT COUNT(DISTINCT country_name) AS total_countries
        FROM debt_data;
    """,

    "3. Total Indicators": """
        SELECT COUNT(DISTINCT indicator_name) AS total_indicators
        FROM series_metadata;
    """,

    "4. First 10 Records": """
        SELECT *
        FROM debt_data
        LIMIT 10;
    """,

    "5. Total Global Debt": """
        SELECT SUM(debt) AS total_global_debt
        FROM debt_data;
    """,

    "6. Unique Indicators": """
        SELECT DISTINCT indicator_name
        FROM series_metadata;
    """,

    "7. Records Per Country": """
        SELECT country_name,
               COUNT(*) AS record_count
        FROM debt_data
        GROUP BY country_name
        ORDER BY record_count DESC;
    """,

    "8. Debt Greater Than 1 Billion": """
        SELECT *
        FROM debt_data
        WHERE debt > 1000000000;
    """,

    "9. Min Max Avg Debt": """
        SELECT MIN(debt) AS min_debt,
               MAX(debt) AS max_debt,
               AVG(debt) AS avg_debt
        FROM debt_data;
    """,

    "10. Total Records": """
        SELECT COUNT(*) AS total_records
        FROM debt_data;
    """,

    "11. Total Debt By Country": """
        SELECT country_name,
               SUM(debt) AS total_debt
        FROM debt_data
        GROUP BY country_name
        ORDER BY total_debt DESC;
    """,

    "12. Top 10 Countries By Debt": """
        SELECT country_name,
               SUM(debt) AS total_debt
        FROM debt_data
        GROUP BY country_name
        ORDER BY total_debt DESC
        LIMIT 10;
    """,

    "13. Average Debt Per Country": """
        SELECT country_name,
               AVG(debt) AS avg_debt
        FROM debt_data
        GROUP BY country_name;
    """,

    "14. Total Debt Per Indicator": """
        SELECT sm.indicator_name,
        SUM(dd.debt) AS total_debt
        FROM debt_data dd
        JOIN series_metadata sm
        ON dd.series_code = sm.series_code
        GROUP BY sm.indicator_name
        ORDER BY total_debt DESC;
     """,

    "15. Highest Debt Indicator": """
        SELECT sm.indicator_name,
        SUM(dd.debt) AS total_debt
        FROM debt_data dd
        JOIN series_metadata sm
        ON dd.series_code = sm.series_code
        GROUP BY sm.indicator_name
        ORDER BY total_debt DESC
        LIMIT 1;
    """,

    "16. Lowest Debt Country": """
        SELECT country_name,
        SUM(debt) AS total_debt
        FROM debt_data
        GROUP BY country_name
        ORDER BY total_debt ASC
        LIMIT 1;
    """,

    "17. Country Indicator Debt": """
       SELECT dd.country_name,
       sm.indicator_name,
       SUM(dd.debt) AS total_debt
       FROM debt_data dd
       JOIN series_metadata sm
       ON dd.series_code = sm.series_code
       GROUP BY dd.country_name, sm.indicator_name;
    """,

    "18. Indicator Count Per Country": """
        SELECT dd.country_name,
        COUNT(DISTINCT sm.indicator_name) AS indicator_count
        FROM debt_data dd
        JOIN series_metadata sm
        ON dd.series_code = sm.series_code
        GROUP BY dd.country_name;
    """,

    "19. Countries Above Average Debt": """
        SELECT country_name,
               SUM(debt) AS total_debt
        FROM debt_data
        GROUP BY country_name
        HAVING SUM(debt) >
        (
            SELECT AVG(country_total)
            FROM
            (
                SELECT SUM(debt) AS country_total
                FROM debt_data
                GROUP BY country_name
            ) x
        );
    """,

    "20. Country Debt Ranking": """
        SELECT country_name,
               SUM(debt) AS total_debt,
               RANK() OVER (ORDER BY SUM(debt) DESC) AS debt_rank
        FROM debt_data
        GROUP BY country_name;
    """,

    "21. Top 5 Indicators": """
        SELECT sm.indicator_name,
        SUM(dd.debt) AS total_debt
        FROM debt_data dd
        JOIN series_metadata sm
        ON dd.series_code = sm.series_code
        GROUP BY sm.indicator_name
        ORDER BY total_debt DESC
        LIMIT 5;
    """,

    "22. Country Contribution %": """
        SELECT country_name,
               SUM(debt) AS country_debt,
               ROUND(
                   100 * SUM(debt) /
                   (SELECT SUM(debt) FROM debt_data),
                   2
               ) AS contribution_percent
        FROM debt_data
        GROUP BY country_name
        ORDER BY contribution_percent DESC;
    """,

    "23. Top 3 Countries Per Indicator": """
            WITH debt_summary AS (
            SELECT
            sm.indicator_name,
            dd.country_name,
            SUM(dd.debt) AS total_debt
            FROM debt_data dd
            JOIN series_metadata sm
             ON dd.series_code = sm.series_code
             GROUP BY sm.indicator_name, dd.country_name),
            ranked AS (
          SELECT
        indicator_name,
        country_name,
        total_debt,
        RANK() OVER (
            PARTITION BY indicator_name
            ORDER BY total_debt DESC
        ) AS rnk
    FROM debt_summary
)
SELECT
    indicator_name,
    country_name,
    total_debt
FROM ranked
WHERE rnk <= 3
ORDER BY indicator_name, rnk;
                """,

    "24. Max Min Difference": """
        SELECT country_name,
               MAX(debt) AS max_debt,
               MIN(debt) AS min_debt,
               MAX(debt)-MIN(debt) AS debt_difference
        FROM debt_data
        GROUP BY country_name;
    """,

    "25. Top 10 Countries View": """
        SELECT country_name,
               SUM(debt) AS total_debt
        FROM debt_data
        GROUP BY country_name
        ORDER BY total_debt DESC
        LIMIT 10;
    """,

    "26. Debt Categories": """
        SELECT country_name,
               SUM(debt) AS total_debt,
               CASE
                   WHEN SUM(debt) > 100000000000
                       THEN 'High Debt'
                   WHEN SUM(debt) > 10000000000
                       THEN 'Medium Debt'
                   ELSE 'Low Debt'
               END AS debt_category
        FROM debt_data
        GROUP BY country_name;
    """,

    "27. Cumulative Debt": """
       SELECT dd.country_name,
       sm.indicator_name,
       dd.debt,
       SUM(dd.debt) OVER(
           PARTITION BY dd.country_name
           ORDER BY dd.debt
       ) AS cumulative_debt
        FROM debt_data dd
        JOIN series_metadata sm
        ON dd.series_code = sm.series_code;
          """,

    "28. Indicators Above Average": """
        SELECT sm.indicator_name,
        AVG(dd.debt) AS avg_indicator_debt
        FROM debt_data dd
        JOIN series_metadata sm
        ON dd.series_code = sm.series_code
        GROUP BY sm.indicator_name
        HAVING AVG(dd.debt) >
        (SELECT AVG(debt)FROM debt_data);
    """,

    "29. Countries Above 5 Percent": """
        SELECT country_name,
               SUM(debt) AS total_debt,
               ROUND(
                   100 * SUM(debt) /
                   (SELECT SUM(debt)
                    FROM debt_data),
                   2
               ) AS contribution_percent
        FROM debt_data
        GROUP BY country_name
        HAVING ROUND(
                   100 * SUM(debt) /
                   (SELECT SUM(debt)
                    FROM debt_data),
                   2
               ) > 5;
    """,

    "30. Dominant Indicator Per Country": """
        WITH debt_summary AS (
    SELECT dd.country_name,
           sm.indicator_name,
           SUM(dd.debt) AS total_debt
    FROM debt_data dd
    JOIN series_metadata sm
        ON dd.series_code = sm.series_code
    GROUP BY dd.country_name, sm.indicator_name
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER(
               PARTITION BY country_name
               ORDER BY total_debt DESC
           ) AS rn
    FROM debt_summary
)
SELECT country_name,
       indicator_name,
       total_debt
FROM ranked
WHERE rn = 1;
    """
}

# ----------------------------
# STREAMLIT UI
# ----------------------------

st.set_page_config(
    page_title="World Debt Analysis",
    layout="wide"
)

st.title("🌍 World Debt Analysis Dashboard")

selected_query = st.sidebar.selectbox(
    "Choose Analysis",
    list(queries.keys())
)

if st.button("Run Query"):

    query = queries[selected_query]

    mycursor.execute(query)

    rows = mycursor.fetchall()

    columns = [col[0] for col in mycursor.description]

    df = pd.DataFrame(rows, columns=columns)

    st.subheader(selected_query)

    st.dataframe(
        df,
        use_container_width=True
    )

    st.success(f"{len(df)} rows returned")