from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import datetime

# Bộ xử lý tiếp nhận lệnh trực tiếp từ điện thoại bằng thư viện gốc của Python
class XuLyLenhAutoLab(BaseHTTPRequestHandler):
    
    # Cấp quyền kết nối từ xa cho trình duyệt điện thoại
    def _cap_quyen_cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    # Xử lý yêu cầu kiểm tra kết nối trước khi gửi dữ liệu
    def do_OPTIONS(self):
        self.send_response(200)
        self._cap_quyen_cors()
        self.end_headers()

    # Khi mở link trực tiếp trên trình duyệt để kiểm tra văn phòng
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self._cap_quyen_cors()
        self.end_headers()
        
        phan_hoi = {
            "he_thong": "Văn phòng AI AutoLab",
            "trang_thai": "Đang hoạt động tốt",
            "thong_bao": "Sẵn sàng nhận chỉ đạo từ Phòng Chủ tịch!"
        }
        self.wfile.write(json.dumps(phan_hoi, ensure_ascii=False).encode('utf-8'))

    # Nhận lệnh giao việc từ file index.html trên điện thoại
    def do_POST(self):
        if self.path == '/giao-viec':
            try:
                # Đọc dữ liệu được gửi từ điện thoại lên
                do_dai_du_lieu = int(self.headers.get('Content-Length', 0))
                chuoi_du_lieu = self.rfile.read(do_dai_du_lieu).decode('utf-8')
                du_lieu = json.loads(chuoi_du_lieu)

                noi_dung_viec = du_lieu.get('cong_viec', 'Không có nội dung').strip()
                phong_ban = du_lieu.get('phong_ban', 'Phòng Tổng hợp').strip()
                thoi_gian = datetime.datetime.now().strftime("%H:%M:%S - %d/%m/%Y")

                # Lưu chỉ đạo vào file văn bản trên máy chủ
                ten_file = "nhat_ky_cong_viec.txt"
                with open(ten_file, "a", encoding="utf-8") as f:
                    f.write(f"[{thoi_gian}] [{phong_ban}] Chỉ đạo: {noi_dung_viec}\n")

                print(f"\n👑 NHẬN LỆNH MỚI [{thoi_gian}] - {phong_ban}: {noi_dung_viec}\n")

                # Gửi thông báo thành công về lại điện thoại
                self.send_response(200)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self._cap_quyen_cors()
                self.end_headers()
                
                ket_qua = {
                    "trang_thai": "Thành công",
                    "thong_bao": f"Đã tiếp nhận chỉ đạo cho {phong_ban} và lưu vào file '{ten_file}' lúc {thoi_gian}."
                }
                self.wfile.write(json.dumps(ket_qua, ensure_ascii=False).encode('utf-8'))

            except Exception as e:
                self.send_response(500)
                self._cap_quyen_cors()
                self.end_headers()
                loi = {"trang_thai": "Lỗi", "thong_bao": str(e)}
                self.wfile.write(json.dumps(loi, ensure_ascii=False).encode('utf-8'))

if __name__ == '__main__':
    cong_ket_noi = 5000
    may_chu = HTTPServer(('0.0.0.0', cong_ket_noi), XuLyLenhAutoLab)
    print(f"🚀 Văn phòng AutoLab (Bản độc lập) đã khởi động ở cổng {cong_ket_noi}...")
    may_chu.serve_forever()
