#!/usr/bin/env python3
"""
中央氣象署(CWA)自由氣象站觀測API串接腳本
API代碼: O-A0003-001
獲取全台即時氣溫數據
"""

import os
import requests
import json
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 載入環境變數
load_dotenv()

class CWAWeatherAPI:
    def __init__(self):
        self.api_key = os.getenv('CWA_API_KEY')
        if not self.api_key:
            raise ValueError("CWA_API_KEY not found in environment variables")
        
        self.base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
        self.dataset_id = "O-A0003-001"  # 自由氣象站觀測資料
        
    def get_weather_data(self, limit=None):
        """
        獲取氣象站觀測資料
        
        Args:
            limit: 限制回傳資料筆數 (可選)
            
        Returns:
            dict: API回應資料
        """
        url = f"{self.base_url}/{self.dataset_id}"
        params = {
            'Authorization': self.api_key,
            'format': 'JSON'
        }
        
        if limit:
            params['limit'] = limit
            
        try:
            response = requests.get(url, params=params, verify=False)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"API請求失敗: {e}")
            return None
    
    def extract_temperature_data(self, weather_data):
        """
        從API回應中提取氣溫資料
        
        Args:
            weather_data: API回應資料
            
        Returns:
            list: 包含氣溫資料的字典列表
        """
        if not weather_data or 'records' not in weather_data:
            return []
            
        temperature_data = []
        records = weather_data['records']
        
        for i, location in enumerate(records['Station']):
            if i == 0:  # 只顯示第一筆的結構作為範例
                print(f"第一筆氣象站資料結構: {list(location.keys())}")
                if 'GeoInfo' in location:
                    print(f"GeoInfo結構: {list(location['GeoInfo'].keys())}")
                if 'WeatherElement' in location:
                    print(f"WeatherElement類型: {type(location['WeatherElement'])}")
                    if isinstance(location['WeatherElement'], list) and len(location['WeatherElement']) > 0:
                        print(f"第一個WeatherElement結構: {list(location['WeatherElement'][0].keys())}")
            
            # 提取基本資訊 - 使用安全的方式獲取鍵值
            station_info = {
                'station_id': location.get('StationId', 'N/A'),
                'station_name': location.get('StationName', 'N/A'),
                'latitude': float(location['GeoInfo']['Coordinates'][0]['StationLatitude']) if 'GeoInfo' in location and 'Coordinates' in location['GeoInfo'] else None,
                'longitude': float(location['GeoInfo']['Coordinates'][0]['StationLongitude']) if 'GeoInfo' in location and 'Coordinates' in location['GeoInfo'] else None,
                'location': (location.get('GeoInfo', {}).get('CountyName', '') + location.get('GeoInfo', {}).get('TownName', '')) if 'GeoInfo' in location else 'N/A',
                'observation_time': location.get('ObsTime', {}).get('DateTime', 'N/A') if 'ObsTime' in location else 'N/A',
                'data_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # 提取氣象要素 - WeatherElement是字典不是列表
            weather_elements = {}
            if 'WeatherElement' in location and isinstance(location['WeatherElement'], dict):
                weather_element = location['WeatherElement']
                for element_name, element_value in weather_element.items():
                    if element_name == 'AirTemperature':
                        try:
                            weather_elements['temperature'] = float(element_value)
                        except (ValueError, TypeError):
                            weather_elements['temperature'] = None
                    elif element_name == 'RelativeHumidity':
                        try:
                            weather_elements['humidity'] = float(element_value)
                        except (ValueError, TypeError):
                            weather_elements['humidity'] = None
                    elif element_name == 'AirPressure':
                        try:
                            weather_elements['pressure'] = float(element_value)
                        except (ValueError, TypeError):
                            weather_elements['pressure'] = None
                    elif element_name == 'WindSpeed':
                        try:
                            weather_elements['wind_speed'] = float(element_value)
                        except (ValueError, TypeError):
                            weather_elements['wind_speed'] = None
                    elif element_name == 'WindDirection':
                        try:
                            weather_elements['wind_direction'] = float(element_value)
                        except (ValueError, TypeError):
                            weather_elements['wind_direction'] = None
            
            # 合併資料
            station_info.update(weather_elements)
            temperature_data.append(station_info)
            
        return temperature_data
    
    def save_to_csv(self, data, filename=None):
        """
        將資料儲存為CSV檔案
        
        Args:
            data: 要儲存的資料
            filename: 檔案名稱 (可選，預設使用時間戳)
        """
        if not data:
            print("沒有資料可儲存")
            return
            
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"outputs/cwa_temperature_{timestamp}.csv"
            
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"資料已儲存至: {filename}")
        
    def save_to_json(self, data, filename=None):
        """
        將資料儲存為JSON檔案
        
        Args:
            data: 要儲存的資料
            filename: 檔案名稱 (可選，預設使用時間戳)
        """
        if not data:
            print("沒有資料可儲存")
            return
            
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"outputs/cwa_temperature_{timestamp}.json"
            
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"資料已儲存至: {filename}")

def main():
    """主函數"""
    try:
        # 初始化API客戶端
        cwa_api = CWAWeatherAPI()
        print("成功載入CWA API金鑰")
        
        # 獲取氣象資料
        print("正在獲取氣象站觀測資料...")
        weather_data = cwa_api.get_weather_data()
        
        if weather_data:
            print(f"API回應結構: {list(weather_data.keys())}")
            if 'records' in weather_data:
                print(f"records結構: {list(weather_data['records'].keys())}")
            print(f"成功獲取資料，共 {len(weather_data['records']['Station'])} 個氣象站")
            
            # 提取氣溫資料
            temperature_data = cwa_api.extract_temperature_data(weather_data)
            print(f"成功提取 {len(temperature_data)} 筆氣溫資料")
            
            # 顯示前5筆資料
            if temperature_data:
                print("\n前5筆氣溫資料:")
                for i, data in enumerate(temperature_data[:5]):
                    print(f"{i+1}. {data['station_name']} ({data['location']}): "
                          f"{data.get('temperature', 'N/A')}°C, "
                          f"濕度: {data.get('humidity', 'N/A')}%")
            
            # 儲存資料
            cwa_api.save_to_csv(temperature_data)
            cwa_api.save_to_json(temperature_data)
            
        else:
            print("無法獲取氣象資料")
            
    except ValueError as e:
        print(f"設定錯誤: {e}")
        print("請確保 .env 檔案中包含 CWA_API_KEY")
    except Exception as e:
        print(f"執行錯誤: {e}")

if __name__ == "__main__":
    main()
