
import pandas as pd


def create_report(results):
    """Convert inspection results into a table."""
    return pd.DataFrame(results)


def create_csv(results):
    """Create a downloadable CSV report."""
    dataframe = create_report(results)
    return dataframe.to_csv(index=False).encode("utf-8")
