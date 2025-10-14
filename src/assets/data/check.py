import json
from pykakasi import kakasi

# --- PHẦN LOGIC TÁCH KANA ---
# Thuật toán tách kana đã được hoàn thiện để xử lý đúng tất cả các trường hợp.
def tokenize_kana(text: str) -> list[str]:
    """
    Tách một chuỗi hiragana/katakana thành các âm tiết theo quy tắc:
    - Ảo âm (きゃ, しょ, ...) được nhóm lại.
    - Âm ngắt (っ) được nhóm với âm tiết theo sau.
    - Các ký tự khác đứng riêng.
    """
    small_kana = "ゃゅょぁぃぅぇぉ"
    sokuon = "っッ"
    tokens = []
    i = 0
    while i < len(text):
        # Ưu tiên kiểm tra các âm tiết dài hơn trước
        
        # Trường hợp 1: Âm ngắt + Ảo âm (ví dụ: っしゃ trong いらっしゃい)
        if i + 2 < len(text) and text[i] in sokuon and text[i+2] in small_kana:
            tokens.append(text[i:i+3]) # vd: っしゃ
            i += 3
        # Trường hợp 2: Ảo âm hoặc Âm ngắt + Âm thường
        elif i + 1 < len(text):
            if text[i+1] in small_kana: # Ảo âm (youon)
                tokens.append(text[i:i+2]) # vd: きょ
                i += 2
            elif text[i] in sokuon: # Âm ngắt + Âm thường
                tokens.append(text[i:i+2]) # vd: った
                i += 2
            else: # Ký tự bình thường
                tokens.append(text[i])
                i += 1
        # Trường hợp 3: Ký tự cuối cùng hoặc ký tự bình thường
        else:
            tokens.append(text[i])
            i += 1
    return tokens

# --- PHẦN SCRIPT KIỂM TRA VÀ SỬA LỖI CHÍNH ---
def fix_and_validate_data(input_path: str, output_path: str):
    """
    Đọc file JSON, kiểm tra, sửa lỗi và lưu vào file mới.
    """
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file '{input_path}'.")
        return
    except json.JSONDecodeError:
        print(f"Lỗi: File '{input_path}' không phải là một file JSON hợp lệ.")
        return

    # Khởi tạo KAKASI
    kks = kakasi()
    kks.setMode("J", "H"); kks.setMode("K", "H")
    conv = kks.getConverter()
    
    punctuation = "。,、。「」"
    
    corrections_count = 0
    corrected_data = []

    print(f"Bắt đầu kiểm tra và sửa lỗi file '{input_path}'...")

    for i, entry in enumerate(data):
        kanji_text = entry.get("kanji", "")
        actual_kana_list = entry.get("kana", [])
        
        # Tạo ra mảng kana đúng
        full_reading = conv.do(kanji_text)
        cleaned_reading = ''.join(c for c in full_reading if c not in punctuation)
        expected_kana_list = tokenize_kana(cleaned_reading)
        
        # So sánh và sửa lỗi nếu cần
        if expected_kana_list != actual_kana_list:
            corrections_count += 1
            print("-" * 50)
            print(f"(!) SỬA LỖI ở câu #{i + 1}: {kanji_text}")
            print(f"    - Sai: {actual_kana_list}")
            print(f"    + Đúng: {expected_kana_list}")
            
            # Cập nhật entry với mảng kana đúng
            entry['kana'] = expected_kana_list
        
        corrected_data.append(entry)

    print("\nQuá trình hoàn tất.")
    
    if corrections_count > 0:
        print(f"✅ Đã sửa tổng cộng {corrections_count} lỗi.")
        # Lưu dữ liệu đã sửa vào file mới
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(corrected_data, f, ensure_ascii=False, indent=2)
        print(f"Dữ liệu đã được sửa và lưu vào file mới: '{output_path}'")
    else:
        print("✅ Không tìm thấy lỗi nào. Dữ liệu của bạn đã chính xác!")

if __name__ == "__main__":
    input_json_file = "sentences.json"
    output_json_file = "sentences_corrected.json"
    fix_and_validate_data(input_json_file, output_json_file)