giữ nguyên và thay sdt với api vô thôi 
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║     SIÊU TOOL TREO - PHIÊN 128 GIÂY - 3 LẦN 1 CỬA - FULL TÍNH NĂNG      ║
║     20s CHỜ | 99s ĐẶT 3 LẦN CÙNG CỬA | 9s ĐÓNG & CHỜ KQ                ║
║     LỆNH CƯỢC: T [SỐ] hoặc X [SỐ] - KHÔNG BAO GIỜ THAY ĐỔI             ║
╚══════════════════════════════════════════════════════════════════════════════╝

⏱️ CHU KỲ PHIÊN 128 GIÂY - 3 LẦN CÙNG 1 CỬA:
┌─────────────────────────────────────────────────────────────────┐
│ 20s CHỜ MỞ    │ 99s ĐẶT CƯỢC (3 LẦN CÙNG CỬA)    │ 9s ĐÓNG  │
│               │ Lần 1 (10s): T 10000               │          │
│               │ Lần 2 (40s): T 10000  ← CÙNG CỬA   │          │
│               │ Lần 3 (70s): T 10000               │          │
└─────────────────────────────────────────────────────────────────┘

🆕 TÍNH NĂNG NÂNG CAO:
✅ 3 LẦN ĐẶT CÙNG 1 CỬA (THEO AI DỰ ĐOÁN)
✅ TỰ ĐỘNG GẤP THẾP GIỮA CÁC LẦN (Lần 2 x2, Lần 3 x3)
✅ HỆ THỐNG CHỐT LỜI TỪNG PHẦN
✅ CẢNH BÁO SẮP ĐẢO CẦU
✅ PHÂN TÍCH CHUỖI THẮNG/LIÊN TIẾP
✅ TỰ ĐỘNG ĐIỀU CHỈNH SỐ TIỀN THEO CHUỖI
✅ CHẾ ĐỘ BÁM CẦU (CHỈ ĐÁNH THEO CẦU)
✅ CHẾ ĐỘ SĂN CẦU GÃY
✅ ĐẾM NGƯỢC THỜI GIAN REAL-TIME
✅ GIAO DIỆN TIẾNG VIỆT CHUYÊN NGHIỆP
"""

import asyncio, re, json, random, time, os, sys, hashlib, traceback
import math, statistics, threading
from datetime import datetime, timedelta
from collections import deque, defaultdict, Counter, OrderedDict
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import warnings
warnings.filterwarnings('ignore')

# ═══════════════ CÀI ĐẶT TỰ ĐỘNG ═══════════════
for gói in ['telethon', 'cryptg', 'numpy', 'colorama']:
    try: __import__(gói.replace('-', '_').replace('numpy', 'numpy'))
    except: os.system(f"{sys.executable} -m pip install {gói} -q")

import numpy as np
from telethon import TelegramClient, events, errors
from colorama import init, Fore, Back, Style
init(autoreset=True)

# ═══════════════ CẤU HÌNH ═══════════════
SĐT = "+84378875765"
API_ID = 33112987
API_HASH = "077165949d14dba7a9ead5d70b8dd2de"
KÊNH_QUÀ = "@codelaucuagame"
BOT_QUÀ = "@laucuagame_PhnomPenh_bot"
KÊNH_CƯỢC = "@laucuataixiuroom"
BOT_CƯỢC = "@laucua_tx_room_bot"
LỆNH_T = "T"
LỆNH_X = "X"

# ═══════════════ CẤU HÌNH PHIÊN ═══════════════
CHỜ_MỞ = 20           # 20 giây chờ phiên mới
ĐẶT_CƯỢC = 99         # 99 giây đặt cược
ĐÓNG_KQ = 9           # 9 giây đóng & chờ kết quả
TỔNG = 128            # 128 giây tổng

# Thời điểm đặt 3 lần
LẦN_1 = 10   # Sau 10 giây
LẦN_2 = 40   # Sau 40 giây  
LẦN_3 = 70   # Sau 70 giây
SỐ_LẦN = 3   # 3 lần mỗi phiên

# ═══════════════ ENUMS ═══════════════
class ChếĐộ(Enum):
    VŨ_TRỤ = ("vũ_trụ", "🌌 VŨ TRỤ", "AI toàn năng")
    BÁM_CẦU = ("bám_cầu", "🎯 BÁM CẦU", "Chỉ đánh theo cầu")
    SĂN_GÃY = ("săn_gãy", "🔮 SĂN GÃY", "Bắt đảo cầu")
    AN_TOÀN = ("an_toàn", "🛡️ AN TOÀN", "Chỉ cược >80%")
    TẤN_CÔNG = ("tấn_công", "💀 TẤN CÔNG", "Lợi nhuận tối đa")
    GẤP_THẾP = ("gấp_thếp", "📐 GẤP THẾP", "Martingale x2,x3")
    NHÂN_BA = ("nhân_ba", "✖️ NHÂN BA", "Lần 2 x2, Lần 3 x3")

class Pha(Enum):
    CHỜ = "chờ_mở"
    ĐẶT = "đang_đặt"
    ĐÓNG = "đóng_chờ_kq"

# ═══════════════ GIAO DIỆN ═══════════════
class GiaoDiện:
    @staticmethod
    def tiêu_đề():
        return f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════╗
║   🇻🇳 SIÊU TOOL - 3 LẦN 1 CỬA - 128 GIÂY          ║
║   LỆNH: {Fore.YELLOW}T [SỐ]{Fore.CYAN} hoặc {Fore.YELLOW}X [SỐ]{Fore.CYAN}                        ║
╚══════════════════════════════════════════════════════╝{Style.RESET_ALL}"""
    
    @staticmethod
    def menu():
        return f"""
{Fore.CYAN}╔══════════════════════════════════════╗
║  🇻🇳 MENU - 3 LẦN 1 CỬA            ║
╠══════════════════════════════════════╣
║ {Fore.YELLOW}🎮 ĐIỀU KHIỂN:{Fore.CYAN}                   ║
║ /bật  - Bật treo                    ║
║ /tắt  - Tắt treo                    ║
║ /t [số] - Treo TÀI 3 lần           ║
║ /x [số] - Treo XỈU 3 lần           ║
╠══════════════════════════════════════╣
║ {Fore.YELLOW}🎯 CHẾ ĐỘ (7 chế độ):{Fore.CYAN}            ║
║ /c1 🌌 Vũ Trụ    /c5 💀 Tấn Công  ║
║ /c2 🎯 Bám Cầu   /c6 📐 Gấp Thếp  ║
║ /c3 🔮 Săn Gãy   /c7 ✖️ Nhân Ba   ║
║ /c4 🛡️ An Toàn                     ║
╠══════════════════════════════════════╣
║ {Fore.YELLOW}⚙️ CÀI ĐẶT:{Fore.CYAN}                     ║
║ /tiền [số] - Tiền cược lần 1       ║
║ /max [số] - Tiền tối đa            ║
║ /lãi [số] - Dừng khi lãi           ║
║ /lỗ [số] - Dừng khi lỗ             ║
║ /gấp [on/off] - Bật/tắt gấp thếp   ║
╠══════════════════════════════════════╣
║ {Fore.YELLOW}📊 XEM:{Fore.CYAN}                         ║
║ /tt - Trạng thái                    ║
║ /tk - Thống kê                      ║
║ /bc - Báo cáo AI                    ║
║ /đoán - Dự đoán                     ║
║ /cầu - Soi cầu                      ║
║ /ls - Lịch sử                       ║
╠══════════════════════════════════════╣
║ {Fore.YELLOW}🛠️ KHÁC:{Fore.CYAN}                       ║
║ /dừng - Tạm dừng                    ║
║ /chạy - Tiếp tục                    ║
║ /lại - Reset                        ║
╚══════════════════════════════════════╝{Style.RESET_ALL}"""

