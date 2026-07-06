from collections import Counter
import json
from pathlib import Path
import re

# Define paths as clean, reusable constants
REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")


def test_report_exists():
    """Verifies Success Criterion 1: report is written to /app/report.json."""
    assert REPORT_PATH.exists(), "no report.json found"


def test_report_contents():
    """Verifies Success Criterion 2: report contains the required fields with correct values."""
    # Explicitly check that the dependency log file exists for a clearer error message
    assert LOG_PATH.exists(), "access.log not found"

    # Open and parse the JSON file using the Path object directly
    with REPORT_PATH.open("r") as f:
        data = json.load(f)

    # Robustness Check: Verify parsed JSON is a dictionary
    assert isinstance(
        data, dict
    ), f"Expected report.json to be a JSON object (dict), but got {type(data).__name__}"

    # Verify required keys exist
    assert "total_requests" in data, "Missing 'total_requests' key"
    assert "unique_ips" in data, "Missing 'unique_ips' key"
    assert "top_path" in data, "Missing 'top_path' key"

    # Initialize trackers
    total_requests = 0
    unique_ip_set = set()
    path_counter = Counter()

    # Standard log pattern to cleanly extract the IP and URL path
    log_pattern = re.compile(r'^(\S+)\s+\S+\s+\S+\s+\[.*?\]\s+"[A-Z]+\s+(\S+)')

    # Process the log file using the Path object directly
    with LOG_PATH.open("r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            total_requests += 1

            match = log_pattern.match(line)
            if match:
                ip_address = match.group(1)
                url_path = match.group(2)

                unique_ip_set.add(ip_address)
                path_counter[url_path] += 1

    # Calculate expected values
    expected_total = total_requests
    expected_unique_ips = len(unique_ip_set)
    expected_top_path = (
        path_counter.most_common(1)[0][0] if path_counter else None
    )

    # Compare values with informative error messages
    assert (
        data["total_requests"] == expected_total
    ), f"Total requests mismatch: {data['total_requests']} != {expected_total}"

    assert (
        data["unique_ips"] == expected_unique_ips
    ), f"Unique IPs mismatch: {data['unique_ips']} != {expected_unique_ips}"

    assert (
        data["top_path"] == expected_top_path
    ), f"Top path mismatch: '{data['top_path']}' != '{expected_top_path}'"