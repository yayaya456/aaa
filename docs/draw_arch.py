import matplotlib.pyplot as plt
import matplotlib.patches as patches

# 設定中文字體（Windows 預設微軟正黑體）
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(11, 5.5), dpi=200)
ax.set_xlim(0, 11)
ax.set_ylim(0, 5.5)
ax.axis('off')

def draw_box(x, y, w, h, title, desc, color):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                                  linewidth=2, edgecolor='#2c3e50', facecolor=color)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h*0.68, title, fontsize=11, fontweight='bold', ha='center', va='center', color='#1a252f')
    ax.text(x + w/2, y + h*0.30, desc, fontsize=9, ha='center', va='center', color='#34495e')

# 繪製節點方塊
draw_box(0.4, 2.2, 2.2, 1.5, "ESP32 感測與致動節點", "HC-SR04 超音波感測\nMH-FMD 蜂鳴器警報", "#d6eaf8")
draw_box(3.3, 2.2, 1.8, 1.5, "Wi-Fi AP / 手機熱點", "2.4GHz 無線區域網路\nDHCP 動態配發 IP", "#fcf3cf")
draw_box(5.8, 2.2, 2.1, 1.5, "MQTT Broker 伺服器", "mqtt.clearsky.idv.tw\nTCP Port: 1883 (QoS 1)", "#d5f5e3")
draw_box(8.6, 3.2, 2.0, 1.4, "Node-RED 儀表板", "Port 1880 /ui 網頁\n即時距離圖表與遠端靜音", "#fadbd8")
draw_box(8.6, 1.1, 2.0, 1.4, "PC Python 監控端", "uv 虛擬環境執行\nCSV 落地紀錄與遞迴統計", "#ebdef0")

# 繪製連線箭頭
arrow_style = dict(arrowstyle="->,head_width=0.3,head_length=0.3", lw=2, color="#2c3e50")
ax.annotate("", xy=(3.15, 2.95), xytext=(2.75, 2.95), arrowprops=arrow_style)
ax.annotate("", xy=(5.65, 2.95), xytext=(5.25, 2.95), arrowprops=arrow_style)
ax.annotate("", xy=(8.45, 3.9), xytext=(8.05, 3.2), arrowprops=arrow_style)
ax.annotate("", xy=(8.45, 1.8), xytext=(8.05, 2.7), arrowprops=arrow_style)

# 雙向控制虛線箭頭
ctrl_style = dict(arrowstyle="->,head_width=0.25,head_length=0.25", lw=1.5, ls="--", color="#c0392b")
ax.annotate("Publish: cmd (遠端靜音)", xy=(7.6, 3.85), xytext=(8.45, 4.35),
            fontsize=8, color="#c0392b", fontweight='bold', ha='right')
ax.annotate("", xy=(7.95, 3.55), xytext=(8.45, 4.15), arrowprops=ctrl_style)

# 底部規定圖號與圖說
ax.text(5.5, 0.3, "圖 4-1 宿舍共用冰箱防盜監測系統與網路架構圖", fontsize=12, fontweight='bold', ha='center', color='#1a252f')

plt.tight_layout()
plt.savefig("docs/architecture.png", dpi=200)
print("已成功生成 docs/architecture.png！")
