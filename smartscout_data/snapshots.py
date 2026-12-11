"""Local-only snapshot integrity and logical parity."""
from hashlib import sha256
from pathlib import Path

def digest(path):
    h=sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def verify_digest(path,expected):
    if digest(path)!=expected:
        raise ValueError("snapshot hash mismatch")

def compare_frames(left,right,keys):
    import pandas as pd
    if not keys or list(left.columns)!=list(right.columns):
        raise ValueError("schema mismatch")
    for frame in (left,right):
        if frame[keys].isna().any().any() or frame.duplicated(keys).any():
            raise ValueError("invalid snapshot keys")
    pd.testing.assert_frame_equal(left.sort_values(keys).reset_index(drop=True),right.sort_values(keys).reset_index(drop=True),check_dtype=True,check_exact=True)

def compare_files(csv_path,parquet_path,keys,dtypes):
    import pandas as pd
    compare_frames(pd.read_csv(csv_path,dtype=dtypes),pd.read_parquet(parquet_path),keys)
