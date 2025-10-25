
import os
import requests
import pandas as pd
from flask import Flask, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/api/thorchain-data')
def get_thorchain_data():
    start_timestamp = 1672531200
    end_timestamp = 1760054399
    limit = 100  # Increased limit for more data
    offset = 0
    
    base_url = os.getenv("BASE_URL")
    
    all_actions = []
    
    print("Starting to fetch data...")
    
    url = f"{base_url}?limit={limit}&offset={offset}"
    
    try:
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            actions = data.get("actions", [])
            all_actions.extend(actions)
            print(f"Fetched {len(all_actions)} actions.")
        else:
            print(f"Error: {response.status_code}")
            return jsonify({"error": f"Failed to fetch data from Midgard API: {response.status_code}"}), 500
    except requests.exceptions.Timeout:
        print("Request timed out.")
        return jsonify({"error": "Request to Midgard API timed out"}), 500
            
    if all_actions:
        print("Finished fetching data. Now processing...")
        df = pd.json_normalize(all_actions)
        # Extracting the required columns
        df_filtered = pd.DataFrame()
        df_filtered['time'] = pd.to_datetime(df['date'], unit='ns')
        df_filtered['source_token'] = df['in'].apply(lambda x: x[0]['coins'][0]['asset'] if x and x[0]['coins'] else None)
        df_filtered['source_chain_name'] = df['in'].apply(lambda x: x[0]['coins'][0]['asset'].split('.')[0] if x and x[0]['coins'] else None)
        df_filtered['source_wallet_address'] = df['in'].apply(lambda x: x[0]['address'] if x else None)
        df_filtered['destination_token'] = df['out'].apply(lambda x: x[0]['coins'][0]['asset'] if x and x[0]['coins'] else None)
        df_filtered['destination_chain_name'] = df['out'].apply(lambda x: x[0]['coins'][0]['asset'].split('.')[0] if x and x[0]['coins'] else None)
        df_filtered['destination_wallet_address'] = df['out'].apply(lambda x: x[0]['address'] if x else None)
        df_filtered['USD_value'] = df.get('metadata.swap.inPriceUSD')
        df_filtered['integrator_bridge_app_name'] = df.get('metadata.swap.affiliateAddress')

        # Convert dataframe to a list of dictionaries for JSON response
        data_for_frontend = df_filtered.to_dict(orient='records')
        
        return jsonify(data_for_frontend)
    else:
        return jsonify([])

if __name__ == "__main__":
    app.run(debug=True)
