"""Load the 16 study dimensions from a TLC yellow trip parquet file as numeric numpy arrays."""
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

DIMENSIONS = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "RatecodeID",
    "store_and_fwd_flag",
    "PULocationID",
    "DOLocationID",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
]
PICKUP = 0
TIP = DIMENSIONS.index("tip_amount")


def _numeric(column):
    if pa.types.is_string(column.type) or pa.types.is_large_string(column.type):
        return pc.equal(column, "Y").to_numpy(zero_copy_only=False).astype(np.int8)
    if pa.types.is_timestamp(column.type):
        return column.cast("int64").to_numpy(zero_copy_only=False)
    return column.to_numpy(zero_copy_only=False)


def load(path):
    """Return (list of 16 arrays in file order, info). Rows with a null in any study column are dropped."""
    table = pq.read_table(path, columns=DIMENSIONS)
    rows_in_file = table.num_rows
    keep = None
    nulls = {}
    for name in DIMENSIONS:
        col = table.column(name)
        nulls[name] = col.null_count
        valid = pc.is_valid(col)
        keep = valid if keep is None else pc.and_(keep, valid)
    table = table.filter(keep)
    arrays = [_numeric(table.column(name).combine_chunks()) for name in DIMENSIONS]
    info = {"rows_in_file": rows_in_file, "rows_kept": table.num_rows, "nulls_by_column": nulls,
            "types": {name: str(table.schema.field(name).type) for name in DIMENSIONS}}
    return arrays, info
