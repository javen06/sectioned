from pathlib import Path

from sectioned.batch import parse_csv

sample = Path(__file__).with_name("sample_jobs.csv")
print(parse_csv(str(sample), "description", preset="job_description").to_string(index=False))
