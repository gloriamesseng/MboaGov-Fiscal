import re
from datetime import date
from core.logging import LoggingService
logger= LoggingService.get_logger(
    file_name="taxpayer_ETL.log"
)
MONTHS = {
    "janvier": 1,
    "fevrier": 2,
    "février": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "aout": 8,
    "août": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "decembre": 12,
    "décembre": 12,
}


def extract_snapshot_month(filename: str) -> date:
    """
    Extract snapshot date from filename:
    contribuable_2026_mars_2026.xlsx
    """

    name = filename.lower().replace(".xlsx", "")
    try:
        # extract month via regex (plus safe than split)
        match = re.search(
            r"(janvier|fevrier|février|mars|avril|mai|juin|juillet|aout|août|septembre|octobre|novembre|decembre|décembre)",
            name,
        )

        if not match:
            raise ValueError(f"Month not found in filename: {filename}")

        month_str = match.group(1)
        year_match = re.search(r"(20\d{2})", name)

        if not year_match:
            raise ValueError(f"Year not found in filename: {filename}")

        year = int(year_match.group(1))
        month = MONTHS[month_str]

        return date(year, month, 1)
    except Exception as e:
        logger.exception(f"[ERROR]extract_snapshot_month:: {str(e)}")
        raise