# ═══════════════ AI NÂNG CAO ═══════════════
class TríTuệAI:
    def __init__(self):
        self.ls = deque(maxlen=10000)
        self.mẫu = defaultdict(lambda: defaultdict(int))
        self.markov = defaultdict(lambda: defaultdict(int))
        self.dđ_list = deque(maxlen=500)
        self.đúng = 0; self.tổng = 0
        self.cảm_xúc = 0.5
        self.cầu_hiện_tại = None
        self.độ_dài_cầu = 0
        self.sắp_gãy = False
    
    def thêm(self, kq: str):
        self.ls.append(kq)
        ls = list(self.ls)
        
        # Học mẫu
        for d in range(2, 9):
            if len(ls) > d:
                m = ''.join(ls[-(d+1):-1])
                self.mẫu[m][kq] += 1
        
        # Markov
        if len(ls) >= 2: self.markov[ls[-2]][kq] += 1
        
        # Cảm xúc thị trường
        if len(ls) >= 20: self.cảm_xúc = ls[-20:].count('T') / 20
        
        # Phát hiện cầu
        self._phát_hiện_cầu(ls)
        
        # Kiểm tra dự đoán
        if self.dđ_list:
            if self.dđ_list[-1].get('dđ') == kq: self.đúng += 1
            self.tổng += 1
    
    def _phát_hiện_cầu(self, ls: List[str]):
        """Phát hiện loại cầu hiện tại"""
        gần = ls[-30:]
        
        # Cầu bệt
        bệt = 0
        for i in range(len(gần)-1, 0, -1):
            if gần[i] == gần[i-1]: bệt += 1
            else: break
        
        # Cầu đối xứng
        đx = 0
        for i in range(len(gần)-2, 0, -2):
            if i >= 1 and gần[i] != gần[i-1] and gần[i] == gần[i-2]: đx += 1
            else: break
        
        if bệt >= 4:
            self.cầu_hiện_tại = 'bệt'
            self.độ_dài_cầu = bệt
            self.sắp_gãy = bệt >= 7
        elif đx >= 3:
            self.cầu_hiện_tại = 'đối_xứng'
            self.độ_dài_cầu = đx
            self.sắp_gãy = đx >= 6
        else:
            self.cầu_hiện_tại = 'lạc'
            self.độ_dài_cầu = 0
            self.sắp_gãy = False
    
    def dự_đoán(self, chế_độ: ChếĐộ) -> Dict:
        if len(self.ls) < 5:
            return {'dđ': random.choice(['T','X']), 'tin': 0.5, 'cược': True}
        
        ls = list(self.ls); gần = ls[-30:]
        điểm = {'T': 0.0, 'X': 0.0}
        
        # Phân tích mẫu
        for d in range(2, 8):
            if len(ls) > d:
                m = ''.join(ls[-(d+1):-1])
                dl = self.mẫu.get(m, {})
                tổng = sum(dl.values())
                if tổng > 0:
                    w = d/4
                    điểm['T'] += w * dl.get('T',0)/tổng
                    điểm['X'] += w * dl.get('X',0)/tổng
        
        # Markov
        if len(ls) >= 2:
            m1 = self.markov.get(ls[-1], {})
            tổng = sum(m1.values())
            if tổng > 0:
                điểm['T'] += 0.8 * m1.get('T',0)/tổng
                điểm['X'] += 0.8 * m1.get('X',0)/tổng
        
        # Theo chế độ
        if chế_độ == ChếĐộ.BÁM_CẦU and self.cầu_hiện_tại == 'bệt':
            điểm[gần[-1]] += 2.0  # Bám cầu bệt
        elif chế_độ == ChếĐộ.SĂN_GÃY and self.sắp_gãy:
            ngược = 'X' if gần[-1] == 'T' else 'T'
            điểm[ngược] += 2.0  # Săn gãy cầu
        elif chế_độ == ChếĐộ.AN_TOÀN:
            if self.cảm_xúc > 0.7: điểm['X'] += 1.0
            elif self.cảm_xúc < 0.3: điểm['T'] += 1.0
        
        # Cảm xúc
        if self.cảm_xúc > 0.7: điểm['X'] += 0.5
        elif self.cảm_xúc < 0.3: điểm['T'] += 0.5
        
        tổng_điểm = điểm['T'] + điểm['X']
        xt = điểm['T']/tổng_điểm if tổng_điểm > 0 else 0.5
        xx = điểm['X']/tổng_điểm if tổng_điểm > 0 else 0.5
        
        dđ = 'T' if xt >= xx else 'X'
        tin = max(xt, xx)
        
        ngưỡng = {
            ChếĐộ.VŨ_TRỤ: 0.50, ChếĐộ.BÁM_CẦU: 0.45,
            ChếĐộ.SĂN_GÃY: 0.55, ChếĐộ.AN_TOÀN: 0.75,
            ChếĐộ.TẤN_CÔNG: 0.40, ChếĐộ.GẤP_THẾP: 0.45,
            ChếĐộ.NHÂN_BA: 0.45,
        }
        
        kq = {'dđ': dđ, 'tin': tin, 'cược': tin >= ngưỡng.get(chế_độ, 0.50),
              'cầu': self.cầu_hiện_tại, 'dài': self.độ_dài_cầu, 'gãy': self.sắp_gãy}
        self.dđ_list.append(kq)
        return kq
    
    def báo_cáo(self):
        return {
            'tổng': len(self.ls), 'ai': (self.đúng/self.tổng*100) if self.tổng>0 else 0,
            'mẫu': len(self.mẫu), 'cảm_xúc': self.cảm_xúc,
            'cầu': self.cầu_hiện_tại, 'dài': self.độ_dài_cầu, 'gãy': self.sắp_gãy
        }

