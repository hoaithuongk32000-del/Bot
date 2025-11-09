# -*- coding: utf-8 -*-
import os
import requests
import sys
import platform # <<< ĐÃ THÊM DÒNG NÀY ĐỂ KHẮC PHỤC LỖI
import time

# Tăng giới hạn đệ quy
sys.setrecursionlimit(2000) 

# --- THAY THẾ GIÁ TRỊ NÀY BẰNG API KEY CỦA BẠN SAU KHI ĐĂNG KÝ ZALO AI ---
ZALO_API_KEY = "1ALMB6yk6sSnQIlPL5KxnSrc06lAJyFK" 
# --- LƯU Ý: Đừng để Key này bị lộ ra ngoài ---

# --- CẤU HÌNH API VÀ GIỌNG NÓI (CHÍNH THỨC) ---
API_ENDPOINT = "https://api.zalo.ai/v1/tts/synthesize"

# Giọng nói được công khai bởi Zalo AI (6 giọng chính)
# Tên hiển thị do tôi tự đặt, mã code là mã Zalo AI.
VOICES = {
    # 2 Giọng Nữ
    'G1': {'code': 'female_hochiminh_chitien', 'name': 'Nữ (G1) - Chí Tiến (HCM)', 'use': 'Phổ thông, Sách nói.'},
    'G2': {'code': 'female_hanoi_thutrang', 'name': 'Nữ (G2) - Thu Trang (HN)', 'use': 'Chuẩn Hà Nội, Truyền thông.'},
    # 2 Giọng Nam
    'B1': {'code': 'male_hochiminh_minhhoang', 'name': 'Nam (B1) - Minh Hoàng (HCM)', 'use': 'Phổ thông, Tường thuật.'},
    'B2': {'code': 'male_hanoi_manhthang', 'name': 'Nam (B2) - Mạnh Thắng (HN)', 'use': 'Chuẩn Hà Nội, Podcast.'},
    # Giọng khác
    'M1': {'code': 'male_hochiminh_truongnghia', 'name': 'Nam (M1) - Trường Nghĩa (Trung)', 'use': 'Giọng miền Trung (Huế/Đà Nẵng).'},
    'M2': {'code': 'female_hochiminh_thuha', 'name': 'Nữ (M2) - Thu Hà (Trung)', 'use': 'Giọng miền Trung (Huế/Đà Nẵng).'},
}

def display_menu(current_alias):
    """Hiển thị menu lựa chọn Giọng nói Tiếng Việt và hướng dẫn."""
    current_voice = VOICES.get(current_alias, VOICES['G1'])
    
    print("\n" + "=" * 75)
    print("CHỌN GIỌNG NÓI TIẾNG VIỆT (ZALO AI CHÍNH THỨC)")
    print(f"Giọng nói hiện tại: {current_voice['name']}")
    print("=" * 75)
    
    print(f"{'Mã lệnh':<10} | {'Tên Giọng & Giới tính':<30} | {'Mục đích'}")
    print("-" * 10 + " + " + "-" * 30 + " + " + "-" * 30)
    
    for alias, voice_info in VOICES.items():
        print(f"{'set ' + alias:<10} | {voice_info['name']:<30} | {voice_info['use']}")
    
    print("-" * 75)
    print("HƯỚNG DẪN NHẬP VĂN BẢN (CHẾ ĐỘ HYBRID):")
    print("   1. Nhập văn bản đơn giản: Gõ nội dung và nhấn Enter.")
    print("   2. Nhập văn bản đa dòng: Gõ **APL** để kích hoạt, sau đó nhập nội dung, và gõ **APL** để kết thúc.")
    print("   3. Nhập 'quit' để thoát. (Cần API Key hợp lệ và kết nối Internet)")
    print("-" * 75)

