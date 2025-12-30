# TK-PM25-TW

用 TKinter 製作偵測台灣最新 PM2.5 資訊的 app。

## 使用方式（uv）

1. 安裝 uv（若尚未安裝）：`pip install uv`
2. 建立虛擬環境並安裝依賴：`uv sync`
3. 執行應用程式：`uv run tk-pm25`

如果想直接用 Python 執行，不走指令檔，也可以：`uv run python tk_pm25.py`

> 注意：
>
> - GUI 需系統層有 Tk/Tcl 支援。
> - 若已申請環境部新版 API 金鑰，設定環境變數 `AQI_API_KEY` 後會優先呼叫 `https://data.moenv.gov.tw/api/v2/aqx_p_432?...`，否則退回舊版 `https://opendata.epa.gov.tw/ws/Data/AQI/?$format=json`，再嘗試 `http://opendata2.epa.gov.tw/AQI.json`。
> - 若網路失敗則會讀取本地 `sample_aqi.json` 作示範資料。

![image](https://github.com/appfromapexxx/TK-PM25-TW/blob/main/1.png)
