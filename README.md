# 空間資訊分析專案 - Week 1

## 專案概述
這是一個專業的空間資訊分析專案，主要功能包括：
- 串接中央氣象署(CWA)自由氣象站觀測API
- 獲取全台即時氣溫數據
- 使用 Folium 進行地圖視覺化
- 依氣溫進行分色顯示

## 專案結構
```
├── data/                 # 原始資料目錄
├── outputs/              # 分析結果目錄
├── scripts/             # 腳本目錄
│   ├── cwa_weather_api.py          # CWA API串接腳本
│   └── weather_map_visualization.py # 地圖視覺化腳本
├── .env                  # 環境變數配置
├── .gitignore           # Git忽略檔案
├── requirements.txt      # Python套件依賴
└── README.md           # 專案說明文件
```

## 安裝與設定

### 1. 安裝依賴套件
```bash
pip install -r requirements.txt
```

### 2. 設定環境變數
在 `.env` 檔案中設定您的 CWA API 金鑰：
```
CWA_API_KEY=your_cwa_api_key_here
```

### 3. 獲取 CWA API 金鑰
1. 前往 [中央氣象署開放資料平台](https://opendata.cwa.gov.tw/)
2. 註冊帳號並申請 API 金鑰
3. 將金鑰設定到 `.env` 檔案中

## 使用方法

### 1. 獲取氣象資料
```bash
python scripts/cwa_weather_api.py
```
此腳本會：
- 串接 CWA O-A0003-001 API
- 獲取全台 336 個氣象站的即時資料
- 儲存為 CSV 和 JSON 格式到 `outputs/` 目錄

### 2. 生成地圖視覺化
```bash
python scripts/weather_map_visualization.py
```
此腳本會：
- 讀取最新的氣象資料
- 使用 Folium 建立互動式地圖
- 依氣溫分色顯示：
  - 🔵 藍色：氣溫 < 20°C
  - 🟢 綠色：20°C ≤ 氣溫 ≤ 28°C
  - 🟠 橘色：氣溫 > 28°C
- 包含測站名稱與溫度彈出視窗
- 儲存為 HTML 檔案到 `outputs/` 目錄

## 輸出檔案

### 氣象資料檔案
- `cwa_temperature_YYYYMMDD_HHMMSS.csv` - CSV 格式氣象資料
- `cwa_temperature_YYYYMMDD_HHMMSS.json` - JSON 格式氣象資料

### 地圖檔案
- `weather_map_YYYYMMDD_HHMMSS.html` - 互動式地圖檔案

## 資料欄位說明

氣象資料包含以下欄位：
- `station_id` - 測站ID
- `station_name` - 測站名稱
- `latitude` - 緯度
- `longitude` - 經度
- `location` - 行政區位置
- `temperature` - 氣溫 (°C)
- `humidity` - 相對濕度 (%)
- `pressure` - 氣壓 (hPa)
- `wind_speed` - 風速 (m/s)
- `wind_direction` - 風向 (度)
- `observation_time` - 觀測時間
- `data_time` - 資料擷取時間

## 技術棧
- **Python 3.14+**
- **Requests** - HTTP 請求庫
- **Pandas** - 資料處理
- **Folium** - 地圖視覺化
- **Python-dotenv** - 環境變數管理

## API 資訊
- **API 名稱**: 中央氣象署自由氣象站觀測資料
- **API 代碼**: O-A0003-001
- **資料更新頻率**: 即時
- **涵蓋範圍**: 全台 336 個氣象站

## 注意事項
- 請確保 `.env` 檔案中的 API 金鑰正確設定
- 地圖檔案需要在瀏覽器中開啟才能查看互動功能
- 建議定期執行腳本以獲取最新的氣象資料

## 授權
本專案僅供學術研究與教育用途使用。

## 聯絡方式
如有問題或建議，請透過 GitHub Issues 聯繫。
