import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Set global font size
plt.rcParams.update({'font.size': 12})

# File path to the CSV
file_path = r"C:\Users\covel\OneDrive\Desktop\Heating Day Energy Demand\1-s2.0-S0142061518336196-mmc6.csv"

# Load the CSV data into a DataFrame
df = pd.read_csv(file_path, header=0, skiprows=range(2))

latitudes = {
    'Norway': 60,'Saudi Arabia': 24, 'Singapore': 1
}

# Month tick positions (start of each month in day-of-year)
month_starts = np.array([1, 60, 121, 182, 244, 305, 365])
month_labels = ['Jan', 'Mar', 'May', 'Jul', 'Sep', 'Nov', 'Jan']

# Function to shift the data by 6 months for countries with negative latitudes
def shift_by_six_months(data):
    half = len(data) // 2
    return np.concatenate((data[half:], data[:half]))

# Iterate through each country column and plot the data
for country in df.columns[1:]:
    if country not in latitudes:
        continue
    
    country_data = df[country]
    latitude = latitudes[country]
    
    if latitude < 0:
        country_data = shift_by_six_months(country_data)
    
    country_data_array = np.array(country_data)
    daily_country_data = country_data_array.reshape(-1, 24).mean(axis=1)
    
    mean_demand = daily_country_data.mean()
    normalized_daily_country_data = daily_country_data / mean_demand
    
    days = np.arange(1, len(normalized_daily_country_data) + 1)
    
    plt.figure(figsize=(10, 6))
    plt.plot(days, normalized_daily_country_data, label=f'{country}')
    
    # Updated formatting
    #plt.title(f'Normalized Daily Average Energy Demand - {country}', fontsize=18)
    plt.xlabel('Month', fontsize=18)
    plt.ylabel('Normalized Demand', fontsize=18)
    plt.ylim(0.5, 1.5)
    
    # Replace day-of-year with months
    plt.xticks(month_starts, month_labels, fontsize=18)
    plt.yticks(fontsize=18)
    
    plt.legend(fontsize=18)
    
    # REMOVE gridlines
    # plt.grid(False)
    
    plt.tight_layout()
    
    plt.savefig(
        f"C:\\Users\\covel\\OneDrive\\Desktop\\Heating Day Energy Demand\\Country Daily Demand\\{country}_daily_energy_demand.png",
        dpi=300,
        bbox_inches='tight'
    )
    
    plt.show()