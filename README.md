# Affina · Dashboard Doanh thu & Hợp đồng

Dashboard điều hành (1 file HTML, có đăng nhập bằng mật khẩu, dữ liệu được mã hóa AES-GCM).

## Cấu trúc
```
dist/affina_dashboard.html   <- FILE ĐỂ ĐƯA LÊN WEB (đã mã hóa, cần mật khẩu)
src/template.html            <- giao diện + toàn bộ logic (HTML/CSS/JS, dùng Chart.js từ CDN)
src/hr_map.py                <- đọc Excel phân cấp ĐÚNG (nhanvien_phancap.xlsx), tạo nhãn 'Tên (Chức danh)'
src/affina_mapping.py        <- MAPPING (chỉ còn dùng làm dự phòng) chức danh -> Cấp 1/2/3 + quy tắc gán bù (sửa mapping tại đây)
src/prep.py                  <- đọc dữ liệu đã xử lý của repo gốc, làm sạch + nén thành build/data.js
src/build.py                 <- ghép template + dữ liệu, mã hóa bằng mật khẩu, ra dist/
assets/login_logo.png        <- logo màn hình đăng nhập
docs/DINH_NGHIA.md           <- định nghĩa chỉ số & quy tắc tính
```

## Cách cập nhật số liệu
1. Chạy pipeline của repo gốc `affina-dashboard-main` để có `data.json`, `agents.json`, `meta.json`
   (build_chocap.py → gen_data.py → gen_agents.py; đặt biến `AFFINA_RAW` trỏ tới thư mục dữ liệu thô).
2. Từ thư mục dự án này:
```
pip install cryptography pillow
AFFINA_REPO=/duong/dan/affina-dashboard-main AFFINA_HR=/duong/dan/nhanvien_phancap.xlsx python src/prep.py
python src/build.py "<MAT_KHAU>"
```
Chỉ sửa giao diện (không đổi số liệu): `python src/build.py --keep-data` (giữ nguyên khối dữ liệu đã mã hóa và mật khẩu hiện tại).
3. Đưa `dist/affina_dashboard.html` lên hosting tĩnh (cần internet để tải Chart.js và font).

## Lưu ý bảo mật
- Mật khẩu chỉ bảo vệ ở phía trình duyệt: dữ liệu được mã hóa, nhưng không giới hạn số lần đoán. Dùng mật khẩu dài.
- `build/plain_UNENCRYPTED.html` và `build/data.js` chứa dữ liệu CHƯA mã hóa (có tên đại lý/quản lý): không đưa lên web, không chia sẻ rộng.

## Cập nhật tăng dần hằng ngày (từ 09/12/2026)
`build/base_D.json` = số liệu đã xử lý đến 30/11 (giữ nguyên, KHÔNG sửa). Mỗi ngày:
```
python src/update_delta.py <thu_muc_Data_json> <thu_muc_Dashboard_Van_raw> nhanvien_phancap.xlsx
python src/build.py "<MAT_KHAU>"
```
- `update_delta.py` thêm: (1) đơn online mã sale số sau 30/11 từ file payment; (2) kênh ABBank (mã sale 'E…') từ payment, nhóm "Đối tác – ABBank", Cấp 1 = "ABBank – Chưa phân cấp", Cấp 2 = chi nhánh, Cấp 3 = chi nhánh / phân khúc (file nhân sự ABBank chưa có quản lý trực tiếp); (3) đơn chờ cấp lấy lại từ `chocap_raw.xlsx`.
- Ngày chốt = ngày thanh toán lớn nhất trong file payment. Thanh trạng thái trên dashboard ghi rõ nguồn nào đến ngày nào (`D.note`).
- Hạn chế hiện tại: đơn offline/SME và tên sản phẩm của đơn mới sau 02/12 cần `capdon.xlsx` cập nhật; tái tục (tab Tái tục) chưa cập nhật từ 30/11.

## Phân quyền Cấp 1/2/3 (từ 09/12/2026)
Mỗi người có **gói dữ liệu riêng** `dist/d/<mã-băm>.bin`, mã hóa AES-GCM bằng mật khẩu của chính họ (PBKDF2 310.000 vòng). Người dùng đăng nhập bằng **Mã nhân sự (mã code sale) + mật khẩu**; trình duyệt chỉ tải và giải mã gói của mình nên không thể xem team khác (dữ liệu team khác không nằm trong file).
- Phạm vi: các dòng mà người đó nằm trong chuỗi Cấp 1/2/3 (Cấp 1 thấy cả nhánh, Cấp 2 thấy các Cấp 3 trực thuộc, Cấp 3 thấy team mình). Tài khoản `admin` (Ban lãnh đạo) xem toàn bộ, gồm kênh ABBank.
- Build: `python src/update_delta.py ...` -> `python src/build_perm.py nhanvien_phancap.xlsx` -> đưa `dist/index.html` + thư mục `dist/d/` lên hosting (cùng một thư mục). Không mở trực tiếp file html từ ổ đĩa (trình duyệt chặn tải gói dữ liệu).
- Mật khẩu: tạo ngẫu nhiên lần đầu, **giữ nguyên ở các lần build sau** (lưu ở `credentials/users.json`). Danh sách gửi cho từng người: `credentials/danh_sach_tai_khoan.xlsx`. KHÔNG đưa thư mục `credentials/` và `build/` lên web.
- Thêm người mới: có trong Excel phân cấp và có dữ liệu thì build tự tạo tài khoản. Thu hồi: người bị xóa/mất dữ liệu không còn gói mới (gói đã tải về máy họ vẫn có thể còn; muốn vô hiệu hẳn thì xóa mục đó trong `users.json` để lần build sau cấp mật khẩu mới).
- Đặt mật khẩu admin riêng: `AFFINA_ADMIN_PW="..." python src/build_perm.py ...` (lần tạo đầu).
- Giới hạn: so khớp theo tên (dữ liệu cũ chỉ lưu tên). Hai người trùng tên sẽ thấy dữ liệu gộp; danh sách tài khoản có cột Ghi chú cảnh báo. Quản lý Cấp 1 ABBank chưa có trong Excel nên chỉ admin xem ABBank.
