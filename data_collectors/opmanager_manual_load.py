import requests
from src.config import settings
from src.db.postgres import get_engine
from sqlalchemy import create_engine
import pandas as pd
from datetime import datetime, timedelta
import time

URL_REPORTS = 'https://srvnves148.neinver.com/api/json/reports/getReportsData'
URL_REPORTS_LIST = 'https://srvnves148.neinver.com/api/json/reports/getReportsList'
params = {'apiKey' : settings.opmanager_api_key, 'isFavouriteNeeded' : False}
reports = [4812, #Devices_by_response_time
           52, #Daily_devices_availability
           5401 #Inventario de equipos por servicio
]
today = datetime.now().date()
engine =create_engine(get_engine())

start_date= datetime(2026,6,30)
end_date= start_date + timedelta(days=1)
now= datetime(2026,7,1)


def get_latency_data(start, end):
    try:
        params_reports = {'apiKey' : settings.opmanager_api_key, 'reportID' : reports[0], 'time' : 'custom', 'viewAs' : 'json',
                          'startTime':start, 'endTime':end}
        report_1 = requests.get(URL_REPORTS, params=params_reports, verify=False)
        report_1 = report_1.json()
        activos = []
        for line in report_1[0]['graphDetails']:
            activos.append(line)
        df = pd.DataFrame(activos)
        df['timestamp'] = today
        df['date'] = pd.to_datetime(start)
        df = df.rename(columns={0: 'device', 1: 'ip_address', 2: 'min', 3: 'max', 4: 'avg'})
        for col in ["min", "max", "avg"]:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
        df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.date
        df.to_sql(
            name="devices_latency",
            schema='it_reports',
            con=engine,
            if_exists='append',
            index=False,
            method='multi',
            chunksize=1000
        )
        time.sleep(3)

        return 'Latency data inserted OK'

    except Exception as e:
        return e


def get_inventory_data(start, end):
    try:
        params_reports = {'apiKey' : settings.opmanager_api_key, 'reportID' : reports[2], 'period' : 'custom', 'viewAs' : 'json',
                          'startTime':start, 'endTime':end}
        report_1 = requests.get(URL_REPORTS, params=params_reports, verify=False)
        report_1 = report_1.json()
        activos = []
        for line in report_1[0]['graphDetails']:
            activos.append(line)
        df = pd.DataFrame(activos)
        df['timestamp'] = today
        df['date'] = pd.to_datetime(start)
        df = df.rename(
            columns={0: 'device', 1: 'ip_address', 2: 'end_user_service', 3: 'environment', 4: 'internal_role',
                     5: 'city', 6: 'country'})
        df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.date
        df.to_sql(
            name="devices_inventory",
            schema='it_reports',
            con=engine,
            if_exists='append',
            index=False,
            method='multi',
            chunksize=1000
        )
        time.sleep(3)

        return 'Inventory data inserted OK'

    except Exception as e:
        return e



def get_availability_data(start, end):
    try:
        params_reports = {'apiKey' : settings.opmanager_api_key, 'reportID' : reports[1], 'period' : 'custom', 'viewAs' : 'json',
                          'startTime':start, 'endTime':end}
        report_1 = requests.get(URL_REPORTS, params=params_reports, verify=False)
        report_1 = report_1.json()
        activos = []
        for line in report_1[0]['graphDetails']:
            activos.append(line)
        df = pd.DataFrame(activos)
        df['timestamp'] = today
        df['date'] = pd.to_datetime(start)
        df = df.drop(
            columns=['parentKey', 'onHold', 'dependentUnavailable', 'downPercent', 'down', 'NOTMONITORED', 'uptime',
                     'deviceName'])
        df = df.rename(columns={'displayName': 'device', 'ipAddress': 'ip_address'})
        df['maintenance'] = df['maintenance'].apply(lambda x: x[:-1])
        df["availability"] = pd.to_numeric(df["availability"], errors="coerce")
        df["maintenance"] = pd.to_numeric(df["maintenance"], errors="coerce")
        df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.date
        df.to_sql(
            name="devices_availability",
            schema='it_reports',
            con=engine,
            if_exists='append',
            index=False,
            method='multi',
            chunksize=1000
        )
        time.sleep(3)

        return 'Availability data inserted OK'

    except Exception as e:
        return e


while start_date < now:
    inicio = start_date.strftime("%Y-%m-%d")
    fin = end_date.strftime("%Y-%m-%d")
    print(get_latency_data(inicio, fin), start_date, end_date)
    #print(get_availability_data(inicio, fin), start_date, end_date)
    #print(get_inventory_data(inicio, fin), start_date, end_date)

    start_date = start_date + timedelta(days=1)
    end_date = start_date + timedelta(days=1)