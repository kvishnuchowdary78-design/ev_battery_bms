# src/download_data.py
import urllib.request
import os

def download_nasa_data():
    """Download NASA battery dataset"""
    base_url = "https://ti.arc.nasa.gov/c/3/"
    batteries = ['B0005', 'B0006', 'B0007', 'B0018']
    
    os.makedirs('data/raw', exist_ok=True)
    
    for battery in batteries:
        url = f"{base_url}/{battery}.mat"
        output_path = f"data/raw/{battery}.mat"
        
        print(f"Downloading {battery}...")
        try:
            urllib.request.urlretrieve(url, output_path)
            print(f"✓ {battery} downloaded successfully")
        except Exception as e:
            print(f"✗ Error downloading {battery}: {e}")

if __name__ == "__main__":
    download_nasa_data()