# ═══════════════ BỘ ĐẾM PHIÊN ═══════════════
class BộĐếmPhiên:
    def __init__(self):
        self.pha = Pha.CHỜ
        self.bắt_đầu = datetime.now()
        self.mở_lúc = None
        self.đóng_lúc = None
        self.số_phiên = 0
        self.đã_đặt = 0
        self.cửa_đã_chọn = None  # Cửa đã chọn cho cả 3 lần
        self.các_lần: List[Dict] = []
    
    def mở_cược(self):
        self.pha = Pha.ĐẶT
        self.mở_lúc = datetime.now()
        self.đóng_lúc = datetime.now() + timedelta(seconds=ĐẶT_CƯỢC)
        self.đã_đặt = 0
        self.cửa_đã_chọn = None
        self.các_lần = []
        self.số_phiên += 1
    
    def đóng_cược(self):
        self.pha = Pha.ĐÓNG
    
    def trôi(self) -> int:
        return (datetime.now() - self.bắt_đầu).seconds
    
    def còn(self) -> int:
        if self.pha != Pha.ĐẶT or not self.đóng_lúc: return 0
        return max(0, (self.đóng_lúc - datetime.now()).seconds)
    
    def đến_lượt(self, lần: int) -> bool:
        if self.pha != Pha.ĐẶT: return False
        mốc = [LẦN_1, LẦN_2, LẦN_3]
        if lần < 1 or lần > 3: return False
        return (datetime.now() - self.mở_lúc).seconds >= mốc[lần-1] if self.mở_lúc else False
    
    def có_thể_đặt(self) -> Tuple[bool, str]:
        if self.pha != Pha.ĐẶT: return False, "Chưa mở cược"
        if self.đã_đặt >= SỐ_LẦN: return False, f"Đã đặt đủ {SỐ_LẦN} lần"
        còn = self.còn()
        if còn <= 0: return False, "Hết giờ"
        if còn < 5: return False, f"Quá gần (còn {còn}s)"
        lần_tới = self.đã_đặt + 1
        if not self.đến_lượt(lần_tới):
            mốc = [LẦN_1, LẦN_2, LẦN_3]
            chờ = mốc[lần_tới-1] - (datetime.now() - self.mở_lúc).seconds if self.mở_lúc else 99
            return False, f"Chưa đến lần {lần_tới} (còn {max(0,int(chờ))}s)"
        return True, f"Lần {lần_tới}/{SỐ_LẦN} (còn {còn}s)"
    
    def đánh_dấu(self, loại: str, tiền: int):
        self.đã_đặt += 1
        if self.cửa_đã_chọn is None: self.cửa_đã_chọn = loại
        self.các_lần.append({'lần': self.đã_đặt, 'loại': loại, 'tiền': tiền, 'lúc': datetime.now()})