def generate_tts_zalo(text, voice_code, output_filename):
    """
    Sử dụng API Zalo AI chính thức để tạo file âm thanh.
    """
    if ZALO_API_KEY == "YOUR_ZALO_API_KEY":
        print("❌ LỖI: Vui lòng thay thế 'YOUR_ZALO_API_KEY' bằng API Key thực tế của bạn.")
        return False
    
    headers = {
        # Zalo AI sử dụng api key trong header 'apikey'
        'apikey': ZALO_API_KEY, 
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    
    data = {
        'input': text, # Zalo AI sử dụng tham số 'input' cho văn bản
        'voice': voice_code,
        'speed': '1.0',
    }

    try:
        # Bước 1: Gọi API để tổng hợp giọng nói
        response = requests.post(API_ENDPOINT, headers=headers, data=data, timeout=30)
        response.raise_for_status() 
        
        if response.status_code == 200:
            result = response.json()
            if result.get('error_code') == 0:
                audio_url = result.get('data', {}).get('url')
                if audio_url:
                    # Bước 2: Tải file audio từ URL
                    audio_response = requests.get(audio_url, timeout=30)
                    audio_response.raise_for_status()
                    with open(output_filename, 'wb') as f:
                        f.write(audio_response.content)
                    return True
                else:
                    print("❌ Lỗi: API không trả về URL file audio. Vui lòng kiểm tra văn bản nhập.")
                    return False
            else:
                # Bắt lỗi từ Zalo API (Ví dụ: hết hạn mức, Key sai)
                print(f"❌ Lỗi API: {result.get('error_message', 'Lỗi không xác định')} - Mã lỗi: {result.get('error_code')}")
                return False
        else:
            print(f"❌ Lỗi HTTP không mong muốn: {response.status_code} - {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"❌ [LỖI KẾT NỐI] Không thể kết nối đến Zalo AI. Vui lòng kiểm tra kết nối Internet và API Key: {e}")
        return False
    except Exception as e:
        print(f"\n[LỖI] Đã xảy ra sự cố không mong muốn: {e}")
        return False

def main():
    """
    Hàm chính sử dụng Zalo AI TTS với lựa chọn giọng và hỗ trợ nhập đa dòng (Hybrid).
    """
    
    output_filename = "output_zalo.mp3"
    current_alias = 'G1' 
    
    display_menu(current_alias)

    while True:
        try:
            current_voice = VOICES[current_alias]
            current_voice_name = current_voice['name']
            text_to_speak = ""
            
            # --- 1. Nhận input ban đầu (Lệnh hoặc Văn bản) ---
            print("\n" + "=" * 75)
            main_input = input(f"[{current_voice_name}] Nhập lệnh, APL, hoặc văn bản: ")
            main_input_upper = main_input.upper().strip()

            if main_input_upper == 'QUIT':
                break
            
            # --- 2. Xử lý lệnh SET ---
            if main_input_upper.startswith("SET "):
                parts = main_input.split()
                if len(parts) == 2 and parts[1].upper() in VOICES:
                    new_alias = parts[1].upper()
                    if new_alias in VOICES:
                        current_alias = new_alias
                        print(f"\n✅ Đã chuyển giọng nói sang: {VOICES[current_alias]['name']}")
                        display_menu(current_alias)
                    else:
                         print(f"❌ Lệnh SET không hợp lệ. Vui lòng thử lại (set G1/G2/B1/B2/M1/M2).")
                else:
                    print("❌ Lệnh SET không hợp lệ.")
                continue

            # --- 3. Xử lý APL (Kích hoạt chế độ Đa dòng) ---
            elif main_input_upper == 'APL':
                print("Đã kích hoạt chế độ đa dòng. Gõ APL ở dòng mới để kết thúc:")
                lines = []
                while True:
                    line = input("> ")
                    if line.upper().strip() == 'APL':
                        break
                    lines.append(line)
                
                text_to_speak = "\n".join(lines).strip()

            # --- 4. Xử lý Văn bản Đơn giản (Single-line Default) ---
            else:
                text_to_speak = main_input.strip()

            if not text_to_speak:
                print("Văn bản trống sau khi nhập. Vui lòng thử lại.")
                continue

            # --- 5. Tạo TTS ---
            print(f"\nĐang xử lý văn bản và lưu vào tệp '{output_filename}'...")
            
            success = generate_tts_zalo(text_to_speak, current_voice['code'], output_filename)
            
            if success:
                file_path = os.path.join(os.getcwd(), output_filename)
                print(f"✅ Thành công! Âm thanh đã được lưu tại: {file_path}")
                # Đoạn code kiểm tra và in hướng dẫn cho Termux đã được sửa lỗi import.
                if platform.system() == "Linux":
                    print("\nĐể nghe tệp MP3 trên Termux, bạn có thể chạy lệnh sau:")
                    print(f"   termux-media-player play {output_filename}")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\n[LỖI] Đã xảy ra sự cố không mong muốn: {e}")

    print("\nCảm ơn bạn đã sử dụng chương trình. Tạm biệt!")

if __name__ == "__main__":
    main()
