import pandas as pd
import numpy as np


def clean_data(input_file, output_file):
    print("Loading data...")
    # Load the dataset
    df = pd.read_csv(input_file)

    # 1. Handle Dates and Times
    print("Cleaning Dates and Times...")
    df['DATE OCC'] = pd.to_datetime(df['DATE OCC'], format='%m/%d/%Y %I:%M:%S %p', errors='coerce')

    # Pad TIME OCC with zeros (e.g., 845 -> 0845) and extract the Hour
    df['TIME OCC'] = df['TIME OCC'].astype(str).str.zfill(4)
    df['Hour_of_Day'] = df['TIME OCC'].str[:2].astype(int)

    # Create Time of Day Segments
    def get_time_segment(hour):
        if 5 <= hour < 12:
            return 'Morning'
        elif 12 <= hour < 17:
            return 'Afternoon'
        elif 17 <= hour < 21:
            return 'Evening'
        else:
            return 'Night'

    df['Time_Segment'] = df['Hour_of_Day'].apply(get_time_segment)

    # 2. Decode Demographics (Victim Descent)
    # Based on LAPD codes
    descent_map = {
        'A': 'Other Asian', 'B': 'Black', 'C': 'Chinese', 'D': 'Cambodian',
        'F': 'Filipino', 'G': 'Guamanian', 'H': 'Hispanic/Latin/Mexican',
        'I': 'American Indian/Alaskan Native', 'J': 'Japanese', 'K': 'Korean',
        'L': 'Laotian', 'O': 'Other', 'P': 'Pacific Islander', 'S': 'Samoan',
        'U': 'Hawaiian', 'V': 'Vietnamese', 'W': 'White', 'X': 'Unknown', 'Z': 'Asian Indian'
    }
    df['Victim_Descent_Full'] = df['Vict Descent'].map(descent_map).fillna('Unknown')

    # 3. Create High-Level Crime Categories
    # Reducing 100+ crime types into manageable groups for visualization
    def categorize_crime(desc):
        desc = str(desc).upper()
        if any(x in desc for x in ['ASSAULT', 'BATTERY', 'HOMICIDE', 'MANSLAUGHTER', 'RAPE', 'KIDNAP']):
            return 'Violent Crime'
        elif any(x in desc for x in ['THEFT', 'BURGLARY', 'ROBBERY', 'STOLEN', 'PICKPOCKET', 'SNATCH', 'SHOPLIFTING']):
            return 'Property/Theft'
        elif any(x in desc for x in ['VANDALISM', 'TRESPASSING']):
            return 'Vandalism/Trespass'
        elif any(x in desc for x in ['IDENTITY', 'FRAUD', 'FORGERY', 'EMBEZZLEMENT']):
            return 'Fraud/Financial'
        elif any(x in desc for x in ['WEAPON', 'FIREARM']):
            return 'Weapon Violations'
        else:
            return 'Other'

    print("Categorizing Crimes...")
    df['Crime_Category'] = df['Crm Cd Desc'].apply(categorize_crime)

    # 4. Clean Geolocation
    # Remove rows where Lat/Lon is 0 (Null Island)
    initial_len = len(df)
    df = df[(df['LAT'] != 0) & (df['LON'] != 0)]
    print(f"Removed {initial_len - len(df)} rows with invalid coordinates.")

    # 5. Save
    print(f"Saving cleaned data to {output_file}...")
    df.to_csv(output_file, index=False)
    print("Done! Ready for Tableau.")


if __name__ == "__main__":
    # Assuming the input file is in the same directory
    input_filename = "Crime_Data_from_2020_to_Present.csv"
    output_filename = "Cleaned_LA_Crime_Data.csv"

    try:
        clean_data(input_filename, output_filename)
    except FileNotFoundError:
        print(f"Error: Could not find {input_filename}. Make sure the CSV is in the same folder.")