import os
import requests
import pandas as pd

def get_input(prompt, default=""):
    val = input(prompt).strip()
    return val if val else default

def download_images(links, folder_name):
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
    
    print(f"\nStarting download of {len(links)} images to '{folder_name}'...")
    successful = 0
    
    # Utökad lista med stödda format, inklusive SVG
    supported_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg', '.bmp', '.tiff', '.ico']
    
    for i, url in enumerate(links):
        url = url.strip()
        if not url: continue
        
        try:
            # Guess extension
            ext = ".png" # Standardformat om inget annat hittas
            if "." in url.split('/')[-1]:
                potential_ext = "." + url.split('/')[-1].split('.')[-1].split('?')[0].lower()
                if potential_ext in supported_extensions:
                    ext = potential_ext
            
            filename = os.path.join(folder_name, f"image_{i+1}{ext}")
            
            # Request image
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"[OK] Downloaded: {filename}")
                successful += 1
            else:
                print(f"[FAIL] HTTP {response.status_code} for: {url}")
        except Exception as e:
            print(f"[ERROR] Could not download {url}: {e}")
            
    print("\n=====================================================")
    print(f" DONE! Successfully downloaded {successful} out of {len(links)} images.")
    print(f" You can find them in the '{folder_name}' folder.")
    print("=====================================================")

def main():
    print("=====================================================")
    print("          UNIVERSAL IMAGE DOWNLOADER                 ")
    print("=====================================================")
    print("Welcome! This program helps you bulk download images.")
    print("You can provide image URLs from three different sources:")
    print("  1. A CSV file (e.g., from an e-commerce export)")
    print("  2. A TXT file (one URL per line)")
    print("  3. Direct input (paste URLs directly into the terminal)\n")
    
    choice = get_input("Choose your input method (1, 2, or 3): ")
    links = []
    
    if choice == "1":
        csv_file = get_input("Enter the CSV filename (e.g., data.csv): ")
        if not os.path.exists(csv_file):
            print("Error: File not found.")
            return
        
        delim = get_input("Enter CSV delimiter (press Enter for ';'): ", ";")
        try:
            df = pd.read_csv(csv_file, sep=delim, dtype=str)
            print("\nAvailable columns:", ", ".join(df.columns))
            col = get_input("Enter the column name containing image URLs: ")
            
            if col in df.columns:
                for item in df[col].dropna():
                    # Handle cells with multiple comma-separated URLs
                    links.extend([u.strip() for u in str(item).split(',') if u.strip()])
            else:
                print(f"Error: Column '{col}' not found.")
                return
        except Exception as e:
            print(f"Error reading CSV: {e}")
            return
            
    elif choice == "2":
        txt_file = get_input("Enter the TXT filename (e.g., links.txt): ")
        if not os.path.exists(txt_file):
            print("Error: File not found.")
            return
            
        with open(txt_file, 'r', encoding='utf-8') as f:
            links = [line.strip() for line in f if line.strip()]
            
    elif choice == "3":
        print("\nPaste your image URLs below.")
        print("When you are finished, just press Enter on an empty line:")
        while True:
            line = input("> ").strip()
            if not line:
                break
            # Split by space in case they paste multiple links on one line
            links.extend([u.strip() for u in line.split() if u.strip()])
            
    else:
        print("Invalid choice. Exiting program.")
        return
        
    # Remove duplicates but keep the original order
    unique_links = list(dict.fromkeys(links))
    
    if not unique_links:
        print("\nNo valid links found. Exiting.")
        return
        
    print(f"\nFound {len(unique_links)} unique image links.")
    folder = get_input("Enter a name for the output folder (press Enter for 'downloaded_images'): ", "downloaded_images")
    
    download_images(unique_links, folder)

if __name__ == '__main__':
    main()
