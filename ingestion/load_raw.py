import logging
import os
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('ingest')

DATA_DIR = Path(os.getenv('DATA_DIR', 'data'))
FILES = {
    'orders': 'olist_orders_dataset.csv',
    'order_items': 'olist_order_items_dataset.csv',
    'order_payments': 'olist_order_payments_dataset.csv',
    'order_reviews': 'olist_order_reviews_dataset.csv',
    'customers': 'olist_customers_dataset.csv',
    'products': 'olist_products_dataset.csv',
    'sellers': 'olist_sellers_dataset.csv',
    'category_translation': 'product_category_name_translation.csv',
}


def get_engine():
    url = (
        f"postgresql+psycopg2://{os.environ['WH_USER']}:{os.environ['WH_PASSWORD']}"
        f"@{os.getenv('WH_HOST', 'localhost')}:{os.getenv('WH_PORT', '5433')}/{os.environ['WH_DB']}"
    )
    return create_engine(url)


def load_table(engine, table: str, path: Path) -> int:
    df = pd.read_csv(path, dtype=str)          
    df['_loaded_at'] = pd.Timestamp.now(tz='UTC')
    with engine.begin() as conn:           
        df.to_sql(table, conn, schema='raw', if_exists='replace',
                  index=False, chunksize=5000, method='multi')
        loaded = conn.execute(text(f'SELECT COUNT(*) FROM raw.{table}')).scalar_one()
    if loaded != len(df):
        raise RuntimeError(f'{table}: expected {len(df)} rows, found {loaded}')
    return loaded


def main() -> int:
    engine = get_engine()
    failed = []
    for table, filename in FILES.items():
        path = DATA_DIR / filename
        try:
            rows = load_table(engine, table, path)
            log.info('loaded raw.%s: %s rows', table, f'{rows:,}')
        except Exception:
            log.exception('failed to load %s', table)
            failed.append(table)
    if failed:
        log.error('failed tables: %s', ', '.join(failed))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