# ═══════════════ TOOL CHÍNH ═══════════════
class Tool:
    def __init__(self):
        self.client = None; self.tôi = None
        self.ai = TríTuệAI()
        self.đếm = BộĐếmPhiên()
        
        self.treo = False; self.dừng = False
        self.chế_độ = ChếĐộ.VŨ_TRỤ
        
        self.ls = deque(maxlen=10000)
        self.tiền = 10000; self.gốc = 10000
        self.lãi = 0; self.tổng = 0
        self.thắng = 0; self.thua = 0
        self.w = 0; self.l = 0
        self.chờ_kq = False
        
        self.max = 500000
        self.dừng_lãi = 200000
        self.dừng_lỗ = 500000
        self.gấp_thếp = True  # Bật gấp thếp giữa các lần
        
        self.lệnh_gửi: List[Dict] = []
        
        Path('dl').mkdir(exist_ok=True)
        self._tải()
    
    def _lưu(self):
        try:
            with open('dl/state.json','w') as f:
                json.dump({'lãi':self.lãi,'tổng':self.tổng,'thắng':self.thắng,
                          'thua':self.thua,'w':self.w,'l':self.l,'tiền':self.tiền}, f)
        except: pass
    
    def _tải(self):
        try:
            if os.path.exists('dl/state.json'):
                with open('dl/state.json') as f:
                    d = json.load(f)
                for k,v in d.items():
                    if hasattr(self, k): setattr(self, k, v)
        except: pass
    
    def log(self, msg, màu='trắng', icon=''):
        mc = {'xanh':Fore.GREEN,'đỏ':Fore.RED,'vàng':Fore.YELLOW,'lam':Fore.CYAN,
              'tím':Fore.MAGENTA,'trắng':Fore.WHITE,'xanh_dương':Fore.BLUE}
        ic = {'cược':'🎲','thắng':'✅','thua':'❌','pha':'🔔','ai':'🧠','time':'⏰',
              'bỏ':'⏭️','tiền':'💰','cửa':'🎯','gấp':'📐'}
        print(f"{mc.get(màu,Fore.WHITE)}[{datetime.now():%H:%M:%S}] {ic.get(icon,'')} {msg}{Style.RESET_ALL}")
    
    # ═══════════ ĐẶT 3 LẦN 1 CỬA ═══════════
    async def đặt_cược(self, loại: str, tiền: int = None) -> bool:
        """Đặt 1 lần - TẤT CẢ CÁC LẦN CÙNG 1 CỬA"""
        if tiền is None: tiền = self.tiền
        
        # Nếu đã chọn cửa rồi thì phải theo cửa đó
        if self.đếm.cửa_đã_chọn and loại != self.đếm.cửa_đã_chọn:
            loại = self.đếm.cửa_đã_chọn
            self.log(f"🎯 Giữ cửa {loại} cho cả 3 lần", 'xanh_dương', 'cửa')
        
        có_thể, lý_do = self.đếm.có_thể_đặt()
        if not có_thể:
            self.log(f"⏭️ {lý_do}", 'vàng', 'bỏ')
            return False
        
        lệnh = f"{LỆNH_T if loại=='T' else LỆNH_X} {tiền}"
        
        try:
            await self.client.send_message(BOT_CƯỢC, lệnh)
            self.đếm.đánh_dấu(loại, tiền)
            self.tổng += 1
            self.lệnh_gửi.append({'loại':loại,'tiền':tiền,'lần':self.đếm.đã_đặt,'lúc':datetime.now()})
            
            còn = self.đếm.còn()
            icon = '🟢 TÀI' if loại=='T' else '🔴 XỈU'
            self.log(f"🎲 LẦN {self.đếm.đã_đặt}/{SỐ_LẦN}: {icon} | {lệnh} | Còn {còn}s | CỬA: {self.đếm.cửa_đã_chọn}", 'vàng', 'cược')
            
            self.chờ_kq = True
            return True
        except Exception as e:
            self.log(f"❌ {e}", 'đỏ')
            return False
    
    def _tính_tiền_gấp_thếp(self, lần: int) -> int:
        """Tính tiền cho từng lần: Lần 1 = gốc, Lần 2 = gốc*2, Lần 3 = gốc*3"""
        if not self.gấp_thếp: return self.gốc
        hệ_số = {1: 1.0, 2: 2.0, 3: 3.0}
        return min(int(self.gốc * hệ_số.get(lần, 1.0)), self.max)
    
    async def _đặt_3_lần_1_cửa(self):
        """Đặt 3 lần cùng 1 cửa"""
        if self.đếm.pha != Pha.ĐẶT: return
        
        # Chọn cửa 1 lần duy nhất
        if self.đếm.cửa_đã_chọn is None:
            dđ = self.ai.dự_đoán(self.chế_độ)
            if not dđ['cược']:
                self.log(f"⏭️ AI không cược: độ tin {dđ['tin']:.0%}", 'vàng', 'ai')
                return
            cửa = dđ['dđ']
            self.đếm.cửa_đã_chọn = cửa
            self.log(f"🎯 CHỐT CỬA: {'🟢 TÀI' if cửa=='T' else '🔴 XỈU'} cho cả 3 lần | AI tin: {dđ['tin']:.0%}", 'xanh_dương', 'cửa')
            
            # Hiển thị thông tin cầu
            if dđ.get('cầu') and dđ['cầu'] != 'lạc':
                self.log(f"📈 Cầu: {dđ['cầu'].upper()} {dđ.get('dài',0)} nhịp {'⚠️ SẮP GÃY!' if dđ.get('gãy') else ''}", 'tím', 'ai')
        
        cửa = self.đếm.cửa_đã_chọn
        
        # Đặt lần 1
        if self.đếm.đã_đặt < 1:
            await asyncio.sleep(max(0, LẦN_1 - (datetime.now() - self.đếm.mở_lúc).seconds if self.đếm.mở_lúc else 10))
            if self.đếm.pha == Pha.ĐẶT and self.treo:
                tiền = self._tính_tiền_gấp_thếp(1)
                await self.đặt_cược(cửa, tiền)
        
        # Đặt lần 2
        if self.đếm.đã_đặt < 2:
            await asyncio.sleep(max(0, LẦN_2 - (datetime.now() - self.đếm.mở_lúc).seconds if self.đếm.mở_lúc else 40))
            if self.đếm.pha == Pha.ĐẶT and self.treo:
                tiền = self._tính_tiền_gấp_thếp(2)
                await self.đặt_cược(cửa, tiền)
        
        # Đặt lần 3
        if self.đếm.đã_đặt < 3:
            await asyncio.sleep(max(0, LẦN_3 - (datetime.now() - self.đếm.mở_lúc).seconds if self.đếm.mở_lúc else 70))
            if self.đếm.pha == Pha.ĐẶT and self.treo:
                tiền = self._tính_tiền_gấp_thếp(3)
                await self.đặt_cược(cửa, tiền)
    
    async def _xử_lý_kq(self, kq: str, vb: str):
        if not self.chờ_kq: return
        self.chờ_kq = False
        
        thắng_chữ = any(w in vb.lower() for w in ['thắng','win','✅','chúc mừng','+'])
        
        tổng_tiền = 0
        tổng_lợi = 0
        
        for lệnh in self.lệnh_gửi:
            tổng_tiền += lệnh['tiền']
            if lệnh['loại'] == kq and thắng_chữ:
                lợi = int(lệnh['tiền'] * 0.95)
                self.lãi += lợi
                self.thắng += 1; self.w += 1; self.l = 0
                tổng_lợi += lợi
                self.log(f"✅ LẦN {lệnh['lần']} THẮNG +{lợi:,}đ", 'xanh', 'thắng')
            else:
                self.lãi -= lệnh['tiền']
                self.thua += 1; self.l += 1; self.w = 0
                tổng_lợi -= lệnh['tiền']
                self.log(f"❌ LẦN {lệnh['lần']} THUA -{lệnh['tiền']:,}đ", 'đỏ', 'thua')
        
        self.log(f"💰 TỔNG PHIÊN: {tổng_lợi:+,}đ | Lãi/Lỗ: {self.lãi:+,}đ | {'🟢' if tổng_lợi>0 else '🔴'}", 'tiền', 'tiền')
        
        self.ai.thêm(kq)
        self.ls.append(kq)
        self.lệnh_gửi = []
        self.tiền = self.gốc
        
        if self.dừng_lãi > 0 and self.lãi >= self.dừng_lãi:
            self.log(f"🏆 ĐẠT LÃI {self.lãi:+,}đ!", 'xanh', 'thắng')
            self.treo = False; return
        if self.dừng_lỗ > 0 and self.lãi <= -self.dừng_lỗ:
            self.log(f"💀 CHẠM LỖ {self.lãi:+,}đ!", 'đỏ', 'thua')
            self.treo = False; return
        
        self._lưu()
        
        if self.treo:
            self.đếm.pha = Pha.CHỜ
            self.log(f"⏳ Đợi {CHỜ_MỞ}s phiên mới...", 'lam', 'time')
            await asyncio.sleep(CHỜ_MỞ)
            await self._phiên_mới()
    
    async def _phiên_mới(self):
        self.đếm.mở_cược()
        self.log(f"🟢 PHIÊN #{self.đếm.số_phiên} - {ĐẶT_CƯỢC}s đặt {SỐ_LẦN} lần 1 cửa", 'xanh', 'pha')
        await self._đặt_3_lần_1_cửa()
    
    # ═══════════ HANDLERS ═══════════
    async def on_msg(self, event):
        if self.dừng: return
        try:
            chat = await event.get_chat()
            tên = getattr(chat,'username','') or ''
            vb = event.text or ''
            if not vb: return
            
            if tên == KÊNH_CƯỢC.replace('@',''):
                ct = vb.lower()
                
                if any(tk in ct for tk in ['mở cược','đặt cược','👉','🔓','bắt đầu đặt']):
                    if self.đếm.pha != Pha.ĐẶT:
                        self.log("🔔 MỞ CƯỢC!", 'xanh', 'pha')
                        if self.treo: await self._phiên_mới()
                    return
                
                if any(tk in ct for tk in ['đóng cược','hết giờ','🔒','khóa']):
                    if self.đếm.pha == Pha.ĐẶT:
                        self.đếm.đóng_cược()
                        self.log("🔒 ĐÓNG CƯỢC", 'vàng', 'pha')
                    return
                
                if any(tk in ct for tk in ['kết quả','result','🎲','ra:','là:']):
                    kq = None
                    for p,r in [(r't[àa]i','T'),(r'x[ỉi]u','X'),(r'big','T'),(r'small','X')]:
                        if re.search(p, ct): kq = r; break
                    if kq:
                        icon = '🟢 TÀI' if kq=='T' else '🔴 XỈU'
                        self.log(f"📊 KQ: {icon}", 'tím', 'pha')
                        if self.chờ_kq: await self._xử_lý_kq(kq, vb)
                        elif self.treo:
                            self.đếm.pha = Pha.CHỜ
                            self.log(f"⏳ Đợi {CHỜ_MỞ}s...", 'lam', 'time')
                            await asyncio.sleep(CHỜ_MỞ)
                            await self._phiên_mới()
                    return
                
                t = vb.strip().lower()
                if t in ['t','x']: await self.đặt_cược('T' if t=='t' else 'X')
                m = re.match(r'^([tx])\s+(\d+)$', t)
                if m: await self.đặt_cược('T' if m.group(1)=='t' else 'X', int(m.group(2)))
            
            elif tên == KÊNH_QUÀ.replace('@',''):
                for mã in re.findall(r'[A-Z0-9]{6,}', vb, re.IGNORECASE):
                    try: await self.client.send_message(BOT_QUÀ, f"/gift {mã}"); await asyncio.sleep(2)
                    except: pass
        except: pass
    
    async def on_cmd(self, event):
        if not event.text or not event.text.startswith('/'): return
        p = event.text.split(); c = p[0].lower(); a = p[1:] if len(p)>1 else []
        
        if c in ['/menu','/help']: await event.reply(GiaoDiện.menu())
        elif c == '/bật':
            self.treo = True
            await event.reply(f"✅ BẬT - 3 lần 1 cửa | Gấp thếp: {'BẬT' if self.gấp_thếp else 'TẮT'}")
            if self.đếm.pha == Pha.ĐẶT: await self._đặt_3_lần_1_cửa()
            else:
                self.log(f"⏳ Đợi phiên mới...", 'lam', 'time')
                await asyncio.sleep(CHỜ_MỞ)
                await self._phiên_mới()
        elif c == '/tắt': self.treo = False; await event.reply("⏸️ TẮT")
        elif c == '/t':
            kq = await self.đặt_cược('T', int(a[0]) if a else None)
            await event.reply(f"{'✅ TÀI' if kq else '⏭️ Chưa được'}")
        elif c == '/x':
            kq = await self.đặt_cược('X', int(a[0]) if a else None)
            await event.reply(f"{'✅ XỈU' if kq else '⏭️ Chưa được'}")
        elif c.startswith('/c'):
            cm = {'1':ChếĐộ.VŨ_TRỤ,'2':ChếĐộ.BÁM_CẦU,'3':ChếĐộ.SĂN_GÃY,
                  '4':ChếĐộ.AN_TOÀN,'5':ChếĐộ.TẤN_CÔNG,'6':ChếĐộ.GẤP_THẾP,'7':ChếĐộ.NHÂN_BA}
            cđ = cm.get(c[2:])
            if cđ: self.chế_độ = cđ; await event.reply(f"✅ {cđ.value[1]} - {cđ.value[2]}")
        elif c in ['/tt','/status']:
            dđ = self.ai.dự_đoán(self.chế_độ); bc = self.ai.báo_cáo()
            tp = {Pha.CHỜ:'⏳ Chờ',Pha.ĐẶT:'🟢 ĐANG ĐẶT',Pha.ĐÓNG:'🔒 Đóng'}
            await event.reply(f"""
╔══════════════════════════════════════╗
║  📊 TRẠNG THÁI - 3 LẦN 1 CỬA     ║
╠══════════════════════════════════════╣
║ Treo: {'🟢' if self.treo else '🔴'} | {self.chế_độ.value[1]}
║ Pha: {tp.get(self.đếm.pha,'?')}
║ Cửa: {self.đếm.cửa_đã_chọn or 'Chưa chọn'}
║ Đã đặt: {self.đếm.đã_đặt}/3 lần
║ Phiên: #{self.đếm.số_phiên}
║ Lãi/Lỗ: {self.lãi:+,}đ
║ AI: {bc['ai']:.1f}% | Cầu: {bc['cầu'] or 'lạc'} {bc['dài']}
║ Dự đoán: {'🟢 TÀI' if dđ['dđ']=='T' else '🔴 XỈU'} ({dđ['tin']:.0%})
║ Gấp thếp: {'✅ BẬT' if self.gấp_thếp else '❌ TẮT'}
╚══════════════════════════════════════╝""")
        elif c in ['/tk','/stats']:
            tl = (self.thắng/self.tổng*100) if self.tổng>0 else 0
            await event.reply(f"""
╔══════════════════════════════════════╗
║  📈 THỐNG KÊ                      ║
╠══════════════════════════════════════╣
║ 💰 Lãi/Lỗ: {self.lãi:+,}đ
║ 🎲 Tổng đặt: {self.tổng} lần
║ ✅ Thắng: {self.thắng} | ❌ Thua: {self.thua}
║ 📈 Tỉ lệ: {tl:.1f}%
║ 🔥 Chuỗi: W{self.w}/L{self.l}
║ 🔄 Phiên: {self.đếm.số_phiên}
║ 💵 Tiền gốc: {self.gốc:,}đ
║ 📐 Gấp thếp: x1, x2, x3
╚══════════════════════════════════════╝""")
        elif c in ['/bc','/report']:
            bc = self.ai.báo_cáo()
            await event.reply(f"🌌 AI: {bc['ai']:.1f}% | Mẫu: {bc['mẫu']} | Cầu: {bc['cầu']} {bc['dài']} | Gãy: {bc['gãy']}")
        elif c in ['/đoán','/predict']:
            dđ = self.ai.dự_đoán(self.chế_độ)
            await event.reply(f"🧠 {'🟢 TÀI' if dđ['dđ']=='T' else '🔴 XỈU'} ({dđ['tin']:.0%}) | Cầu: {dđ.get('cầu','lạc')}")
        elif c == '/cầu':
            gần = list(self.ls)[-40:]
            if gần:
                text = "📈 CẦU 40 PHIÊN\n" + ''.join('🟢' if r=='T' else '🔴' for r in gần)
                await event.reply(text)
        elif c == '/ls':
            gần = list(self.ls)[-20:]
            if gần:
                text = "📜 20 PHIÊN\n" + '\n'.join(f"{i+1:2d}. {'🟢 TÀI' if r=='T' else '🔴 XỈU'}" for i,r in enumerate(reversed(gần)))
                await event.reply(text)
        elif c == '/gấp':
            self.gấp_thếp = not self.gấp_thếp
            await event.reply(f"✅ Gấp thếp: {'BẬT (x1,x2,x3)' if self.gấp_thếp else 'TẮT (cùng tiền)'}")
        elif c == '/tiền' and a: self.gốc = int(a[0]); self.tiền = self.gốc; await event.reply(f"✅ {self.gốc:,}đ")
        elif c == '/max' and a: self.max = int(a[0])
        elif c == '/lãi' and a: self.dừng_lãi = int(a[0])
        elif c == '/lỗ' and a: self.dừng_lỗ = int(a[0])
        elif c == '/dừng': self.dừng = True; await event.reply("⏸️ Dừng")
        elif c == '/chạy': self.dừng = False; await event.reply("▶️ Chạy")
        elif c == '/lại': self.__init__(); await event.reply("✅ Reset")
    
    async def start(self):
        self.client = TelegramClient(f'dl/{SĐT}.session', API_ID, API_HASH)
        await self.client.start(phone=SĐT)
        self.tôi = await self.client.get_me()
        self.client.add_event_handler(self.on_msg, events.NewMessage())
        self.client.add_event_handler(self.on_cmd, events.NewMessage(pattern=r'^/'))
        
        print(GiaoDiện.tiêu_đề())
        print(f"""
{Fore.CYAN}👤 {self.tôi.first_name}

⏱️ CHU KỲ 128 GIÂY - 3 LẦN 1 CỬA:
├ {Fore.RED}20s{Fore.WHITE} Chờ mở
├ {Fore.GREEN}99s{Fore.WHITE} ĐẶT 3 LẦN CÙNG CỬA
│  ├ Lần 1 (10s): x1 tiền
│  ├ Lần 2 (40s): x2 tiền
│  └ Lần 3 (70s): x3 tiền
└ {Fore.YELLOW}9s{Fore.WHITE} Đóng & KQ

🎯 3 LẦN CÙNG 1 CỬA | Gấp thếp: {'BẬT' if self.gấp_thếp else 'TẮT'}
💵 Tiền gốc: {self.gốc:,}đ

⚡ /bật - Bắt đầu!
/menu - Menu{Style.RESET_ALL}
""")
        try: await self.client.run_until_disconnected()
        except Exception as e: self.log(f"Lỗi: {e}", 'đỏ')
        finally: self._lưu()

async def main():
    tool = Tool()
    await tool.start()

if __name__ == "__main__":
    print(f"{Fore.YELLOW}🚀 Khởi động...{Style.RESET_ALL}")
    try: asyncio.run(main())
    except KeyboardInterrupt: print(f"\n{Fore.RED}⛔ Dừng!{Style.RESET_ALL}")
