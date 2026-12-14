
from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

url = (
    "https://raw.githubusercontent.com/"
    "owid/covid-19-data/master/public/data/owid-covid-data.csv"
)

output_file = RAW_DIR / "owid-covid-data.csv"

print("Downloading COVID-19 dataset from GitHub...")

try:
    with requests.get(url, stream=True, timeout=(20, 120)) as response:
        response.raise_for_status()

        total_size = int(response.headers.get("content-length", 0))
        downloaded = 0

        with open(output_file, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)
                    downloaded += len(chunk)

                    if total_size:
                        percent = downloaded * 100 / total_size
                        print(f"\rProgress: {percent:.1f}%", end="")

    print("\n\nDownload completed successfully!")
    print("File saved:", output_file)
    print("Size:", round(downloaded / (1024 * 1024), 2), "MB")

except requests.exceptions.RequestException as error:
    print("\nDownload failed:", error)
    print("Check your internet connection and try again.")
