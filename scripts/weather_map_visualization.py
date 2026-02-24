#!/usr/bin/env python3
"""
氣象站地圖視覺化腳本
使用 folium 在地圖上標示測站位置，依據氣溫進行分色
"""

import pandas as pd
import folium
from folium.plugins import HeatMap
import json
import numpy as np
from datetime import datetime
import os

class WeatherMapVisualizer:
    def __init__(self, data_file=None):
        """
        初始化視覺化工具
        
        Args:
            data_file: 氣象資料檔案路徑 (CSV 或 JSON)
        """
        self.data = None
        self.map = None
        
        if data_file:
            self.load_data(data_file)
    
    def load_data(self, file_path):
        """
        載入氣象資料
        
        Args:
            file_path: 檔案路徑
        """
        try:
            if file_path.endswith('.csv'):
                self.data = pd.read_csv(file_path)
            elif file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)
                self.data = pd.DataFrame(json_data)
            else:
                raise ValueError("不支援的檔案格式，請使用 CSV 或 JSON")
            
            print(f"成功載入 {len(self.data)} 筆氣象資料")
            self.clean_data()
            
        except Exception as e:
            print(f"載入資料失敗: {e}")
    
    def clean_data(self):
        """清理和篩選資料"""
        # 移除沒有經緯度或氣溫資料的記錄
        initial_count = len(self.data)
        
        self.data = self.data.dropna(subset=['latitude', 'longitude', 'temperature'])
        
        # 確保經緯度是數值型態
        self.data['latitude'] = pd.to_numeric(self.data['latitude'], errors='coerce')
        self.data['longitude'] = pd.to_numeric(self.data['longitude'], errors='coerce')
        self.data['temperature'] = pd.to_numeric(self.data['temperature'], errors='coerce')
        
        # 移除無效的經緯度
        self.data = self.data[
            (self.data['latitude'].between(20, 26)) &  # 台灣緯度範圍
            (self.data['longitude'].between(118, 122)) &  # 台灣經度範圍
            (self.data['temperature'].notna())
        ]
        
        final_count = len(self.data)
        print(f"資料清理完成，從 {initial_count} 筆篩選至 {final_count} 筆有效資料")
    
    def get_temperature_color(self, temperature):
        """
        根據氣溫回傳對應顏色
        
        Args:
            temperature: 氣溫值
            
        Returns:
            str: 顏色代碼
        """
        if temperature < 20:
            return 'blue'      # 藍色：氣溫 < 20°C
        elif temperature <= 28:
            return 'green'     # 綠色：20°C ≤ 氣溫 ≤ 28°C
        else:
            return 'orange'    # 橘色：氣溫 > 28°C
    
    def create_base_map(self, center=[23.8, 120.9], zoom=7):
        """
        建立基礎地圖
        
        Args:
            center: 地圖中心點 [緯度, 經度]
            zoom: 縮放級別
        """
        self.map = folium.Map(
            location=center,
            zoom_start=zoom,
            tiles='OpenStreetMap'
        )
        
        # 添加圖層控制
        folium.TileLayer('Stamen Terrain', attr='Stamen Design').add_to(self.map)
        folium.TileLayer('CartoDB positron', attr='CartoDB').add_to(self.map)
        
        return self.map
    
    def add_temperature_markers(self):
        """添加氣象站標記點"""
        if self.data is None or self.map is None:
            print("請先載入資料並建立地圖")
            return
        
        for idx, row in self.data.iterrows():
            # 建立彈出視窗內容
            popup_content = f"""
            <b>{row['station_name']}</b><br>
            位置: {row['location']}<br>
            氣溫: {row['temperature']:.1f}°C<br>
            濕度: {row.get('humidity', 'N/A')}%<br>
            觀測時間: {row['observation_time']}<br>
            測站ID: {row['station_id']}
            """
            
            # 根據氣溫選擇顏色
            color = self.get_temperature_color(row['temperature'])
            
            # 添加圓形標記
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=8,
                popup=folium.Popup(popup_content, max_width=300),
                tooltip=f"{row['station_name']}: {row['temperature']:.1f}°C",
                color='black',
                weight=1,
                fillColor=color,
                fillOpacity=0.7
            ).add_to(self.map)
    
    def add_heatmap(self):
        """添加熱力圖圖層"""
        if self.data is None:
            print("請先載入資料")
            return
        
        # 準備熱力圖資料 [緯度, 經度, 強度]
        heat_data = []
        for idx, row in self.data.iterrows():
            # 使用氣溫作為強度，並標準化到 0-1 範圍
            normalized_temp = (row['temperature'] - self.data['temperature'].min()) / (
                self.data['temperature'].max() - self.data['temperature'].min()
            )
            heat_data.append([row['latitude'], row['longitude'], normalized_temp])
        
        # 添加熱力圖
        HeatMap(
            heat_data,
            name='氣溫熱力圖',
            radius=15,
            blur=10,
            gradient={
                0.0: 'blue',
                0.3: 'cyan',
                0.5: 'lime',
                0.7: 'yellow',
                1.0: 'red'
            }
        ).add_to(self.map)
    
    def add_legend(self):
        """添加圖例"""
        if self.map is None:
            print("請先建立地圖")
            return
        
        legend_html = '''
        <div style="position: fixed; 
                    top: 10px; right: 10px; width: 150px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <h4 style="margin-top:0">氣溫圖例</h4>
        <p><i class="fa fa-circle" style="color:blue"></i> &lt; 20°C</p>
        <p><i class="fa fa-circle" style="color:green"></i> 20-28°C</p>
        <p><i class="fa fa-circle" style="color:orange"></i> &gt; 28°C</p>
        </div>
        '''
        
        self.map.get_root().html.add_child(folium.Element(legend_html))
    
    def add_temperature_statistics(self):
        """添加氣溫統計資訊"""
        if self.data is None or self.map is None:
            print("請先載入資料並建立地圖")
            return
        
        stats = self.data['temperature'].describe()
        
        stats_html = f'''
        <div style="position: fixed; 
                    bottom: 10px; left: 10px; width: 200px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:12px; padding: 10px">
        <h4 style="margin-top:0">氣溫統計</h4>
        <p>測站數量: {len(self.data)}</p>
        <p>平均氣溫: {stats['mean']:.1f}°C</p>
        <p>最高氣溫: {stats['max']:.1f}°C</p>
        <p>最低氣溫: {stats['min']:.1f}°C</p>
        <p>標準差: {stats['std']:.1f}°C</p>
        </div>
        '''
        
        self.map.get_root().html.add_child(folium.Element(stats_html))
    
    def save_map(self, filename=None):
        """
        儲存地圖為HTML檔案
        
        Args:
            filename: 檔案名稱 (可選)
        """
        if self.map is None:
            print("沒有地圖可儲存")
            return
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"outputs/weather_map_{timestamp}.html"
        
        self.map.save(filename)
        print(f"地圖已儲存至: {filename}")
    
    def create_complete_map(self, data_file=None):
        """
        建立完整的氣象地圖
        
        Args:
            data_file: 資料檔案路徑 (可選)
        """
        # 載入資料
        if data_file:
            self.load_data(data_file)
        
        if self.data is None:
            print("請提供資料檔案")
            return
        
        # 建立地圖
        self.create_base_map()
        
        # 添加各種圖層
        self.add_temperature_markers()
        self.add_heatmap()
        self.add_legend()
        self.add_temperature_statistics()
        
        # 添加圖層控制
        folium.LayerControl().add_to(self.map)
        
        # 儲存地圖
        self.save_map()
        
        return self.map

def main():
    """主函數"""
    try:
        # 找到最新的資料檔案
        outputs_dir = "outputs"
        csv_files = [f for f in os.listdir(outputs_dir) if f.endswith('.csv') and 'cwa_temperature' in f]
        
        if not csv_files:
            print("找不到氣象資料檔案，請先執行 cwa_weather_api.py")
            return
        
        # 使用最新的檔案
        latest_file = sorted(csv_files)[-1]
        data_file = os.path.join(outputs_dir, latest_file)
        print(f"使用資料檔案: {data_file}")
        
        # 建立視覺化
        visualizer = WeatherMapVisualizer()
        visualizer.create_complete_map(data_file)
        
        print("氣象地圖視覺化完成！")
        
    except Exception as e:
        print(f"執行錯誤: {e}")

if __name__ == "__main__":
    main()
