"""Test configuration.

src/config.py reads AWS settings from the environment when it is imported, so they must
exist before any test module imports src.*. They are forced to dummy values (not
setdefault) so that a real .env on a developer machine can never point a test at the
real bucket. No test talks to AWS: S3 is replaced by in-memory fakes.
"""

import os

os.environ["AWS_PROFILE"] = "test"
os.environ["AWS_REGION"] = "eu-west-1"
os.environ["S3_BUCKET"] = "test-bucket"
