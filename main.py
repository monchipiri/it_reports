from src.data_collectors.opmanager import get_availability_data, get_latency_data, get_inventory_data
from datetime import datetime, timedelta

if __name__ == '__main__':

    start_date = datetime.now() - timedelta(days=1)
    start_date = start_date.strftime('%Y-%m-%d')
    end_date = datetime.now()
    end_date = end_date.strftime('%Y-%m-%d')
    print(get_availability_data(start_date, end_date))
    print(get_latency_data(start_date, end_date))
    print(get_inventory_data(start_date, end_date))
