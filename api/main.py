from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI(title = "E-Ticaret Analitik API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#dockerdaki vtye baglanma icin
DB_CONFIG = {
    'dbname': 'airflow', 'user': 'airflow', 'password': 'airflow',
    'host': 'postgres', 'port': '5432'
} #burada portun 5432 olmasi gerekiyor cunku benim postrgre docker containerim icinde 5432 portunu expose ettim. MACimde ise port 5433 ama bu sadece dbeaver icin

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_simulation_date(cursor):
    # Airflow Variable'lari ayni postgresteki "variable" tablosunda tutuluyor, dashboard da bu tarihi baz almali
    cursor.execute("SELECT val FROM variable WHERE key = 'SIMULASYON_TARIHI';")
    row = cursor.fetchone()
    return row["val"] if row else "2010-12-01"


@app.get("/api/dashboard/latest")
def get_latest_dashboard_data():
    print("Istek alindi: En guncel analizler cekiliyor...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor) #RealDictCursor

        query = """
        SELECT k.target_date, k.total_revenue, k.total_orders, k.total_customers, 
                k.aov, k.top_products, k.top_countries, k.rfm_segments, k.hourly_sales,
                a.risk_analysis, a.urgent_action, a.hidden_opportunity
            FROM daily_kpi k 
            LEFT JOIN ai_insights a ON k.target_date = a.target_date
            WHERE k.target_date = %s;
        """

        cursor.execute(query, (get_simulation_date(cursor),))
        result = cursor.fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Henuz veri tabaninda islenmis bir veri yok.")
        
        return result #fastapi sozlugu otomatik jsona ceviriyormus !!!!

    #Bu sekilde yakaladigi hatayi tekrardan 500 olarak degistirmesinin onune gectik!
    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))  #bu sekilde exception yazimi yapilabiliyor:

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()


@app.get("/api/dashboard/history")
def get_historical_data():
    print("İstek alındı: Geçmiş 14 günün trend verisi çekiliyor...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Son 14 günün verisini al, ancak grafikte soldan sağa doğru (eskiden yeniye)
        # düzgün çizilebilmesi için alt sorgu (subquery) ile ASC (artan) sıraya diz.
        query = """
            SELECT target_date, total_revenue, total_orders 
            FROM (
                SELECT target_date, total_revenue, total_orders 
                FROM daily_kpi
                WHERE target_date <= %s
                ORDER BY target_date DESC
                LIMIT 14
            ) AS subquery
            ORDER BY target_date ASC;
        """
        cursor.execute(query, (get_simulation_date(cursor),)) #execute ikinci parametre olarak tuple ya da liste bekliyor, eger virgul eklemezsen duz string oluyor ve psycopg2 de onu harf harf okumaya calisir ornek "2010-12-15" için 10 parametre var ama sorguda 1 tane %s var. 
        results = cursor.fetchall()

        if not results:
            raise HTTPException(status_code=404, detail="Geçmiş veri bulunamadı.")

        return results

    except HTTPException:
        raise
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))  
    
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()