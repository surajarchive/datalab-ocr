import os
import requests
import time
from pathlib import Path
from itertools import cycle

url = "https://www.datalab.to/api/v1/convert"
headers = {"X-API-Key": os.getenv("DATALAB_API_KEY")}

MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
}


def convert_to_markdown(
    input_file: str,
    output_format: str = "markdown",
    show_spinner: bool = True,
    poll_interval_seconds: int = 2,
) -> str:
    suffix = Path(input_file).suffix.lower()
    content_type = MIME_TYPES.get(suffix)

    if not content_type:
        raise ValueError(
            "Unsupported file type. Use one of: .jpg, .jpeg, .png, .webp, .pdf"
        )

    with open(input_file, "rb") as f:
        response = requests.post(
            url,
            files={"file": (Path(input_file).name, f, content_type)},
            data={"output_format": output_format},
            headers=headers,
        )
    response.raise_for_status()

    data = response.json()
    check_url = data["request_check_url"]
    spinner = cycle("|/-\\")
    attempts = 0

    # Poll until conversion is finished.
    while True:
        attempts += 1
        response = requests.get(check_url, headers=headers)
        response.raise_for_status()
        result = response.json()

        status = result.get("status", "unknown")
        if show_spinner and status != "complete":
            marker = next(spinner)
            print(
                f"\r{marker} Polling conversion... attempt={attempts}, status={status}",
                end="",
                flush=True,
            )

        if status == "complete":
            if show_spinner:
                print(f"\rDone polling after {attempts} attempts.{' ' * 20}")
            return result.get("markdown", "")
        if status in {"failed", "error"}:
            if show_spinner:
                print("\nConversion failed.")
            raise RuntimeError(f"Conversion failed with status: {status}")

        time.sleep(poll_interval_seconds)


if __name__ == "__main__":
    # Call this with either an image path or a PDF path.
    print(convert_to_markdown("document.pdf"))




    