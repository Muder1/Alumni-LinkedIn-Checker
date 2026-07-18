import logging

logging.basicConfig(
    filename = "alumni_checker.log",
    level = logging.INFO,
    format = "%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)