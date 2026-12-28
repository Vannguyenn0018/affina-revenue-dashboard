# Định nghĩa & quy tắc tính
- Loại bỏ toàn bộ đơn "chưa thanh toán (bỏ dở)", tài khoản test và các dòng có phí <= 0. Trạng thái HĐ: Đã cấp, Chờ cấp (đã thanh toán, chưa cấp).
- Mốc thời gian: ngày thanh toán (đơn chờ cấp: ngày nộp). MTD/YTD so sánh cùng số ngày: LM = tháng trước, LYSM = cùng tháng năm trước, LY = năm trước.
- Số HĐ: mặc định đếm theo dòng dữ liệu (khớp báo cáo cũ). Có thể chuyển "Gộp theo người được BH" = 1 người trên 1 số hợp đồng trong tháng (các dòng quyền lợi trùng được gộp). Phí không đổi giữa hai cách đếm. Case size = phí / số HĐ.
- Tên quản lý được chuẩn hóa (cùng một người viết hoa/thường khác nhau được gộp làm một).
- Bộ lọc nhân sự (mapping trong `src/affina_mapping.py`): Cấp 1 = VCD/SBDD (Head, GDPTKD - HOBD, CD, SED), Cấp 2 = BDD (BDD, GĐKD CC, SD, Manager), Cấp 3 = BDM (BDM, QLKD, SM, Teamlead). DSA/CTV/AG/TSA/TSA 2 là người bán, CEO/BOD là Ban điều hành: không vào 3 ô lọc. Mỗi dòng luôn có đủ 3 cấp, không còn mục "Chưa gán":
  1. Xếp theo chức danh, duyệt từ gần người bán ra xa; trùng cấp lấy người gần nhất. Người bán là quản lý thì chiếm đúng cấp của mình.
  2. Thiếu cấp -> lấy người ở cấp lân cận gần nhất (cách đều thì lấy cấp cao hơn).
  3. Không có quản lý nào -> "[Kênh] – Chưa phân cấp".
  4. Cây hiện tại (bảng nhân sự/Manpower) bỏ qua quản lý đã nghỉ/khóa; đơn đã bán giữ quản lý tại thời điểm bán để tổng doanh thu không đổi.
  Chọn cấp trên thì cấp dưới tự thu hẹp.
- Mỗi người chỉ hiện ở MỘT cấp (khối "Mỗi người chỉ nằm ở MỘT cấp duy nhất" trong `index.html`, chạy khi mở trang, ghi đè việc lấp cấp ở bước 2 trên): `VCD_KEEP` = Cấp 1; còn lại theo chức danh (`LV_TT`); không rõ chức danh thì lấy cấp cao nhất đang xuất hiện. Ô trống thành "[Kênh] – Chưa phân cấp" và ẩn khỏi bộ lọc; phí và số HĐ không đổi. Tab hoa hồng cũng tính theo cây này. Cấp 1 gồm VCD và TSM: hai TSM trong hằng số `TSM` đứng ngang VCD từ 28/12/2026, vẫn ở kênh Telesales, dưới TSM không có Cấp 2. Đội TSA (tỷ lệ tái tục 70%) tính theo TSM, và TSM không theo thưởng tháng của VCD. Ô lọc DSA/CTV không liệt kê quản lý đã có ở Cấp 1/2/3.
- Online = đơn trong App (Cả 2, Chỉ DB, Chờ cấp). Offline = đơn ngoài App (Chỉ Capdon) và SME.
- VCD/SBDD, BDD, BDM: quản lý tại thời điểm bán (đơn cấp tay: cây quản lý hiện tại). Tầng nhân sự suy ra từ chức danh.
- Inforce: đại lý không bị khóa/nghỉ/xóa/từ chối và đã tuyển tới kỳ đó. Active: có >= 1 đơn trong tháng.
  Thâm niên M1 = tháng tạo mã, M4+ từ tháng thứ 4. Productivity = phí / đại lý active. Bộ lọc sản phẩm chỉ tác động production.
- Tài khoản test (tên có chữ "test", hoặc nằm trong `TEST_TK` ở `index.html`) và tài khoản Nháp không tính vào inforce.
- Từ T12/2026, người ở trạng thái "Chờ cập nhật" đã hơn 1 năm không đăng nhập và không có đơn trong 12 tháng gần nhất không tính vào inforce (`A[9]`=0, `A[8]`=tháng trước). Ai đăng nhập lại hoặc có đơn thì tính lại. Các tháng trước giữ nguyên.
- Tái tục: đếm mỗi số hợp đồng một lần (nhiều người được BH vẫn là 1; tái tục ít nhất một người thì tính là đã tái tục; phí cộng theo từng người), không tính bảo hiểm du lịch, tính theo tháng hết hạn, chỉ báo cáo tháng đã chín, tức là đã qua 20 ngày kể từ khi hết tháng (tháng 11 chín từ ngày 21/12).
- Bộ lọc: số trong ngoặc / cột phải = số HĐ trong năm đang chọn; chọn cấp trên thì cấp dưới tự thu hẹp.
- Manpower (tab Đội ngũ): Inforce đầu kỳ = inforce cuối tháng trước; Tuyển mới = đại lý có tháng tạo mã = tháng báo cáo; Chấm dứt = đầu kỳ + tuyển mới − inforce cuối kỳ; Δ = tăng/giảm inforce so với đầu kỳ; % chấm dứt = chấm dứt ÷ đầu kỳ. Lũy kế năm = tuyển mới từ đầu năm; Năm trước = tuyển mới cả năm trước.
- Active Manpower theo cấp: CM = tháng báo cáo, LM = tháng trước, SMLY = cùng tháng năm trước (MTD cùng số ngày); tỷ lệ = active ÷ inforce cùng kỳ của cấp đó.
- Tên sản phẩm: không hiển thị mục chưa gán/chưa xác định và các mã gói B1, B4, B5, B7… (không phải sản phẩm). Các mục này bị bỏ khỏi bộ lọc và các bảng theo tên sản phẩm (cơ cấu, case size, tái tục) và KHÔNG cộng vào sản phẩm nào khác; phí vẫn nằm trong tổng toàn công ty. Quy tắc nhận diện nằm ở hằng số `SPX` đầu phần JS trong `src/template.html`.
- Tái tục theo tên sản phẩm: cùng cách tính với tái tục theo nhóm sản phẩm (tháng hết hạn đã chọn, so cùng tháng năm trước).
- Hàng tổng/hàng nhấn mạnh trong bảng tô hồng (biến CSS `--hl`; muốn xanh đậm hơn thì đổi giá trị `--hl`).
