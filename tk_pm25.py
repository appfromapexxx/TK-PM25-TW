import os
import math
import os
import tkinter as tk
import pandas as pd
from pathlib import Path

LOCAL_FALLBACK = Path(__file__).with_name("sample_aqi.json")
DEFAULT_AQI_URLS = [
    "https://opendata.epa.gov.tw/ws/Data/AQI/?$format=json",  # 舊版官方無金鑰來源
    "http://opendata2.epa.gov.tw/AQI.json",  # 備援：原本使用的來源
]

data = None
win = None
city = None
site = None
result1 = None
citylist = []
sitelist = []
listradio = []
frame2 = None


def build_aqi_urls():
    urls = []
    api_key = os.getenv("AQI_API_KEY")
    if api_key:
        urls.append(
            f"https://data.moenv.gov.tw/api/v2/aqx_p_432?offset=0&limit=1000&format=json&api_key={api_key}"
        )
    urls.extend(DEFAULT_AQI_URLS)
    return urls


def load_dataframe(source: str | Path) -> pd.DataFrame:
    df = pd.read_json(source)
    # 新版 API 會將資料放在 records，轉成 DataFrame
    if "records" in df.columns and len(df["records"]) > 0:
        df = pd.DataFrame(df["records"].iloc[0])
    return df


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {}
    for col in df.columns:
        lower = col.lower()
        if lower == "pm2_5" and "PM2.5" not in df.columns:
            rename_map[col] = "PM2.5"
        elif lower == "pm10" and "PM10" not in df.columns:
            rename_map[col] = "PM10"
        elif lower == "sitename" and "SiteName" not in df.columns:
            rename_map[col] = "SiteName"
        elif lower == "county" and "County" not in df.columns:
            rename_map[col] = "County"
    if rename_map:
        df = df.rename(columns=rename_map)
    return df


def rbCity():
    global sitelist, listradio
    sitelist.clear()
    for r in listradio:
        r.destroy()
    n=0
    for c1 in data["County"]:
        if(c1 == city.get()):
            sitelist.append(data.iloc[n, 0])
        n += 1    
    sitemake()
    rbSite()

def rbSite():
    n = 0
    for s in data.iloc[:, 0]:
        if(s == site.get()):
            pm = data.loc[n, "PM2.5"] if "PM2.5" in data.columns else ""
            try:
                pm_val = float(pm)
                if math.isnan(pm_val):
                    raise ValueError
            except Exception:  # noqa: BLE001
                result1.set(s + "站的 PM2.5 值目前無資料！")
            else:
                if pm_val <= 35:
                    grade1 = "低"
                elif pm_val <= 53:
                    grade1 = "中"
                elif pm_val <= 70:
                    grade1 = "高"
                else:
                    grade1 = "非常高"
                result1.set(s + "站的 PM2.5 值為「" + str(int(pm_val)) + "」：「" + grade1 + "」等級")
            break
        n += 1
    
def clickRefresh():
    global data
    try:
        data = fetch_data()
        rbSite()
    except Exception as exc:  # noqa: BLE001
        result1.set(f"更新失敗：{exc}")

def sitemake():
    global sitelist, listradio
    for c1 in sitelist:
        rbtem = tk.Radiobutton(frame2,fg="black", text=c1, variable=site, value=c1, command=rbSite)
        listradio.append(rbtem)
        if(c1==sitelist[0]):      
            rbtem.select()
        rbtem.pack(side="left")


def fetch_data():
    errors = []
    for url in build_aqi_urls():
        try:
            df = load_dataframe(url)
            return normalize_columns(df)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{url}: {exc}")
    if LOCAL_FALLBACK.exists():
        try:
            df = load_dataframe(LOCAL_FALLBACK)
            return normalize_columns(df)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{LOCAL_FALLBACK}: {exc}")
    raise RuntimeError("取得 AQI 資料失敗，嘗試來源：\n" + "\n".join(errors))


def main():
    global data, win, city, site, result1, citylist, sitelist, listradio, frame2

    data = fetch_data()

    win = tk.Tk()
    win.geometry("800x270")
    win.title("PM2.5 實時監測")

    city = tk.StringVar()
    site = tk.StringVar()
    result1 = tk.StringVar()
    citylist = []
    sitelist = []
    listradio = []

    for c1 in data["County"]:  
        if(c1 not in citylist):
            citylist.append(c1)

    count = 0
    for c1 in data["County"]:  
        if(c1 ==  citylist[0]):
            sitelist.append(data.iloc[count, 0])
        count += 1

    label1 = tk.Label(win, text="縣市：", pady=6, fg="blue", font=("新細明體", 12))
    label1.pack()
    frame1 = tk.Frame(win)
    frame1.pack()
    for i in range(0,3):
        for j in range(0,8):
            n = i * 8 + j
            if(n < len(citylist)):
                city1 = citylist[n]
                rbtem = tk.Radiobutton(frame1, fg="black", text=city1, variable=city, value=city1, command=rbCity)
                rbtem.grid(row=i, column=j)
                if(n==0):
                    rbtem.select()

    label2 = tk.Label(win, text="測站：", pady=6, fg="blue", font=("新細明體", 12))
    label2.pack()
    frame2 = tk.Frame(win)
    frame2.pack()
    sitemake()

    btnDown = tk.Button(win, text="更新資料", font=("新細明體", 12), fg="blue", command=clickRefresh)
    btnDown.pack(pady=6)
    lblResult1 = tk.Label(win, textvariable=result1, fg="red", font=("新細明體", 16))
    lblResult1.pack(pady=6)
    rbSite()

    win.mainloop()


if __name__ == "__main__":
    main()
