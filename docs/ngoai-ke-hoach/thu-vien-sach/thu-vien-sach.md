# Kho sách điện tử cho trang Thư viện

Gộp từ 7 tài liệu; nội dung giữ nguyên, bản riêng lẻ xem trong lịch sử git.

## Mục lục

- [Bộ báo cáo: kho sách điện tử cho trang Thư viện (nguồn Internet Archive)](#00-muc-luc)
- [01. Nguồn và tài liệu tham khảo](#01-nguon-va-tai-lieu-tham-khao)
- [02. Thiết kế, triển khai, kiểm thử](#02-thiet-ke-trien-khai-kiem-thu)
- [03. Lưu ý khi ghi nhận vào báo cáo tổng quát](#03-luu-y-khi-ghi-vao-bao-cao-tong-quat)
- [04. Rà soát bản quyền kho sách (21/11/2026)](#04-ra-soat-ban-quyen-21-11)
- [06. Rà soát lần 3: chỉ giữ sách tiếng Việt đọc được (21/11/2026)](#06-ra-soat-sach-doc-duoc)
- [07. Thiết kế lại bìa sách để không nhìn nhầm (22/11/2026)](#07-thiet-ke-lai-bia-sach)

---

<a id="00-muc-luc"></a>

## Bộ báo cáo: kho sách điện tử cho trang Thư viện (nguồn Internet Archive)
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng, không thuộc kế hoạch tuần 5, 6, 7 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

Lập ngày 19/11/2026 (Claude Code, model Claude Sonnet 5.5); bổ sung 04, 05, 06 ngày 21/11/2026 và 07 ngày 22/11/2026 (Claude Opus 5.5). Người thực hiện: Trương Thanh Vui.

> **Số liệu hiện hành: 262 sách tiếng Việt chữ quốc ngữ** (238 sách dựng từ Wikisource tiếng Việt + 24 bản quét quốc ngữ in rõ từ Archive.org; xem 06). Số 179 ở 01–03 và 255 ở 04 là các trạng thái trước, giữ làm lịch sử. Các lần rà soát 21/11 **không thuộc tuần nào và không cần đưa vào báo cáo tuần**.

| Tệp | Nội dung | Đọc khi cần |
|---|---|---|
| [01-nguon-va-tai-lieu-tham-khao.md](#01-nguon-va-tai-lieu-tham-khao) | Nguồn Archive.org, trang tìm kiếm tham khảo, danh sách 179 sách kèm mã mục và giấy phép, lưu ý bản quyền | Ghi nguồn và tài liệu tham khảo trong báo cáo |
| [02-thiet-ke-trien-khai-kiem-thu.md](#02-thiet-ke-trien-khai-kiem-thu) | Cách lưu sách và bìa, cách hiển thị, quyền truy cập, kiểm thử, biên bản triển khai lên máy chủ | Minh chứng kỹ thuật và vận hành |
| [03-luu-y-khi-ghi-vao-bao-cao-tong-quat.md](#03-luu-y-khi-ghi-vao-bao-cao-tong-quat) | Những điều cần nhớ khi đưa phần này vào báo cáo tổng quát về sau, kèm đoạn viết sẵn | Hoàn thiện báo cáo tuần và báo cáo tổng quát |
| [04-ra-soat-ban-quyen-21-11.md](#04-ra-soat-ban-quyen-21-11) | Rà soát bản quyền 21/11: tiêu chí giữ sách, nguồn mới (Nôm cổ, BULAC – Hoàng Xuân Hãn, quốc ngữ trước 1951), danh sách 134 sách đã gỡ kèm lý do | Khi cần biết vì sao một sách bị gỡ hoặc được giữ |
| [05-danh-sach-sach.md](05-danh-sach-sach.md) | Danh sách đầy đủ 262 sách hiện có, kèm nguồn và giấy phép | Tra cứu nguồn từng sách |
| [06-ra-soat-sach-doc-duoc.md](#06-ra-soat-sach-doc-duoc) | Rà soát lần 3: gỡ sách chữ Hán/Nôm và bản quét khó đọc, thêm sách chữ in rõ từ Wikisource, căn cứ bản quyền | Khi cần biết vì sao kho đổi sang sách Wikisource |
| [07-thiet-ke-lai-bia-sach.md](#07-thiet-ke-lai-bia-sach) | Thiết kế lại bìa 22/11: bìa bản in gốc từ Wikimedia Commons cho 31 sách, bìa vẽ mới đa dạng cho các sách còn lại để không nhìn nhầm | Khi cần biết nguồn ảnh bìa hoặc cách sinh bìa |

Ảnh minh chứng: thư mục `bang-chung/`. Mọi con số lấy từ `scripts/data/thu-vien-sach.json` hoặc từ lần chạy có ghi ngày; chỗ `[…]` là chỗ cần Thanh Vui xác nhận hoặc điền.

---

<a id="01-nguon-va-tai-lieu-tham-khao"></a>

## 01. Nguồn và tài liệu tham khảo
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng, không thuộc kế hoạch tuần 5, 6, 7 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.
> **Đã cũ (21/11/2026):** số liệu dưới đây là trạng thái 179 sách ngày 19/11. Sau các lần rà soát 21/11 kho có 262 sách tiếng Việt chữ quốc ngữ, xem [06](#06-ra-soat-sach-doc-duoc) và [05](05-danh-sach-sach.md).

### 1. Nguồn

**Internet Archive (https://archive.org)** là nguồn của **cả 179 sách**: 171 sách có mã mục (thuộc 147 mục) và 8 sách tải về bằng tay nên không có mã mục (Trương Thanh Vui xác nhận ngày 19/11/2026). Nhóm không biên soạn, không chỉnh sửa nội dung sách; chỉ lưu bản PDF đã tải về trên máy chủ của nhóm để sinh viên đã đăng nhập đọc và tải trong hệ thống học tập.

**Trang tìm kiếm dùng để tìm sách (do Trương Thanh Vui cung cấp):**
https://archive.org/search?tab=texts&query=T%C3%A1c+ph%E1%BA%A9m+v%C4%83n+h%E1%BB%8Dc&page=3
(từ khóa "Tác phẩm văn học", loại tài liệu văn bản, trang kết quả 3). Đây là trang kết quả tìm kiếm, nội dung thay đổi theo thời gian nên **không dùng làm nguồn của từng sách**. Nguồn của từng sách là trang chi tiết của mục đó (cột "Mã mục" ở bảng dưới, dạng `https://archive.org/details/<mã mục>`).

**Cách lấy thông tin sách:** tên mục, tác giả, giấy phép được đọc ngày **19/11/2026** từ giao diện công khai `https://archive.org/metadata/<mã mục>` của Internet Archive (bản sao lưu trong repo: `scripts/data/thu-vien-archive-meta.json`). Tên sách có dấu, tác giả, thể loại do nhóm nhập tay ở `scripts/data/thu-vien-overrides.json` khi trang nguồn ghi thiếu hoặc không dấu. Năm xuất bản **không** lấy từ Archive vì trường ngày ở đó nhiều khi là ngày tải lên.

**Hai đợt đưa sách lên (cùng ngày 19/11/2026):** đợt 1 gồm 70 sách; đợt 2 thêm 109 sách (101 mục mới, trong đó 100 mục có trong danh sách `E:\sach\danh-sach-100-sach-moi.csv` do Thanh Vui lập, kèm 1 mục tạp chí `2025-vhtt-thang-10`; mục `01-nhung-cuoc-chinh-phuc-ky-dieu` từ 1 tập nay có 9 tập của bộ "Tủ sách em yêu khoa học").

**Ngày tải sách về máy:** `[Thanh Vui điền]` (các thư mục sách nằm ở `E:\sach` trên máy cá nhân; tên thư mục trùng mã mục Archive).

### 2. Tài liệu tham khảo khi xây dựng chức năng

- Internet Archive. *Metadata API* (`https://archive.org/metadata/<identifier>`). Dùng để đọc tên, tác giả, giấy phép của từng mục.
- Creative Commons. *CC BY-NC-ND 3.0 và 4.0, CC BY-NC 4.0, CC BY-SA 4.0, Public Domain Mark 1.0 và tuyên bố phạm vi công cộng kiểu cũ* (https://creativecommons.org/licenses/). Dùng để hiểu và hiển thị giấy phép mà trang nguồn ghi.
- nginx. *`internal` và `X-Accel-Redirect`* (https://nginx.org/en/docs/http/ngx_http_core_module.html#internal). Dùng để chỉ cho tải tệp sách sau khi API đã kiểm tra đăng nhập.
- Microsoft. *`Windows.Data.Pdf.PdfDocument`* (Windows Runtime). Dùng để vẽ trang 1 của PDF làm ảnh bìa, không cần cài thêm phần mềm.

### 3. Giấy phép và bản quyền (cần đọc)

| Giấy phép ghi trên trang nguồn | Số sách |
|---|---|
| CC BY-NC-ND 4.0 (ghi nguồn, phi thương mại, không phái sinh) | 116 |
| CC BY-NC-ND 3.0 (như trên, phiên bản cũ) | 7 |
| Phạm vi công cộng (Public Domain Mark 1.0) | 19 |
| Phạm vi công cộng (tuyên bố kiểu cũ của Creative Commons) | 2 |
| CC BY-SA 4.0 | 1 |
| CC BY-NC 4.0 | 1 |
| **Chưa ghi giấy phép trên trang nguồn** (gồm 8 sách không có mã Archive) | **33** |

- Trang nguồn không ghi giấy phép **không có nghĩa là được dùng tự do**. Nhiều sách trong danh sách còn trong thời hạn bản quyền (ví dụ sách dịch, sách xuất bản gần đây, tạp chí). Việc một sách có trên Archive.org cũng không bảo đảm người đăng có quyền phân phối lại.
- Vì vậy hệ thống **không đặt PDF ở địa chỉ công khai**: chỉ tải được qua `/api/files/library/<mã>.pdf` khi đã đăng nhập; trang Thư viện ghi rõ nguồn, giấy phép, và câu "chỉ dùng học tập, quyền tác giả thuộc tác giả và nhà xuất bản". PDF **không đưa vào git**; trong git chỉ có danh mục (tên, nguồn, giấy phép, SHA-256).
- Giấy phép NC (phi thương mại) phù hợp với việc dùng học tập trong trường; ND (không phái sinh) nghĩa là không chỉnh sửa nội dung: nhóm không sửa sách, chỉ lấy trang 1 làm ảnh bìa hiển thị.
- **8 sách trong thư mục "sách tự down"** (Đắc nhân tâm, Giai thoại và sấm kí Trạng Trình, Mặt trận miền Tây vẫn yên tĩnh, Tarzan of the Apes, Thanh kiếm và lá chắn tập 1 đến 4) cũng tải từ Archive.org nhưng bằng tay nên **không có mã mục** và chưa có giấy phép đọc từ trang nguồn. Trong danh mục ghi nguồn "Internet Archive (tải thủ công, không có mã mục)", không có liên kết tới trang chi tiết. `[Thanh Vui bổ sung đường dẫn trang chi tiết của từng sách nếu còn nhớ, để người đọc kiểm chứng được]`.
- Khuyến nghị trước khi mở cho người dùng bên ngoài trường hoặc công bố công khai: rà giấy phép từng sách, gỡ sách chưa rõ quyền (lệnh gỡ: `scripts/import_library.py --remove`), và xin ý kiến giảng viên hướng dẫn.

### 4. Danh sách 179 sách

Cột "Mã mục" là mã của mục trên Archive.org; một mục có thể chứa nhiều sách (ví dụ `bui-bich-ha` chứa 7 sách, `01-nhung-cuoc-chinh-phuc-ky-dieu` chứa 9 tập).

| # | Tên sách | Tác giả | Thể loại | Mã mục (Archive.org) | Giấy phép |
|---|---|---|---|---|---|
| 1 | Những cuộc chinh phục kỳ diệu | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 2 | Mùa xuân và khoa học | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 3 | Những phát minh kỳ lạ trên thế giới | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 4 | Những loài vật thông thái | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 5 | Con người – bạn là ai? | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 6 | Trong thế giới y học | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 7 | Bí mật của vàng đen | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 8 | Thế giới vi sinh kỳ diệu | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 9 | Đường vào vũ trụ | — | Khoa học | [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | CC BY-NC-ND 4.0 |
| 10 | Chú giải 1 Tê-sa-lô-ni-ca (bản tiếng Việt) | Bob Goethe | Tôn giáo | [1-thessalonians-commentary-vietnamese](https://archive.org/details/1-thessalonians-commentary-vietnamese) | CC BY-SA 4.0 |
| 11 | Văn học và Tuổi trẻ – số tháng 10/2025 | Viện Nghiên cứu Sách và Học liệu giáo dục | Tạp chí | [2025-vhtt-thang-10](https://archive.org/details/2025-vhtt-thang-10) | CC BY-NC-ND 4.0 |
| 12 | Văn học và Tuổi trẻ – số tháng 3/2026 | Viện Nghiên cứu Sách và Học liệu giáo dục | Tạp chí | [2026-vhtt-so-thang-3](https://archive.org/details/2026-vhtt-so-thang-3) | CC BY-NC-ND 4.0 |
| 13 | Đối xứng phân tử và ứng dụng lý thuyết nhóm trong hóa học | Đào Đình Thức, Nguyễn Ngọc Hà | Giáo trình | [2160019.pdf-file](https://archive.org/details/2160019.pdf-file) | CC BY-NC-ND 4.0 |
| 14 | Hóa học xanh trong tổng hợp hữu cơ. Tập 1 (Xúc tác xanh và dung môi xanh) | Phan Thanh Sơn Nam | Giáo trình | [2266952.pdf](https://archive.org/details/2266952.pdf) | CC BY-NC-ND 4.0 |
| 15 | Hồ Chí Minh toàn tập – Tập 1 | Hồ Chí Minh | Chính trị – Lịch sử | [8db-359da-464353284fe-705a-538b-5a-568-ho-chi-minh-toan-tap-tap-1](https://archive.org/details/8db-359da-464353284fe-705a-538b-5a-568-ho-chi-minh-toan-tap-tap-1) | Chưa ghi |
| 16 | Captured Vietnamese Records – Loose Pages 1 | — | Chính trị – Lịch sử | [CapturedVietnameseRecordsLoosePages1](https://archive.org/details/CapturedVietnameseRecordsLoosePages1) | Phạm vi công cộng |
| 17 | Chinese Language Seed And Its Applications | Kok-Wah Lee @ XpreeLi | Ngôn ngữ | [ChineseLanguageSeedAndItsApplications](https://archive.org/details/ChineseLanguageSeedAndItsApplications) | CC BY-NC-ND 3.0 |
| 18 | Chuyện cổ tích về các chàng hiệp sĩ | Nhiều tác giả | Thiếu nhi & cổ tích | [ChuyenCoTichVeCacChangHiepSi](https://archive.org/details/ChuyenCoTichVeCacChangHiepSi) | CC BY-NC-ND 3.0 |
| 19 | Hồng Lâu Mộng | Tào Tuyết Cần | Văn học nước ngoài | [HongLauMong_201512](https://archive.org/details/HongLauMong_201512) | Chưa ghi |
| 20 | Gia-cơ và Giu-đe (chú giải, bản tiếng Việt) | Bob Utley | Tôn giáo | [JamesJudeBibleCommentaryVietnameseVersion](https://archive.org/details/JamesJudeBibleCommentaryVietnameseVersion) | CC BY-NC-ND 3.0 |
| 21 | Memorizable Public-Key Cryptography (MePKC) & Its Applications | Kok-Wah Lee @ XpreeLi, Wei-Jian Chui, Wei-Dong Chui @ Wei-Tong Chui | Khoa học | [MemorizablePublic-keyCryptographymepkcItsApplications](https://archive.org/details/MemorizablePublic-keyCryptographymepkcItsApplications) | CC BY-NC-ND 3.0 |
| 22 | Memorizable Public-Key Cryptography (MePKC) & Its Applications (version 3.0) | Kok-Wah Lee @ XpreeLi | Khoa học | [MemorizablePublic-keyCryptographymepkcItsApplicationsversion3.0](https://archive.org/details/MemorizablePublic-keyCryptographymepkcItsApplicationsversion3.0) | CC BY-NC-ND 3.0 |
| 23 | Nguồn gốc dân tộc Việt | Phạm Trần Anh | Chính trị – Lịch sử | [NGUONGOCDANTOCVIET_PhamTranAnh](https://archive.org/details/NGUONGOCDANTOCVIET_PhamTranAnh) | Chưa ghi |
| 24 | The Gospel According to Paul: Romans (chú giải, bản tiếng Việt) | Bob Utley | Tôn giáo | [PhcmTheoPhaoLThRmatheGospelAccordingToPaulRomans](https://archive.org/details/PhcmTheoPhaoLThRmatheGospelAccordingToPaulRomans) | CC BY-NC-ND 3.0 |
| 25 | Sách Công vụ các Sứ đồ – Book of Acts Commentary (bản tiếng Việt) | Bob Utley | Tôn giáo | [SGiaLu-caSchCngVCcSbookOfActsCommentary](https://archive.org/details/SGiaLu-caSchCngVCcSbookOfActsCommentary) | CC BY-NC-ND 3.0 |
| 26 | Việt Nam nước tôi | Phạm Trần Anh | Chính trị – Lịch sử | [VIETNAMNUOCTOIPhamTranAnh](https://archive.org/details/VIETNAMNUOCTOIPhamTranAnh) | Phạm vi công cộng |
| 27 | Việt Nam văn học sử yếu | Dương Quảng Hàm | Văn học VN | [VNVanHocSuYeu1968](https://archive.org/details/VNVanHocSuYeu1968) | Chưa ghi |
| 28 | Việt Nam sử lược | Trần Trọng Kim | Chính trị – Lịch sử | [VietNamSuLuoc](https://archive.org/details/VietNamSuLuoc) | Phạm vi công cộng |
| 29 | Giáo trình Pāḷi sơ cấp (song ngữ) – An Elementary Pali Course | — | Ngôn ngữ | [all-song-ngu-16x-24-an-elementary-pali-course-van-pham-pali_202511](https://archive.org/details/all-song-ngu-16x-24-an-elementary-pali-course-van-pham-pali_202511) | Chưa ghi |
| 30 | Ẩm thực Trung Quốc | Lưu Quân Như (Trương Gia Quyền dịch) | Văn hóa – Nghệ thuật | [am-thuc-trung-quoc-luu-quan-nhu](https://archive.org/details/am-thuc-trung-quoc-luu-quan-nhu) | CC BY-NC-ND 4.0 |
| 31 | Anabasis – Cuộc hành quân của Mười Ngàn người | Xenophon (Nguyễn Đông Hùng dịch) | Chính trị – Lịch sử | [anabasis-cuoc-hanh-quan-cua-muoi-ngan-nguoi](https://archive.org/details/anabasis-cuoc-hanh-quan-cua-muoi-ngan-nguoi) | Phạm vi công cộng |
| 32 | Andersen – Người kể chuyện cổ tích | Hans Christian Andersen | Thiếu nhi & cổ tích | [andersen-nguoi-ke-chuyen-co-tich](https://archive.org/details/andersen-nguoi-ke-chuyen-co-tich) | CC BY-NC-ND 4.0 |
| 33 | Bảng tra cứu quá trình cơ học truyền nhiệt – truyền khối | Bộ môn Máy và Thiết bị | Giáo trình | [bag_tr_cuu_q_trih_co_hoc_truyen_nhiet_truyen_4088](https://archive.org/details/bag_tr_cuu_q_trih_co_hoc_truyen_nhiet_truyen_4088) | CC BY-NC-ND 4.0 |
| 34 | Bài tập hóa đại cương (có lời giải) | Đào Đình Thức | Giáo trình | [bai-tap-hoa-dai-cuong](https://archive.org/details/bai-tap-hoa-dai-cuong) | CC BY-NC-ND 4.0 |
| 35 | Bài Tập Và Lời Giải Vật Lý Nguyên Tử Hạt Nhân | Yung Kuo Lim, Dương Ngọc Huyền, Nguyễn Trường Luyện (người dịch) | Giáo trình | [bai-tap-va-loi-giai-vat-ly-nguyen-tu-hat-nhan](https://archive.org/details/bai-tap-va-loi-giai-vat-ly-nguyen-tu-hat-nhan) | CC BY-NC-ND 4.0 |
| 36 | Bài Tập Hóa Hữu Cơ | Phan Thanh Sơn Nam | Giáo trình | [baitaphoahuuco_phanthanhsonnam_2_5212](https://archive.org/details/baitaphoahuuco_phanthanhsonnam_2_5212) | CC BY-NC-ND 4.0 |
| 37 | Bầu trời tuổi thơ | Nguyễn Quang Riệu | Văn học VN | [bautroituoitho.-vn](https://archive.org/details/bautroituoitho.-vn) | CC BY-NC-ND 4.0 |
| 38 | Bến Nghé xưa | Sơn Nam | Chính trị – Lịch sử | [ben-nghe-xua-son-nam](https://archive.org/details/ben-nghe-xua-son-nam) | CC BY-NC-ND 4.0 |
| 39 | Petit dictionnaire français-annamite | Trương Vĩnh Ký, J. B. Petrus | Ngôn ngữ | [bub_gb_2kg0AQAAMAAJ](https://archive.org/details/bub_gb_2kg0AQAAMAAJ) | Phạm vi công cộng |
| 40 | Notions pour servir à l'étude de la langue annamite | J. M. J, J., J. M | Ngôn ngữ | [bub_gb_B-QNAAAAMAAJ](https://archive.org/details/bub_gb_B-QNAAAAMAAJ) | Phạm vi công cộng |
| 41 | Lexique franco-annamite = Tu vi phalangsaannam | Ravier, H, Dronet, J. B | Ngôn ngữ | [bub_gb_HdQuAAAAYAAJ](https://archive.org/details/bub_gb_HdQuAAAAYAAJ) | Phạm vi công cộng |
| 42 | Grammaire annamite : suivie d'un vocabulaire français-annamite et annamite-français | Aubaret, Gabriel | Ngôn ngữ | [bub_gb_PKQTAAAAQAAJ](https://archive.org/details/bub_gb_PKQTAAAAQAAJ) | Phạm vi công cộng |
| 43 | Petit dictionnaire annamite-français | Génibrel, J.-F.-M | Ngôn ngữ | [bub_gb_QcMVAAAAYAAJ](https://archive.org/details/bub_gb_QcMVAAAAYAAJ) | Phạm vi công cộng |
| 44 | Buổi Sáng Một Mình | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 45 | Bạn gái nhỏ to (phần 1) | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 46 | Bạn gái nhỏ to | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 47 | Hạnh Phúc Có Thật | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 48 | Phương Trời Khác | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 49 | Đèn khuya (tập 1) | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 50 | Đèn khuya (tập 2) | Bùi Bích Hà | Văn học VN | [bui-bich-ha](https://archive.org/details/bui-bich-ha) | Chưa ghi |
| 51 | Lexicon Cochin-Sinense Latinum ad usum missionum | Morrone, Joseph Maria, Rev | Ngôn ngữ | [c495.11d937.2lexicon](https://archive.org/details/c495.11d937.2lexicon) | Phạm vi công cộng |
| 52 | Các phương pháp phân tích công cụ trong Hoá học hiện đại | Hồ Viết Quý | Giáo trình | [cac-phuong-phap-phan-tich-cong-cu-trong-hoa-hoc-hien-dai-ho-viet-quy](https://archive.org/details/cac-phuong-phap-phan-tich-cong-cu-trong-hoa-hoc-hien-dai-ho-viet-quy) | CC BY-NC-ND 4.0 |
| 53 | Câu chuyện khoa học | Nguyễn Văn Tuấn | Khoa học | [cau-chuyen-khoa-hoc-nguyen-van-tuan](https://archive.org/details/cau-chuyen-khoa-hoc-nguyen-van-tuan) | CC BY-NC-ND 4.0 |
| 54 | Cấu Tạo Chất đại cương | Lâm Ngọc Thiềm | Giáo trình | [cau-tao-chat](https://archive.org/details/cau-tao-chat) | CC BY-NC-ND 4.0 |
| 55 | Cây xanh rì rào | A-lếch-xây Mu-xa-tốp | Thiếu nhi & cổ tích | [cay-xanh-ri-rao-a-lech-xay-mu-xa-top](https://archive.org/details/cay-xanh-ri-rao-a-lech-xay-mu-xa-top) | CC BY-NC-ND 4.0 |
| 56 | Chính trị bình dân (bản mới 2018) | Phạm Đoan Trang | Chính trị – Lịch sử | [chinh-tri-binh-dan-ban-moi-2018-pham-doan-trang](https://archive.org/details/chinh-tri-binh-dan-ban-moi-2018-pham-doan-trang) | CC BY-NC-ND 4.0 |
| 57 | Tìm Về Cội Nguồn Chữ Hán | Lý Lạc Nghị, Jim Waters (biên soạn), Nguyễn Văn Đổng (người dịch) | Ngôn ngữ | [chu-han](https://archive.org/details/chu-han) | CC BY-NC-ND 4.0 |
| 58 | Chữ Hán Trung Quốc | Hàn Giám Đường (Đặng Thúy Thúy dịch) | Ngôn ngữ | [chu-han-trung-quoc-han-giam-duong](https://archive.org/details/chu-han-trung-quoc-han-giam-duong) | CC BY-NC-ND 4.0 |
| 59 | Chủ nghĩa đế quốc, giai đoạn tột cùng của chủ nghĩa tư bản | Vladimir Ilyich Lenin | Chính trị – Lịch sử | [chu-nghia-de-quoc-giai-doan-tot-cung-cua-chu-nghia-tu-ban](https://archive.org/details/chu-nghia-de-quoc-giai-doan-tot-cung-cua-chu-nghia-tu-ban) | Phạm vi công cộng |
| 60 | Cơ cấu Việt ngữ – Quyển 1 | Trần Ngọc Ninh | Ngôn ngữ | [co-cau-viet-ngu-quyen-1-tran-ngoc-ninh](https://archive.org/details/co-cau-viet-ngu-quyen-1-tran-ngoc-ninh) | Chưa ghi |
| 61 | Cơ cấu Việt ngữ – Quyển 2 | Trần Ngọc Ninh | Ngôn ngữ | [co-cau-viet-ngu-quyen-2-tran-ngoc-ninh](https://archive.org/details/co-cau-viet-ngu-quyen-2-tran-ngoc-ninh) | Chưa ghi |
| 62 | Cơ Học Vật Rắn | Jean Marie Brebec | Giáo trình | [co-hoc-vat-ran-jean-marie-brebec](https://archive.org/details/co-hoc-vat-ran-jean-marie-brebec) | CC BY-NC-ND 4.0 |
| 63 | Cơ Sở Của Hình Học | Euclid | Khoa học | [co-so-cua-hinh-hoc-1](https://archive.org/details/co-so-cua-hinh-hoc-1) | CC BY-NC-ND 4.0 |
| 64 | Cổ tích Việt Nam bằng thơ | — | Thiếu nhi & cổ tích | [co-tich-viet-nam-bang-tho](https://archive.org/details/co-tich-viet-nam-bang-tho) | CC BY-NC-ND 4.0 |
| 65 | Cơ Sở Lí Thuyết Các Quá Trình Hóa Học | Vũ Đăng Độ | Giáo trình | [co_so_ly_thuyet_6699](https://archive.org/details/co_so_ly_thuyet_6699) | CC BY-NC-ND 4.0 |
| 66 | Con Rồng Việt Nam | Nguyễn Phúc Vĩnh Thụy (Bảo Đại) | Chính trị – Lịch sử | [con-rong-viet-nam-bao-dai-full](https://archive.org/details/con-rong-viet-nam-bao-dai-full) | CC BY-NC-ND 4.0 |
| 67 | Công Nghệ Sản Xuất Gốm Sứ | Nguyễn Văn Dũng | Giáo trình | [cong-nghe-san-xuat-gom-su-nguyen-van-dung](https://archive.org/details/cong-nghe-san-xuat-gom-su-nguyen-van-dung) | CC BY-NC-ND 4.0 |
| 68 | Cuộc đời của Lê-nin – Phần 1 | Ma-ri-a A. Pri-lê-gia-ê-va | Chính trị – Lịch sử | [cuoc-doi-cua-lenin-ma-ria-a-pri-le-gia-e-va-phan-1](https://archive.org/details/cuoc-doi-cua-lenin-ma-ria-a-pri-le-gia-e-va-phan-1) | Chưa ghi |
| 69 | Cuộc đời của Lê-nin – Phần 2 | Ma-ri-a A. Pri-lê-gia-ê-va | Chính trị – Lịch sử | [cuoc-doi-cua-lenin-ma-ria-a-pri-le-gia-e-va-phan-1](https://archive.org/details/cuoc-doi-cua-lenin-ma-ria-a-pri-le-gia-e-va-phan-1) | Chưa ghi |
| 70 | Cuộc phiêu lưu của quả lê khổng lồ | Jakob Martin Strid | Thiếu nhi & cổ tích | [cuoc-phieu-luu-cua-qua-le-khong-lo](https://archive.org/details/cuoc-phieu-luu-cua-qua-le-khong-lo) | Chưa ghi |
| 71 | Vũ Trụ | Carl Sagan, Nguyễn Việt Long (người dịch) | Khoa học | [d99958ab-0601-4ee3-ba49-b597c2d80916](https://archive.org/details/d99958ab-0601-4ee3-ba49-b597c2d80916) | CC BY-NC-ND 4.0 |
| 72 | Dắt dìu về thuở ấu thơ | Nguyễn Chấn Hùng | Văn học VN | [dat-diu-ve-thuo-au-tho-nguyen-chan-hung](https://archive.org/details/dat-diu-ve-thuo-au-tho-nguyen-chan-hung) | CC BY-NC-ND 4.0 |
| 73 | Dấu ấn khơi dòng văn hóa Việt | Lê Minh Quốc | Văn hóa – Nghệ thuật | [dau-an-khoi-dong-van-hoa-viet-le-minh-quoc](https://archive.org/details/dau-an-khoi-dong-van-hoa-viet-le-minh-quoc) | CC BY-NC-ND 4.0 |
| 74 | Đầu xanh tuổi trẻ | Fyodor Dostoevsky | Văn học nước ngoài | [dau-xanh-tuoi-tre-dostoievski](https://archive.org/details/dau-xanh-tuoi-tre-dostoievski) | CC BY-NC-ND 4.0 |
| 75 | Địa Lý Trung Quốc | Trịnh Bình, ThS. Nguyễn Thị Thu Hằng (người dịch) | Văn hóa – Nghệ thuật | [dia-ly-trung-quoc-trinh-binh](https://archive.org/details/dia-ly-trung-quoc-trinh-binh) | CC BY-NC-ND 4.0 |
| 76 | Đồ đồng Trung Quốc | Lý Tùng | Văn hóa – Nghệ thuật | [do-dong-trung-quoc-ly-hung](https://archive.org/details/do-dong-trung-quoc-ly-hung) | CC BY-NC-ND 4.0 |
| 77 | Đồ nội thất Trung Quốc | Trương Hiểu Minh | Văn hóa – Nghệ thuật | [do-noi-that-trung-quoc-truong-hieu-minh](https://archive.org/details/do-noi-that-trung-quoc-truong-hieu-minh) | CC BY-NC-ND 4.0 |
| 78 | Đọc sách như một nghệ thuật | Mortimer J.Adler, Hải Nhi (người dịch) | Kỹ năng | [doc-sach-nhu-mot-nghe-thuat-martimer-jadler](https://archive.org/details/doc-sach-nhu-mot-nghe-thuat-martimer-jadler) | CC BY-NC-ND 4.0 |
| 79 | Bản án chế độ thực dân Pháp | Nguyễn Ái Quốc | Chính trị – Lịch sử | [ebook_ban_an_che_do_thuc_dan_phap_3394](https://archive.org/details/ebook_ban_an_che_do_thuc_dan_phap_3394) | CC BY-NC-ND 4.0 |
| 80 | Phương pháp luận nghiên cứu khoa học | Vũ Cao Đàm | Giáo trình | [file_goc_778257](https://archive.org/details/file_goc_778257) | CC BY-NC-ND 4.0 |
| 81 | Cuộc cách mạng ngược trong khoa học – Phần 1 | Friedrich A. Hayek | Khoa học | [friedrich_august_hayek_new_pdf_p1_9042](https://archive.org/details/friedrich_august_hayek_new_pdf_p1_9042) | CC BY-NC-ND 4.0 |
| 82 | Cuộc cách mạng ngược trong khoa học – Phần 2 | Friedrich A. Hayek | Khoa học | [friedrich_august_hayek_new_pdf_p1_9042](https://archive.org/details/friedrich_august_hayek_new_pdf_p1_9042) | CC BY-NC-ND 4.0 |
| 83 | Thiện ác đấu tranh | — | Khác | [gc-viet-template-merged](https://archive.org/details/gc-viet-template-merged) | Chưa ghi |
| 84 | Giamilia – Truyện núi đồi và thảo nguyên | Chingiz Aitmatov | Văn học nước ngoài | [giamilia-truyen-nui-doi-va-th-tsinghiz-aitomatop](https://archive.org/details/giamilia-truyen-nui-doi-va-th-tsinghiz-aitomatop) | CC BY-NC-ND 4.0 |
| 85 | Giáo Trình Hóa Học Môi Trường | PGS.TS. Đặng Đình Bạch, TS. Nguyễn Văn Hải | Giáo trình | [giao-trinh-hoa-hoc-moi-truong-dang-dinh-bach](https://archive.org/details/giao-trinh-hoa-hoc-moi-truong-dang-dinh-bach) | CC BY-NC-ND 4.0 |
| 86 | Giáo trình Hóa học hữu cơ | Phan Thanh Sơn Nam | Giáo trình | [giao-trinh-hoa-huu-co-phan-thanh-son-nam_compress](https://archive.org/details/giao-trinh-hoa-huu-co-phan-thanh-son-nam_compress) | CC BY-NC-ND 4.0 |
| 87 | Giáo Trình Triết Học Mác Lênin | — | Giáo trình | [giao-trinh-triet-hoc-mac-lenin](https://archive.org/details/giao-trinh-triet-hoc-mac-lenin) | CC BY-NC-ND 4.0 |
| 88 | Giáo trình Xác suất thống kê | Lê Văn Dũng (ĐH Sư phạm Đà Nẵng) | Giáo trình | [giao-trinh-xac-suat-thong-ke-le-van-dung-dhsp-dn](https://archive.org/details/giao-trinh-xac-suat-thong-ke-le-van-dung-dhsp-dn) | Chưa ghi |
| 89 | Giáo trình Tư tưởng Hồ Chí Minh | Hội đồng Trung ương chỉ đạo biên soạn giáo trình quốc gia | Giáo trình | [gtr.tutuonghcm](https://archive.org/details/gtr.tutuonghcm) | Chưa ghi |
| 90 | Hán Việt từ điển (bản đầy đủ, đẹp) | Đào Duy Anh | Ngôn ngữ | [hanviettudien-daoduyanh-bandep](https://archive.org/details/hanviettudien-daoduyanh-bandep) | CC BY-NC-ND 4.0 |
| 91 | How Philosophy Works - Hiểu Hết Về Triết Học | Marcus Weeks | Triết học – Tâm lý | [hieu-het-ve-triet-hoc](https://archive.org/details/hieu-het-ve-triet-hoc) | CC BY-NC-ND 4.0 |
| 92 | Họ đã nghĩ như thế | Nhiều tác giả (đệ tử phương Tây của Đức Phật) | Tôn giáo | [ho-da-nghi-nhu-the](https://archive.org/details/ho-da-nghi-nhu-the) | Chưa ghi |
| 93 | Hóa học đại cương 1 – Cấu tạo chất | Trần Thành Huế | Giáo trình | [hoa-hoc-dai-cuong-1-cau-tao-chat-tran-thanh-hue](https://archive.org/details/hoa-hoc-dai-cuong-1-cau-tao-chat-tran-thanh-hue) | CC BY-NC-ND 4.0 |
| 94 | Tạp chí Học tập – số 9 năm 1958 | Đảng Lao động Việt Nam | Tạp chí | [hoctap-9.1958](https://archive.org/details/hoctap-9.1958) | CC BY-NC 4.0 |
| 95 | Hỗn độn và hài hòa | Trịnh Xuân Thuận | Khoa học | [hon-don-va-hai-hoa-trinh-xuan-thuan](https://archive.org/details/hon-don-va-hai-hoa-trinh-xuan-thuan) | CC BY-NC-ND 4.0 |
| 96 | Kỹ Thuật An Toàn Trong phòng Thí Nghiệm Hoá Học | Trần Kim Tiến | Giáo trình | [ky_thuat_an_toan_trong_phong_thi_nghiem_hoa_hoc_ts_tran_kim_tien_2_806](https://archive.org/details/ky_thuat_an_toan_trong_phong_thi_nghiem_hoa_hoc_ts_tran_kim_tien_2_806) | CC BY-NC-ND 4.0 |
| 97 | Ông già Khốt-ta-bít | Lagin Lazar (Nguyễn Trường Tân dịch) | Thiếu nhi & cổ tích | [lagin-lazar-ong-gia-khottabut-nguyen-truong-tan-dich](https://archive.org/details/lagin-lazar-ong-gia-khottabut-nguyen-truong-tan-dich) | CC BY-NC-ND 4.0 |
| 98 | Lãng Du Trong Văn Hóa Việt Nam | Hữu Ngọc | Văn hóa – Nghệ thuật | [lang-du-trong-van-hoa-viet-nam](https://archive.org/details/lang-du-trong-van-hoa-viet-nam) | CC BY-NC-ND 4.0 |
| 99 | Lịch Sử Báo Chí Việt Nam 1865-1945 | Đỗ Quang Hưng - Nguyễn Thành - Dương Trung Quốc | Chính trị – Lịch sử | [lich-su-bao-chi-viet-nam-18651945-do-quang-hung-nguyen-thanh-duong-trung-quoc](https://archive.org/details/lich-su-bao-chi-viet-nam-18651945-do-quang-hung-nguyen-thanh-duong-trung-quoc) | CC BY-NC-ND 4.0 |
| 100 | Lịch Sử Trung Cận Đông | Nguyễn Thị Thư - Nguyễn Hồng Bích - Nguyễn Văn Sơn | Chính trị – Lịch sử | [lich-su-trung-can-dong-nguyen-thi-thu-nguyen-hong-bich-nguyen-van-son](https://archive.org/details/lich-su-trung-can-dong-nguyen-thi-thu-nguyen-hong-bich-nguyen-van-son) | CC BY-NC-ND 4.0 |
| 101 | Lịch Sử Văn Hóa Thế Giới Cổ Trung Đại | Lương Ninh | Chính trị – Lịch sử | [lich-su-van-hoa-the-gioi-luong-ninh](https://archive.org/details/lich-su-van-hoa-the-gioi-luong-ninh) | CC BY-NC-ND 4.0 |
| 102 | Lịch Sử Vật Lí Học | Đào Văn Phúc | Khoa học | [lich-su-vat-ly-hoc-dao-van-phuc](https://archive.org/details/lich-su-vat-ly-hoc-dao-van-phuc) | CC BY-NC-ND 4.0 |
| 103 | Lịch Sử Vương Quốc Thái Lan | Lê Văn Quang | Chính trị – Lịch sử | [lich-su-vuong-quoc-thai-lan-le-van-quang](https://archive.org/details/lich-su-vuong-quoc-thai-lan-le-van-quang) | CC BY-NC-ND 4.0 |
| 104 | Luyện Văn | Nguyễn Hiến Lê | Ngôn ngữ | [luyen-van-1-nguyen-hien-le](https://archive.org/details/luyen-van-1-nguyen-hien-le) | CC BY-NC-ND 4.0 |
| 105 | Matter ( DK Eyewitness Books) | Christopher Cooper | Khoa học | [matter-dk-eyewitness-books-by-christopher-cooper-z-lib.org](https://archive.org/details/matter-dk-eyewitness-books-by-christopher-cooper-z-lib.org) | CC BY-NC-ND 4.0 |
| 106 | Nghệ thuật viết luận văn | Michel Beaud | Kỹ năng | [nghe-thuat-viet-luan-van-michel-beaud](https://archive.org/details/nghe-thuat-viet-luan-van-michel-beaud) | CC BY-NC-ND 4.0 |
| 107 | Ngụ ngôn Aesop – Những câu chuyện bị lãng quên | Fiona Waters, Fulvio Testa | Thiếu nhi & cổ tích | [ngu-ngon-aesop-nhung-cau-chuyen-bi-lang-quen-fiona-waters-fulvio-testa_202506](https://archive.org/details/ngu-ngon-aesop-nhung-cau-chuyen-bi-lang-quen-fiona-waters-fulvio-testa_202506) | CC BY-NC-ND 4.0 |
| 108 | Người Việt - Phẩm Chất - Thói Hư Và Tật Xấu | Nhiều tác giả | Văn hóa – Nghệ thuật | [nguoi-viet-pham-chat-va-thoi-hu-tat-xau](https://archive.org/details/nguoi-viet-pham-chat-va-thoi-hu-tat-xau) | CC BY-NC-ND 4.0 |
| 109 | Nhà Thờ Công Giáo Ở Việt Nam Kiến Trúc - Lịch Sử | Nguyễn Nghị - Nguyễn Quốc Thái - Khổng Thành Ngọc - Hoàng Minh Thức | Văn hóa – Nghệ thuật | [nha-tho-cong-giao-oviet-nam-kien-truc-lich-su](https://archive.org/details/nha-tho-cong-giao-oviet-nam-kien-truc-lich-su) | CC BY-NC-ND 4.0 |
| 110 | Nhật ký Đặng Thùy Trâm | Đặng Thùy Trâm | Văn học VN | [nhat-ky_202203](https://archive.org/details/nhat-ky_202203) | CC BY-NC-ND 4.0 |
| 111 | Những cây thuốc và vị thuốc Việt Nam | Đỗ Tất Lợi | Khoa học | [nhung-cay-thuoc-va-vi-thuoc-vie-do-tat-loi](https://archive.org/details/nhung-cay-thuoc-va-vi-thuoc-vie-do-tat-loi) | CC BY-NC-ND 4.0 |
| 112 | Những người bạn từ trang sách | Roberto Piumini (Trần Ngọc Mai Thảo dịch) | Thiếu nhi & cổ tích | [nhung-nguoi-ban-tu-trang-sach-roberto-piumini](https://archive.org/details/nhung-nguoi-ban-tu-trang-sach-roberto-piumini) | Chưa ghi |
| 113 | Những người cùng thời | Nhiều tác giả | Văn học VN | [nhung-nguoi-cung-thoi](https://archive.org/details/nhung-nguoi-cung-thoi) | CC BY-NC-ND 4.0 |
| 114 | Những người sinh viên | Yuri Trifonov | Văn học nước ngoài | [nhung-nguoi-sinh-vien-iu-ri-tri-pho-nop](https://archive.org/details/nhung-nguoi-sinh-vien-iu-ri-tri-pho-nop) | CC BY-NC-ND 4.0 |
| 115 | Phần Lan – Ngôi sao phương bắc | Võ Xuân Quế | Chính trị – Lịch sử | [phan-lan-ngoi-sao-phuong-bac-vo-xuan-que](https://archive.org/details/phan-lan-ngoi-sao-phuong-bac-vo-xuan-que) | CC BY-NC-ND 4.0 |
| 116 | Phân Tích Định Lượng | Nguyễn Thị Thu Vân | Giáo trình | [phan-tich-dinh-luong-nguyen-thi-thu-van](https://archive.org/details/phan-tich-dinh-luong-nguyen-thi-thu-van) | CC BY-NC-ND 4.0 |
| 117 | Phân tích dữ liệu với R | Nguyễn Văn Tuấn | Giáo trình | [phan-tich-du-lieu-voi-r-nguyen-van-tuan](https://archive.org/details/phan-tich-du-lieu-voi-r-nguyen-van-tuan) | CC BY-NC-ND 4.0 |
| 118 | Phân tích tác phẩm văn học dân gian | Bùi Mạnh Nhị | Giáo trình | [phantichtacphamvanhocdangian_bmn](https://archive.org/details/phantichtacphamvanhocdangian_bmn) | Chưa ghi |
| 119 | Phê phán lý tính thuần túy | Immanuel Kant (Bùi Văn Nam Sơn dịch) | Triết học – Tâm lý | [phe-phan-ly-tinh-thuan-tuy-immanuel-kant](https://archive.org/details/phe-phan-ly-tinh-thuan-tuy-immanuel-kant) | CC BY-NC-ND 4.0 |
| 120 | 1984 | George Orwell | Văn học nước ngoài | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 121 | AQ chính truyện | Lỗ Tấn | Văn học nước ngoài | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 122 | Chúa ruồi | William Golding | Văn học nước ngoài | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 123 | Liêu Trai chí dị | Bồ Tùng Linh | Văn học nước ngoài | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 124 | Ngự lâm pháo thủ (toàn tập) | Alexandre Dumas | Văn học nước ngoài | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 125 | Truyện cổ Andersen | Hans Christian Andersen | Thiếu nhi & cổ tích | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 126 | Truyện cổ Grimm | Anh em nhà Grimm | Thiếu nhi & cổ tích | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 127 | Truyện ngụ ngôn Aesop | Aesop | Thiếu nhi & cổ tích | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 128 | Trại súc vật | George Orwell | Văn học nước ngoài | [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Phạm vi công cộng |
| 129 | Phương Pháp Nghiên Cứu Khoa Học Sức Khỏe | Phạm Văn Lình | Giáo trình | [phuong-phap-nghien-cuu-khoa-hoc-suc-khoe-pham-van-linh](https://archive.org/details/phuong-phap-nghien-cuu-khoa-hoc-suc-khoe-pham-van-linh) | CC BY-NC-ND 4.0 |
| 130 | Từ điển hình ảnh Anh - Việt | — | Ngôn ngữ | [picture-oxford-dictionary-english-vietnam](https://archive.org/details/picture-oxford-dictionary-english-vietnam) | CC BY-NC-ND 4.0 |
| 131 | Quá trình và thiết bị CNHH&TP. Tập 3: Truyền khối | Võ Văn Bang, Vũ Bá Minh | Giáo trình | [qua_trinh_va_thiet_bi_cong_nghe_hoa_hoc_va_thuc_pham_tap_3_truyen_khoi_1_3496](https://archive.org/details/qua_trinh_va_thiet_bi_cong_nghe_hoa_hoc_va_thuc_pham_tap_3_truyen_khoi_1_3496) | CC BY-NC-ND 4.0 |
| 132 | Quãng đời sau lưng | Trần Đức Phổ | Văn học VN | [quang-doi-sau-lung](https://archive.org/details/quang-doi-sau-lung) | CC BY-NC-ND 4.0 |
| 133 | Quang Học Sóng | Jean Marie Brebec | Giáo trình | [quang-hoc-song-jean-marie-brebec](https://archive.org/details/quang-hoc-song-jean-marie-brebec) | CC BY-NC-ND 4.0 |
| 134 | Cơ Sở Lý Thuyết Các Phản Ứng Hóa Học | Trần Thị Đà, Đặng Trần Phách | Giáo trình | [sa-ch-scan-co-so-ly-thuyet-cac-phan-ung-hoa-hoc-tran-thi-da-da-mo-khoa](https://archive.org/details/sa-ch-scan-co-so-ly-thuyet-cac-phan-ung-hoa-hoc-tran-thi-da-da-mo-khoa) | CC BY-NC-ND 4.0 |
| 135 | Kỹ Thuật Sản Xuất Vật Liệu Gốm Sứ | Đỗ Quang Minh | Giáo trình | [sa-ch-scan-ky-thuat-san-xuat-vat-lieu-gom-su-do-quang-minh-unlocked](https://archive.org/details/sa-ch-scan-ky-thuat-san-xuat-vat-lieu-gom-su-do-quang-minh-unlocked) | CC BY-NC-ND 4.0 |
| 136 | Phương Pháp Cô Lập Hợp Chất Hữu Cơ | Nguyễn Kim Phi Phụng | Giáo trình | [sa-ch-scan-phuong-phap-co-lap-hop-chat-huu-co-nguyen-kim-phi-phung-da-mo-khoa](https://archive.org/details/sa-ch-scan-phuong-phap-co-lap-hop-chat-huu-co-nguyen-kim-phi-phung-da-mo-khoa) | CC BY-NC-ND 4.0 |
| 137 | Sài Gòn - Chuyện Đời Của Phố | Phạm Công Luận | Chính trị – Lịch sử | [sai-gon-chuyen-doi-cua-pho-pham-cong-luan](https://archive.org/details/sai-gon-chuyen-doi-cua-pho-pham-cong-luan) | CC BY-NC-ND 4.0 |
| 138 | Số phận một con người (tập truyện) | Mikhail Sholokhov | Văn học nước ngoài | [so-phan-mot-con-nguoi-mikhail-sholokhov](https://archive.org/details/so-phan-mot-con-nguoi-mikhail-sholokhov) | CC BY-NC-ND 4.0 |
| 139 | Sơn lâm êm đềm | Lev Tolstoy | Văn học nước ngoài | [son-lam-em-dem-leon-tolstoi](https://archive.org/details/son-lam-em-dem-leon-tolstoi) | CC BY-NC-ND 4.0 |
| 140 | Sóng | Jean Marie Brebec | Giáo trình | [song-jean-marie-brebec](https://archive.org/details/song-jean-marie-brebec) | CC BY-NC-ND 4.0 |
| 141 | Đắc nhân tâm | Dale Carnegie | Kỹ năng | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 142 | Giai thoại và sấm kí Trạng Trình | Phạm Đan Quế | Văn học VN | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 143 | Mặt trận miền Tây vẫn yên tĩnh | Erich Maria Remarque | Văn học nước ngoài | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 144 | Tarzan of the Apes | Edgar Rice Burroughs | Văn học nước ngoài | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 145 | Thanh kiếm và lá chắn – Tập 1 | Vađim Kôgiepnhicốp | Văn học nước ngoài | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 146 | Thanh kiếm và lá chắn – Tập 2 | Vađim Kôgiepnhicốp | Văn học nước ngoài | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 147 | Thanh kiếm và lá chắn – Tập 3 | Vađim Kôgiepnhicốp | Văn học nước ngoài | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 148 | Thanh kiếm và lá chắn – Tập 4 | Vađim Kôgiepnhicốp | Văn học nước ngoài | Internet Archive, tải thủ công (không có mã mục) | Chưa ghi |
| 149 | 60 bài luận tiếng Anh thông dụng | Trần Văn Hải | Ngôn ngữ | [taisachmoi.com-60-bai-luan-tieng-anh-thong-dung](https://archive.org/details/taisachmoi.com-60-bai-luan-tieng-anh-thong-dung) | Chưa ghi |
| 150 | Tâm lý gia đình | Nguyễn Khắc Viện | Triết học – Tâm lý | [tam-ly-gia-dinh-nguyen-khac-vien](https://archive.org/details/tam-ly-gia-dinh-nguyen-khac-vien) | CC BY-NC-ND 4.0 |
| 151 | Thần Khúc | Dante Alighieri, Nguyễn Văn Hoàn (người dịch) | Văn học nước ngoài | [than-khuc](https://archive.org/details/than-khuc) | CC BY-NC-ND 4.0 |
| 152 | Thực Vật Dược | Trương Thị Đẹp | Giáo trình | [thuc-vat-duoc-truong-thi-dep](https://archive.org/details/thuc-vat-duoc-truong-thi-dep) | CC BY-NC-ND 4.0 |
| 153 | Tới hệ mặt trời xa lạ | Lê Toán | Khoa học | [toi-he-mat-troi-xa-la-le-toan](https://archive.org/details/toi-he-mat-troi-xa-la-le-toan) | CC BY-NC-ND 4.0 |
| 154 | Kiến và chim bồ câu | Lev Tolstoy | Thiếu nhi & cổ tích | [tolstoy-lev-kien-va-chim-bo-cau](https://archive.org/details/tolstoy-lev-kien-va-chim-bo-cau) | CC BY-NC-ND 4.0 |
| 155 | Tổng tập văn học Việt Nam – Tập 19 | Trung tâm Khoa học Xã hội và Nhân văn Quốc gia | Văn học VN | [tong-tap-van-hoc-viet-nam-19-ntg-2000](https://archive.org/details/tong-tap-van-hoc-viet-nam-19-ntg-2000) | CC BY-NC-ND 4.0 |
| 156 | Tổng tập văn học Việt Nam – Tập 20 | Trung tâm Khoa học Xã hội và Nhân văn Quốc gia | Văn học VN | [tong-tap-van-hoc-viet-nam-20-ntg-2000](https://archive.org/details/tong-tap-van-hoc-viet-nam-20-ntg-2000) | CC BY-NC-ND 4.0 |
| 157 | Tổng tập văn học Việt Nam – Tập 28 | Trung tâm Khoa học Xã hội và Nhân văn Quốc gia | Văn học VN | [tong-tap-van-hoc-viet-nam-28-ntg-2000](https://archive.org/details/tong-tap-van-hoc-viet-nam-28-ntg-2000) | CC BY-NC-ND 4.0 |
| 158 | Truyện Kể Về 109 Nguyên Tố Hóa Học | Trần Ngọc Mai | Khoa học | [truyen-ke-ve-109-nguyen-to-hoa-hoc](https://archive.org/details/truyen-ke-ve-109-nguyen-to-hoa-hoc) | CC BY-NC-ND 4.0 |
| 159 | Truyện Tây Bắc | Tô Hoài | Văn học VN | [truyen-tay-bac](https://archive.org/details/truyen-tay-bac) | CC BY-NC-ND 4.0 |
| 160 | Truyền Thuyết Thần Thoại Trung Quốc | Trần Liên Sơn, Ngô Thị Soa (người dịch) | Văn hóa – Nghệ thuật | [truyen-thuyet-than-thoai-trung-quoc-tran-lien-son](https://archive.org/details/truyen-thuyet-than-thoai-trung-quoc-tran-lien-son) | CC BY-NC-ND 4.0 |
| 161 | Tư bản (Quyển I) | Karl Marx | Chính trị – Lịch sử | [tu-ban-quyen-1](https://archive.org/details/tu-ban-quyen-1) | Phạm vi công cộng |
| 162 | Từ điển hư từ Hán ngữ cổ đại và hiện đại | Trần Văn Chánh | Ngôn ngữ | [tu-dien-hu-tu-han-ngu-co-dai-va-hien-dai-tran-van-chanh](https://archive.org/details/tu-dien-hu-tu-han-ngu-co-dai-va-hien-dai-tran-van-chanh) | CC BY-NC-ND 4.0 |
| 163 | Từ Điển Pháp - Việt | Viện Ngôn Ngữ Học | Ngôn ngữ | [tu-dien-phap-viet-vien-ngon-ngu-hoc](https://archive.org/details/tu-dien-phap-viet-vien-ngon-ngu-hoc) | CC BY-NC-ND 4.0 |
| 164 | Từ điển Việt - Hoa | Lâm Hòa Chiếm, Xuân Huy | Ngôn ngữ | [tu-dien-tieng-hoa-lam-hoa-chiem](https://archive.org/details/tu-dien-tieng-hoa-lam-hoa-chiem) | CC BY-NC-ND 4.0 |
| 165 | Từ điển tiếng Việt (Từ điển Hoàng Phê) | Hoàng Phê (chủ biên) | Ngôn ngữ | [tu-dien-tieng-viet-vien-ngon-ngu-hoc](https://archive.org/details/tu-dien-tieng-viet-vien-ngon-ngu-hoc) | CC BY-NC-ND 4.0 |
| 166 | Từ Điển Trái Nghĩa Đồng Nghĩa Tiếng Việt | Dương Kỳ Đức, Vu Quang Hao | Ngôn ngữ | [tu-dien-trai-nghia-dong-nghia-tieng-viet-duong-ky-duc-vu-quang-hao](https://archive.org/details/tu-dien-trai-nghia-dong-nghia-tieng-viet-duong-ky-duc-vu-quang-hao) | CC BY-NC-ND 4.0 |
| 167 | Từ Điển Truyện Kiều | Đào Duy Anh | Ngôn ngữ | [tu-dien-truyen-kieu-dao-duy-anh](https://archive.org/details/tu-dien-truyen-kieu-dao-duy-anh) | CC BY-NC-ND 4.0 |
| 168 | Tự Học Một Nhu Cầu Của Thời Đại | Nguyễn Hiến Lê | Kỹ năng | [tu-hoc-mot-nhu-cau-thoi-dai-nguyen-hien-le](https://archive.org/details/tu-hoc-mot-nhu-cau-thoi-dai-nguyen-hien-le) | CC BY-NC-ND 4.0 |
| 169 | Tự học tốc ký | Nguyễn Hạnh | Kỹ năng | [tu-hoc-toc-ky-nguyen-hanh](https://archive.org/details/tu-hoc-toc-ky-nguyen-hanh) | CC BY-NC-ND 4.0 |
| 170 | Sổ tay chuyên ngành cơ điện tử | — | Giáo trình | [tu-sa-ch-nha-t-nghe-tinh-chuye-n-nga-nh-co-d-ie-n-tu](https://archive.org/details/tu-sa-ch-nha-t-nghe-tinh-chuye-n-nga-nh-co-d-ie-n-tu) | CC BY-NC-ND 4.0 |
| 171 | Tục ngữ, ca dao Việt Nam - Tuyển chọn | ThS. Bùi Văn Vượng, Huy Linh (Sưu tầm, tuyển chọn) | Văn học VN | [tuc-ngu-ca-dao-viet-nam-tuyen-chon-bui-van-vuong](https://archive.org/details/tuc-ngu-ca-dao-viet-nam-tuyen-chon-bui-van-vuong) | CC BY-NC-ND 4.0 |
| 172 | Tuyển Tập Thành Ngữ Tục Ngữ Ca Dao Việt - Anh Thông Dụng | Nguyễn Đình Hùng | Ngôn ngữ | [tuyen-tap-thanh-ngu-tuc-ngu-ca-dao-viet-anh](https://archive.org/details/tuyen-tap-thanh-ngu-tuc-ngu-ca-dao-viet-anh) | CC BY-NC-ND 4.0 |
| 173 | Tuyển tập truyện ngắn Nguyễn Công Hoan | Nguyễn Công Hoan | Văn học VN | [tuyen-tap-truyen-ngan-nguyen-cong-hoan](https://archive.org/details/tuyen-tap-truyen-ngan-nguyen-cong-hoan) | Chưa ghi |
| 174 | Văn Hóa Tôn Giáo Tín Ngưỡng Việt Nam | Đỗ Trinh Huệ | Văn hóa – Nghệ thuật | [van-hoa-ton-giao-tin-nguong-viet-nam](https://archive.org/details/van-hoa-ton-giao-tin-nguong-viet-nam) | CC BY-NC-ND 4.0 |
| 175 | Văn học phương Tây | — | Văn học nước ngoài | [van-hoc-phuong-tay](https://archive.org/details/van-hoc-phuong-tay) | CC BY-NC-ND 4.0 |
| 176 | Văn minh vật chất của người Việt | Phan Cẩm Thượng | Văn hóa – Nghệ thuật | [van-minh-vat-chat-cua-nguoi-viet-phan-cam-thuong](https://archive.org/details/van-minh-vat-chat-cua-nguoi-viet-phan-cam-thuong) | CC BY-NC-ND 4.0 |
| 177 | Văn học và Tuổi trẻ – số 01/2023 | Viện Nghiên cứu Sách và Học liệu giáo dục | Tạp chí | [vhtt-so-01-2023](https://archive.org/details/vhtt-so-01-2023) | CC BY-NC-ND 4.0 |
| 178 | Việt Nam thời Pháp đô hộ | Nguyễn Thế Anh | Chính trị – Lịch sử | [vietnam-thoi-phap-do-ho-nguyen-the-anh-1970](https://archive.org/details/vietnam-thoi-phap-do-ho-nguyen-the-anh-1970) | CC BY-NC-ND 4.0 |
| 179 | Vương Dương Minh | Trần Trọng Kim | Triết học – Tâm lý | [vuong-duong-minh](https://archive.org/details/vuong-duong-minh) | CC BY-NC-ND 4.0 |

---

<a id="02-thiet-ke-trien-khai-kiem-thu"></a>

## 02. Thiết kế, triển khai, kiểm thử
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng, không thuộc kế hoạch tuần 5, 6, 7 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.

### 1. Yêu cầu

Đưa các đầu sách đã tải từ Archive.org (179 tệp PDF, khoảng 5,0 GB, đưa lên làm hai đợt) lên trang Thư viện của web thật, lưu trên máy chủ của nhóm, hiển thị **tên sách và trang bìa**.

### 2. Cách làm

| Việc | Cách làm | Mã |
|---|---|---|
| Lập danh mục | Đọc thông tin mục từ API công khai của Archive.org, gộp với phần nhập tay (tên có dấu, thể loại), tính SHA-256 và dung lượng, đặt mã sách ASCII | `scripts/prepare_library.py`, `scripts/data/thu-vien-*.json` |
| Ảnh bìa | Vẽ trang 1 của PDF thành JPEG bằng bộ đọc PDF có sẵn của Windows; sách lỗi thì vẽ bìa thay thế có tên sách. 179/179 sách vẽ được từ PDF | `scripts/render_library_covers.ps1` |
| Nạp lên máy chủ | Chép thư mục chuẩn bị lên máy chủ, kiểm SHA-256 từng tệp, đặt PDF vào `library/books/` (không công khai), bìa vào `uploads/library/`, ghi danh mục vào CSDL; chạy lại được, có `--dry-run` và `--remove` | `scripts/import_library.py` |
| Quyền truy cập | Danh mục đọc được khi đã đăng nhập, không ghi qua `/api/doc`. PDF tải qua `/api/files/library/<mã>.pdf`: API kiểm tra đăng nhập rồi nhờ nginx phát tệp (`X-Accel-Redirect`, hỗ trợ đọc từng trang, không nạp cả tệp vào bộ nhớ API). Không có đường dẫn công khai tới PDF | `server/studytask_api.py`, `deploy/nginx-studytask.conf`, `deploy/deploy.sh` |
| Giao diện | Trang Thư viện chỉ còn kho sách điện tử: lưới bìa, tên sách, tác giả, thể loại, số trang; tìm không cần gõ dấu; lọc thể loại; sắp xếp; chi tiết kèm nguồn, giấy phép, nút Đọc trực tuyến và Tải về. Mục "Liên kết & nguồn tham khảo" đã gỡ theo yêu cầu của Thanh Vui (19/11/2026) | `pages/LibraryBooks.js`, `pages/Library.js`, `utils/library.js` |

### 3. Kiểm thử đã chạy (19/11/2026, trên máy cá nhân)

| Lệnh | Kết quả |
|---|---|
| `npm run test:logic` | Đạt (đợt 1: 128/128; đợt 2 chạy `node --test tests/logic.test.mjs`: 113/113). Có 5 nhóm kiểm tra cho thư viện: tìm không dấu, lọc, sắp xếp, dung lượng, liên kết nguồn |
| `python tests/server/test_library_books.py` | KẾT QUẢ: ĐẠT (nạp, chạy lại, sai SHA-256 bị dừng, quyền đọc, không lộ tệp, tải qua API, gỡ sách) |
| Toàn bộ `tests/server/test_*.py` và `test_submit.sh` | Đạt |
| Chạy thử giao diện với 37 sách thật (dữ liệu thử cục bộ) | Hiện bìa và tên, tìm "dac nhan" ra "Đắc nhân tâm", mở chi tiết, tải về nhận đúng PDF (`%PDF`, 2.589.665 byte) |

Ảnh: `bang-chung/2026-11-19/thu-vien-kho-sach-luoi-bia.jpg`, `bang-chung/2026-11-19/thu-vien-chi-tiet-sach-nguon-ban-quyen.jpg`.

### 5. Biên bản triển khai lên máy chủ thật (19/11/2026)

Máy chủ `192.168.2.187`, tài khoản `studytask`, dữ liệu `/var/lib/studytask`.

1. **Sao lưu CSDL** trước khi làm: `~/loadtest/backup-truoc-thu-vien-sach-2026-11-19.db` (`quick_check` = ok, 1.031 tài khoản, 2.301 bản ghi).
2. **Gói mã** đóng bằng `git archive` từ nhánh `feat/ngoai-ke-hoach-thu-vien-sach-archive`, chép lên `~/deploy-1119`; hash `studytask_api.py` bản chép = bản trong git (`97305fccf4f65c2b`).
3. **Chép sách**: `tar` qua `ssh` với `ionice -c3 nice -n 19`, 70 tệp PDF + 71 tệp bìa (gồm `pages.json`), 2,2 GB, khoảng 31 giây; ổ gốc từ 8,2 GB lên 11 GB trên 295 GB.
4. **Nạp danh mục** bằng `scripts/import_library.py --move` (ưu tiên I/O thấp): kiểm SHA-256 cả 70 tệp đều khớp danh mục, 70 sách vào danh mục. `library/books` quyền 755, tệp 644.
5. **Đợt 2 (109 sách thêm):** sao lưu CSDL `~/loadtest/backup-truoc-thu-vien-dot2-2026-11-19.db` (`quick_check` = ok, 2.372 bản ghi); chép 110 PDF mới (2,8 GB) và bìa bằng `scp`; `import_library.py --dry-run` rồi `--move`: kiểm SHA-256 và nạp, danh mục 179 sách; gỡ mục cũ `01-nhung-cuoc-chinh-phuc-ky-dieu` (đã tách thành 9 tập). Kiểm lại: 179 bản ghi `libraryBooks`, 179 PDF quyền 644 (5,0 GB), 179 bìa, sách nào cũng có bìa và số trang; ổ gốc 14 GB trên 295 GB.
6. **Cài API và nginx** bằng `sudo bash deploy/deploy.sh` trong `~/deploy-1119` (gói từ commit `bb03af2`), do Trương Thanh Vui chạy (cần mật khẩu `sudo`; lần gõ đầu thừa dấu chấm thành `deploy.sh.` nên báo "No such file", gõ lại đúng thì chạy được). Kiểm lại: `studytask-api` và `nginx` đang chạy (active); hash `studytask_api.py` đang chạy = bản trong git (`97305fccf4f65c2b`); `pages/Library.js` đang phục vụ = bản mới (`5d540a6780d98a32`, đã bỏ mục "Liên kết & nguồn tham khảo"); cấu hình nginx có vị trí nội bộ `/_library/`.
7. **Kiểm tra sau triển khai (19/11/2026, từ máy chủ qua tên miền thật):** trang chủ `200`; ảnh bìa `/uploads/library/<mã>.jpg` `200 image/jpeg`; tải PDF khi chưa đăng nhập `401`; gọi thẳng `/_library/<tệp>` `404` (nginx chặn vì là vị trí nội bộ). Thanh Vui mở thử link sách trong cửa sổ ẩn danh: bị chặn đúng nhưng hiện JSON thô `{"error": …"unauthenticated"…}` → đã sửa ở mục 8.
8. **Sửa thông báo khi mở link sách chưa đăng nhập:** khi trình duyệt mở thẳng `/api/files/library/<mã>.pdf` (gửi `Accept: text/html`), API trả trang báo lỗi tiếng Việt "Cần đăng nhập để đọc sách" có nút Đăng nhập (mã `401` giữ nguyên); sách không có thì trang "Không tìm thấy sách" (`404`). Ứng dụng web vẫn nhận JSON như cũ. Thêm 3 kiểm tra vào `tests/server/test_library_books.py` (đạt); toàn bộ `tests/server/test_*.py` đạt. Kết quả cài lên máy chủ: `[điền sau khi chạy deploy.sh lần 2]`.

**Quay lại:** `scripts/import_library.py --remove` gỡ danh mục, PDF và bìa do script nạp; cài lại bản `master` bằng `deploy.sh` để bỏ phần API/nginx mới. CSDL chỉ thêm các bản ghi `libraryBooks` nên không cần khôi phục bản sao lưu.

### 6. Giới hạn đã biết

- Bìa là trang 1 của PDF; với vài sách trang 1 là trang bìa do Archive thêm hoặc bìa quét mờ, chưa chọn lại từng sách.
- Tên có dấu, tác giả, thể loại nhập tay cho 179 sách (đợt 2 đọc thêm tên và tác giả từ Archive, chỉ sửa tay khi thiếu dấu hoặc ghi sai); một số thông tin tác giả/dịch giả có thể chưa đầy đủ (ví dụ "Thiện ác đấu tranh", "Cổ tích Việt Nam bằng thơ" chưa rõ tác giả).
- Chưa đo tải khi nhiều người cùng tải các PDF lớn (lớn nhất 205 MB) qua Cloudflare Tunnel; chưa thử đọc trực tuyến trên điện thoại.
- **Bản sao lưu PDF:** PDF nằm ngoài CSDL nên bản sao lưu CSDL không chứa sách. Bản gốc còn ở `E:\sach` trên máy cá nhân; máy chủ chưa có bản sao lưu riêng của thư mục `library/` (ổ đĩa máy chủ từng báo lỗi đọc tại LBA 705216 trong kiểm tra SMART tuần 7).

---

<a id="03-luu-y-khi-ghi-vao-bao-cao-tong-quat"></a>

## 03. Lưu ý khi ghi nhận vào báo cáo tổng quát
> **NGOÀI KẾ HOẠCH CỦA NHÓM.** Phần việc này do Trương Thanh Vui làm riêng, không thuộc kế hoạch tuần 5, 6, 7 và không tính vào khối lượng các việc theo kế hoạch của nhóm. Đọc để hiểu một phần việc riêng, không dùng để đánh giá tiến độ kế hoạch.
> **Đã cũ (21/11/2026):** số liệu dưới đây là trạng thái 179 sách ngày 19/11. Sau các lần rà soát 21/11 kho có 262 sách tiếng Việt chữ quốc ngữ, xem [06](#06-ra-soat-sach-doc-duoc) và [05](05-danh-sach-sach.md).

### A. Những điều cần giữ khi viết báo cáo tổng quát sau này

1. **Ghi đúng loại việc: ngoài kế hoạch.** Không tính vào khối lượng, tiến độ hoặc "đã hoàn thành" của các việc theo kế hoạch tuần 5, 6, 7. Ghi ở phần việc làm thêm, tách khỏi bảng việc theo kế hoạch.
2. **Ghi nguồn đầy đủ.** Mọi chỗ nhắc đến sách phải ghi "Nguồn: Internet Archive (archive.org)" và kèm mã mục khi nói đến từng sách; liệt kê trang tìm kiếm tham khảo ở phần tài liệu tham khảo (xem 01, mục 1 và 2). Không trình bày sách như sản phẩm của nhóm.
3. **Không viết "đã có bản quyền" hoặc "miễn phí tự do".** 33 trên 179 sách chưa ghi giấy phép trên trang nguồn, 123 sách giấy phép CC BY-NC-ND (chỉ phi thương mại, không chỉnh sửa), 8 sách tải thủ công chưa có mã mục và chưa biết giấy phép. Câu an toàn: "sách lấy từ Internet Archive, chỉ dành cho người dùng đã đăng nhập, dùng cho học tập, chưa rà soát đầy đủ bản quyền".
4. **Số liệu dùng thống nhất** (tránh đếm trùng): **179 sách, đều từ Archive.org** (171 sách có mã mục thuộc 147 mục + 8 sách tải thủ công không có mã mục), **khoảng 5,0 GB** (5094 MB), 13 thể loại, bìa lấy từ trang 1 của PDF, đưa lên hai đợt (70 + 109). Đừng viết "179 mục Archive" (chỉ có 147 mục có mã; 8 sách không có mã).
5. **Phạm vi kỹ thuật phải nêu đúng:** PDF không nằm ở địa chỉ công khai (chỉ tải khi đăng nhập); PDF **không** nằm trong git và **không** nằm trong bản sao lưu CSDL.
6. **Những việc chưa làm cần ghi là chưa làm** (không viết như đã xong): rà giấy phép từng sách, bổ sung đường dẫn nguồn cho 8 sách tải thủ công, đo tải khi nhiều người tải tệp lớn, sao lưu riêng thư mục sách, đọc thử trên điện thoại.
7. **Rủi ro cần để lại trong báo cáo:** bản quyền (mục 3 ở 01), dung lượng ổ đĩa máy chủ tăng thêm khoảng 5,0 GB và ổ đĩa từng báo lỗi đọc (SMART tuần 7), mã đã chạy trên máy chủ thật trước khi PR được Approve.
8. **Việc này nên xin ý kiến giảng viên hướng dẫn** trước khi mở rộng hoặc công bố công khai (kèm câu hỏi: có nên giữ sách chưa rõ giấy phép trên hệ thống không).
9. **Cách tái hiện số liệu:** `python scripts/prepare_library.py --src E:\sach --staging <thư mục> --offline` ghi lại danh mục; trên máy chủ: `SELECT COUNT(*) FROM docs WHERE col='libraryBooks'` phải ra 179.

### B. Đoạn dán vào báo cáo tuần (phần việc ngoài kế hoạch)

> **Ngoài kế hoạch của nhóm (Trương Thanh Vui làm riêng, không tính vào khối lượng kế hoạch tuần 7).** Bổ sung kho sách điện tử cho trang Thư viện: 179 đầu sách (khoảng 5,0 GB) lấy từ Internet Archive, lưu trên máy chủ, hiển thị tên sách và trang bìa, tìm không cần gõ dấu, đọc và tải PDF khi đã đăng nhập. Mỗi sách ghi nguồn (mã mục Archive.org) và giấy phép theo trang nguồn. Nguồn tìm sách: https://archive.org/search?tab=texts&query=T%C3%A1c+ph%E1%BA%A9m+v%C4%83n+h%E1%BB%8Dc&page=3 (tham khảo ngày 19/11/2026). Trang Thư viện bỏ mục liên kết ngoài, chỉ còn kho sách. Kiểm thử: kiểm thử logic đạt, `tests/server/test_library_books.py` đạt. Chưa làm: rà giấy phép từng sách (33/179 chưa ghi giấy phép), bổ sung đường dẫn nguồn cho 8 sách tải thủ công, đo tải khi tải tệp lớn, sao lưu riêng thư mục sách. Chi tiết: `docs/ngoai-ke-hoach/thu-vien-sach/`.

---

<a id="04-ra-soat-ban-quyen-21-11"></a>

## 04. Rà soát bản quyền kho sách (21/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM – KHÔNG THUỘC TUẦN NÀO.** Phần rà soát này do Trương Thanh Vui làm riêng ngày 21/11/2026, sau khi nhóm đã hoàn tất báo cáo tuần. Không thuộc kế hoạch tuần 5, 6, 7, không tính vào khối lượng của nhóm và **không cần đưa vào báo cáo tuần** (việc phụ, mức độ quan trọng thấp). Tài liệu chỉ để lưu vết vì sao sách được giữ hoặc gỡ.
> **Đã cũ:** số liệu 255 sách ở đây là kết quả đợt 2. Lần rà soát 3 (sách tiếng Việt đọc được, 262 sách) ở [06](#06-ra-soat-sach-doc-duoc).

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Opus 5.5). Thay cho số liệu 179 sách ở 01–03 (các tệp đó giữ nguyên làm lịch sử).

### 1. Kết quả

| | Số sách |
|---|---|
| Trước rà soát (19/11) | 179 |
| Đợt 1 (sáng 21/11): gỡ sách trang nguồn không ghi giấy phép và sách tải tay | −33 |
| Đợt 1: thêm sách Hán Nôm / quốc ngữ in trước 1945 (Public Domain Mark) | +50 |
| Sau đợt 1 | 196 |
| Đợt 2 (chiều 21/11): gỡ sách có nguy cơ (mục 3) | −134 |
| Đợt 2: thêm sách mới an toàn (mục 2) | +193 |
| **Hiện tại** | **255** (tất cả tiếng Việt, tất cả có giấy phép hoặc căn cứ ghi rõ, 24.2 GB) |

Theo nhóm nguồn:

| Nhóm | Số sách |
|---|---|
| Sách Nôm cổ (phạm vi công cộng) | 107 |
| Bộ sưu tập Hoàng Xuân Hãn – BULAC | 62 |
| Sách cổ Hán Nôm và quốc ngữ (phạm vi công cộng) | 50 |
| Sách quốc ngữ trước 1951 | 24 |
| Giữ lại từ kho cũ (có căn cứ riêng) | 12 |

Theo giấy phép / căn cứ hiển thị:

| Giấy phép | Số sách |
|---|---|
| Phạm vi công cộng (Public Domain Mark 1.0) | 167 |
| CC BY-NC 4.0 (ghi nguồn, phi thương mại) | 62 |
| CC BY-NC-ND 4.0 (ghi nguồn, phi thương mại, không phái sinh) | 15 |
| Hết thời hạn bảo hộ quyền tác giả (phạm vi công cộng theo Luật Sở hữu trí tuệ Việt Nam) | 6 |
| CC BY-NC-ND 3.0 (ghi nguồn, phi thương mại, không phái sinh) | 3 |
| CC BY-SA 4.0 (ghi nguồn, chia sẻ tương tự) | 1 |
| Phạm vi công cộng (tuyên bố từ bỏ bản quyền kiểu cũ của Creative Commons) | 1 |

Theo thể loại: Văn học VN 122, Tôn giáo 56, Chính trị – Lịch sử 31, Ngôn ngữ 24, Triết học – Tâm lý 10, Khoa học 10, Nghệ thuật 2.

### 2. Tiêu chí giữ / thêm sách

Căn cứ: Điều 27 Luật Sở hữu trí tuệ (quyền tác giả bảo hộ suốt đời tác giả + 50 năm; tác phẩm khuyết danh, tác phẩm của tổ chức: 75 năm từ khi công bố). Nhãn giấy phép trên Archive.org do người đăng tự chọn nên **không tự động tin** với sách hiện đại. Một sách được giữ khi thuộc một trong các trường hợp:

1. **Sách in cổ (Hán Nôm, quốc ngữ) trước thế kỷ 20 / trước 1945**, tác giả mất từ lâu: phạm vi công cộng. Phần lớn do Quỹ Bảo tồn chữ Nôm (Nôm Preservation Foundation) và các thư viện quét, Archive ghi Public Domain Mark 1.0.
2. **Bộ sưu tập Hoàng Xuân Hãn của thư viện BULAC (Paris)**: chính đơn vị lưu giữ công bố theo CC BY-NC 4.0 (ghi nguồn, phi thương mại) – phù hợp vì StudyTask dùng phi lợi nhuận, chỉ người đăng nhập mới đọc.
3. **Ấn phẩm quốc ngữ trước 1951**: khuyết danh / báo chí / sách của cơ quan đã quá 75 năm, hoặc tác giả (và dịch giả) mất trước 1976.
4. **Tác giả hoặc đơn vị giữ quyền tự phát hành** miễn phí kèm giấy phép (Bible Lessons International – Bob Utley; Bob Goethe).
5. **Tác giả mất trước 1976** (ví dụ Trần Trọng Kim, mất 1953).

Mỗi sách có trường `rightsNote` (căn cứ) trong `scripts/data/thu-vien-sach.json`; trang Thư viện hiện dòng "Căn cứ: …" trong khung chi tiết sách (cần chạy `deploy.sh` để giao diện mới có hiệu lực).

Quy định kỹ thuật: lý do gỡ ghi ở trường `exclude` của `scripts/data/thu-vien-overrides.json`; `scripts/prepare_library.py` bỏ các mục đó và in số lượng. Chỉ nhận PDF ≤ 400 MB để tiết kiệm ổ đĩa máy chủ. Mỗi tệp tải về đối chiếu SHA-1 với Archive.org.

#### Nguồn đã xem nhưng KHÔNG nhận

- Bộ "Linh Sơn Đại Tạng Kinh" trên Archive: người đăng ghi tự sưu tầm PDF, không phải chủ sở hữu quyền.
- Sách ghi CC0 do tài khoản mang tên tác giả Nguyễn Đông Hưng đăng: không xác minh được là chính tác giả.
- Sách giáo khoa hiện hành gắn nhãn CC0 / phạm vi công cộng: là ấn phẩm của nhà xuất bản còn thời hạn bảo hộ.
- Tài liệu không phải tiếng Việt (MePKC, Chinese Language Seed, hồ sơ "Captured Vietnamese Records" là ảnh tài liệu rời).

### 3. Sách đã gỡ ở đợt 2 (134 sách thuộc 117 mục Archive.org)

Tệp PDF và bìa đã chuyển vào `/var/lib/studytask/library/removed/<thời điểm>/` trên máy chủ (kèm `danh-muc-da-go.json`), khôi phục được; có thể xóa hẳn sau khi nhóm đồng ý. **Cập nhật 30/11/2026:** đã xóa hẳn theo việc 1 tuần 9, không khôi phục được từ máy chủ ([biên bản 16](../../van-hanh/trien-khai-may-chu.md#16-bien-ban-viec-1-tuan-9)).

**Bản quét sách/tạp chí xuất bản sau 1975 của nhà xuất bản; nhãn giấy phép do người đăng tự chọn, không có căn cứ người đăng là chủ sở hữu quyền.** (76 mục)

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [01-nhung-cuoc-chinh-phuc-ky-dieu](https://archive.org/details/01-nhung-cuoc-chinh-phuc-ky-dieu) | Tủ sách em yêu khoa học |
| [2025-vhtt-thang-10](https://archive.org/details/2025-vhtt-thang-10) | 2025 VHTT Thang 10 |
| [2026-vhtt-so-thang-3](https://archive.org/details/2026-vhtt-so-thang-3) | 2026 VHTT So Thang 3 |
| [2160019.pdf-file](https://archive.org/details/2160019.pdf-file) | Đối xứng phân tử và ứng dụng lý thuyết nhóm trong hóa học |
| [2266952.pdf](https://archive.org/details/2266952.pdf) | Hóa học xanh trong tổng hợp hữu cơ. Tập 1 (Xúc tác xanh và dung môi xanh) |
| [ChuyenCoTichVeCacChangHiepSi](https://archive.org/details/ChuyenCoTichVeCacChangHiepSi) | Chuyen co tich ve cac chang hiep si |
| [bag_tr_cuu_q_trih_co_hoc_truyen_nhiet_truyen_4088](https://archive.org/details/bag_tr_cuu_q_trih_co_hoc_truyen_nhiet_truyen_4088) | Bảng tra cứu quá trình cơ học truyền nhiệt – truyền khối |
| [bai-tap-hoa-dai-cuong](https://archive.org/details/bai-tap-hoa-dai-cuong) | Bài tập hóa đại cương (có lời giải) |
| [baitaphoahuuco_phanthanhsonnam_2_5212](https://archive.org/details/baitaphoahuuco_phanthanhsonnam_2_5212) | Bài Tập Hóa Hữu Cơ |
| [bautroituoitho.-vn](https://archive.org/details/bautroituoitho.-vn) | Bầu trời tuổi thơ |
| [ben-nghe-xua-son-nam](https://archive.org/details/ben-nghe-xua-son-nam) | Ben Nghe Xua |
| [cac-phuong-phap-phan-tich-cong-cu-trong-hoa-hoc-hien-dai-ho-viet-quy](https://archive.org/details/cac-phuong-phap-phan-tich-cong-cu-trong-hoa-hoc-hien-dai-ho-viet-quy) | Các phương pháp phân tích công cụ trong Hoá học hiện đại |
| [cau-chuyen-khoa-hoc-nguyen-van-tuan](https://archive.org/details/cau-chuyen-khoa-hoc-nguyen-van-tuan) | Câu Chuyện Khoa Học Nguyễn Văn Tuấn |
| [cau-tao-chat](https://archive.org/details/cau-tao-chat) | Cấu Tạo Chất đại cương |
| [chinh-tri-binh-dan-ban-moi-2018-pham-doan-trang](https://archive.org/details/chinh-tri-binh-dan-ban-moi-2018-pham-doan-trang) | Chinh Tri Binh Dan Ban Moi 2018 Pham Doan Trang |
| [co-tich-viet-nam-bang-tho](https://archive.org/details/co-tich-viet-nam-bang-tho) | Co Tich Viet Nam Bang Tho |
| [co_so_ly_thuyet_6699](https://archive.org/details/co_so_ly_thuyet_6699) | Cơ Sở Lí Thuyết Các Quá Trình Hóa Học |
| [con-rong-viet-nam-bao-dai-full](https://archive.org/details/con-rong-viet-nam-bao-dai-full) | Con Rồng Việt Nam |
| [cong-nghe-san-xuat-gom-su-nguyen-van-dung](https://archive.org/details/cong-nghe-san-xuat-gom-su-nguyen-van-dung) | Công Nghệ Sản Xuất Gốm Sứ |
| [dat-diu-ve-thuo-au-tho-nguyen-chan-hung](https://archive.org/details/dat-diu-ve-thuo-au-tho-nguyen-chan-hung) |  Dắt dìu về thuở ấu thơ  |
| [dau-an-khoi-dong-van-hoa-viet-le-minh-quoc](https://archive.org/details/dau-an-khoi-dong-van-hoa-viet-le-minh-quoc) | Dấu ấn khơi dòng văn hóa Việt |
| [file_goc_778257](https://archive.org/details/file_goc_778257) | Phương pháp luận nghiên cứu khoa học |
| [giao-trinh-hoa-hoc-moi-truong-dang-dinh-bach](https://archive.org/details/giao-trinh-hoa-hoc-moi-truong-dang-dinh-bach) | Giáo Trình Hóa Học Môi Trường  |
| [giao-trinh-hoa-huu-co-phan-thanh-son-nam_compress](https://archive.org/details/giao-trinh-hoa-huu-co-phan-thanh-son-nam_compress) | Giáo trình Hóa học hữu cơ |
| [giao-trinh-triet-hoc-mac-lenin](https://archive.org/details/giao-trinh-triet-hoc-mac-lenin) | Giáo Trình Triết Học Mác Lênin |
| [hanviettudien-daoduyanh-bandep](https://archive.org/details/hanviettudien-daoduyanh-bandep) | Hán Việt từ điển (bản đầy đủ, đẹp) |
| [hoa-hoc-dai-cuong-1-cau-tao-chat-tran-thanh-hue](https://archive.org/details/hoa-hoc-dai-cuong-1-cau-tao-chat-tran-thanh-hue) | Hoa Hoc Dai Cuong 1 Cau Tao Chat |
| [hoctap-9.1958](https://archive.org/details/hoctap-9.1958) | Tạp chí Học tập, số 9, năm 1958 |
| [hon-don-va-hai-hoa-trinh-xuan-thuan](https://archive.org/details/hon-don-va-hai-hoa-trinh-xuan-thuan) | Hỗn độn và hài hòa |
| [ky_thuat_an_toan_trong_phong_thi_nghiem_hoa_hoc_ts_tran_kim_tien_2_806](https://archive.org/details/ky_thuat_an_toan_trong_phong_thi_nghiem_hoa_hoc_ts_tran_kim_tien_2_806) | Kỹ Thuật An Toàn Trong phòng Thí Nghiệm Hoá Học |
| [lang-du-trong-van-hoa-viet-nam](https://archive.org/details/lang-du-trong-van-hoa-viet-nam) | Lãng Du Trong Văn Hóa Việt Nam |
| [lich-su-bao-chi-viet-nam-18651945-do-quang-hung-nguyen-thanh-duong-trung-quoc](https://archive.org/details/lich-su-bao-chi-viet-nam-18651945-do-quang-hung-nguyen-thanh-duong-trung-quoc) | Lịch Sử Báo Chí Việt Nam 1865-1945 |
| [lich-su-trung-can-dong-nguyen-thi-thu-nguyen-hong-bich-nguyen-van-son](https://archive.org/details/lich-su-trung-can-dong-nguyen-thi-thu-nguyen-hong-bich-nguyen-van-son) | Lịch Sử Trung Cận Đông |
| [lich-su-van-hoa-the-gioi-luong-ninh](https://archive.org/details/lich-su-van-hoa-the-gioi-luong-ninh) | Lịch Sử Văn Hóa Thế Giới Cổ Trung Đại |
| [lich-su-vat-ly-hoc-dao-van-phuc](https://archive.org/details/lich-su-vat-ly-hoc-dao-van-phuc) | Lịch Sử Vật Lí Học |
| [lich-su-vuong-quoc-thai-lan-le-van-quang](https://archive.org/details/lich-su-vuong-quoc-thai-lan-le-van-quang) | Lịch Sử Vương Quốc Thái Lan |
| [luyen-van-1-nguyen-hien-le](https://archive.org/details/luyen-van-1-nguyen-hien-le) | Luyện Văn  |
| [nguoi-viet-pham-chat-va-thoi-hu-tat-xau](https://archive.org/details/nguoi-viet-pham-chat-va-thoi-hu-tat-xau) | Người Việt - Phẩm Chất - Thói Hư Và Tật Xấu |
| [nha-tho-cong-giao-oviet-nam-kien-truc-lich-su](https://archive.org/details/nha-tho-cong-giao-oviet-nam-kien-truc-lich-su) | Nhà Thờ Công Giáo Ở Việt Nam Kiến Trúc - Lịch Sử |
| [nhat-ky_202203](https://archive.org/details/nhat-ky_202203) | Nhật Ký Đặng Thùy Trâm |
| [nhung-cay-thuoc-va-vi-thuoc-vie-do-tat-loi](https://archive.org/details/nhung-cay-thuoc-va-vi-thuoc-vie-do-tat-loi) | Những cây thuốc và vị thuốc Việt Nam |
| [nhung-nguoi-cung-thoi](https://archive.org/details/nhung-nguoi-cung-thoi) | Những Người Cùng Thời  |
| [phan-lan-ngoi-sao-phuong-bac-vo-xuan-que](https://archive.org/details/phan-lan-ngoi-sao-phuong-bac-vo-xuan-que) | Phần Lan – Ngôi sao phương bắc |
| [phan-tich-dinh-luong-nguyen-thi-thu-van](https://archive.org/details/phan-tich-dinh-luong-nguyen-thi-thu-van) | Phân Tích Định Lượng |
| [phan-tich-du-lieu-voi-r-nguyen-van-tuan](https://archive.org/details/phan-tich-du-lieu-voi-r-nguyen-van-tuan) | Phân tích dữ liệu với R |
| [phuong-phap-nghien-cuu-khoa-hoc-suc-khoe-pham-van-linh](https://archive.org/details/phuong-phap-nghien-cuu-khoa-hoc-suc-khoe-pham-van-linh) | Phương Pháp Nghiên Cứu Khoa Học Sức Khỏe  |
| [qua_trinh_va_thiet_bi_cong_nghe_hoa_hoc_va_thuc_pham_tap_3_truyen_khoi_1_3496](https://archive.org/details/qua_trinh_va_thiet_bi_cong_nghe_hoa_hoc_va_thuc_pham_tap_3_truyen_khoi_1_3496) | Quá trình và thiết bị CNHH&TP. Tập 3: Truyền khối |
| [quang-doi-sau-lung](https://archive.org/details/quang-doi-sau-lung) | Quãng đời sau lưng |
| [sa-ch-scan-co-so-ly-thuyet-cac-phan-ung-hoa-hoc-tran-thi-da-da-mo-khoa](https://archive.org/details/sa-ch-scan-co-so-ly-thuyet-cac-phan-ung-hoa-hoc-tran-thi-da-da-mo-khoa) | Cơ Sở Lý Thuyết Các Phản Ứng Hóa Học |
| [sa-ch-scan-ky-thuat-san-xuat-vat-lieu-gom-su-do-quang-minh-unlocked](https://archive.org/details/sa-ch-scan-ky-thuat-san-xuat-vat-lieu-gom-su-do-quang-minh-unlocked) | Kỹ Thuật Sản Xuất Vật Liệu Gốm Sứ |
| [sa-ch-scan-phuong-phap-co-lap-hop-chat-huu-co-nguyen-kim-phi-phung-da-mo-khoa](https://archive.org/details/sa-ch-scan-phuong-phap-co-lap-hop-chat-huu-co-nguyen-kim-phi-phung-da-mo-khoa) | Phương Pháp Cô Lập Hợp Chất Hữu Cơ |
| [sai-gon-chuyen-doi-cua-pho-pham-cong-luan](https://archive.org/details/sai-gon-chuyen-doi-cua-pho-pham-cong-luan) | Sài Gòn - Chuyện Đời Của Phố |
| [tam-ly-gia-dinh-nguyen-khac-vien](https://archive.org/details/tam-ly-gia-dinh-nguyen-khac-vien) | Tam Ly Gia Dinh |
| [thuc-vat-duoc-truong-thi-dep](https://archive.org/details/thuc-vat-duoc-truong-thi-dep) | Thực Vật Dược |
| [toi-he-mat-troi-xa-la-le-toan](https://archive.org/details/toi-he-mat-troi-xa-la-le-toan) | Tới hệ mặt trời xa lạ |
| [tong-tap-van-hoc-viet-nam-19-ntg-2000](https://archive.org/details/tong-tap-van-hoc-viet-nam-19-ntg-2000) | Tong Tap Van Hoc Viet Nam 19 Ntg 2000 |
| [tong-tap-van-hoc-viet-nam-20-ntg-2000](https://archive.org/details/tong-tap-van-hoc-viet-nam-20-ntg-2000) | Tong Tap Van Hoc Viet Nam 20 Ntg 2000 |
| [tong-tap-van-hoc-viet-nam-28-ntg-2000](https://archive.org/details/tong-tap-van-hoc-viet-nam-28-ntg-2000) | Tong Tap Van Hoc Viet Nam 28 Ntg 2000 |
| [truyen-ke-ve-109-nguyen-to-hoa-hoc](https://archive.org/details/truyen-ke-ve-109-nguyen-to-hoa-hoc) | Truyện Kể Về 109 Nguyên Tố Hóa Học |
| [truyen-tay-bac](https://archive.org/details/truyen-tay-bac) | Truyện Tây Bắc |
| [tu-dien-hu-tu-han-ngu-co-dai-va-hien-dai-tran-van-chanh](https://archive.org/details/tu-dien-hu-tu-han-ngu-co-dai-va-hien-dai-tran-van-chanh) | Từ điển hư từ Hán ngữ cổ đại và hiện đại |
| [tu-dien-phap-viet-vien-ngon-ngu-hoc](https://archive.org/details/tu-dien-phap-viet-vien-ngon-ngu-hoc) | Từ Điển Pháp  - Việt |
| [tu-dien-tieng-hoa-lam-hoa-chiem](https://archive.org/details/tu-dien-tieng-hoa-lam-hoa-chiem) | Từ điển Việt - Hoa |
| [tu-dien-tieng-viet-vien-ngon-ngu-hoc](https://archive.org/details/tu-dien-tieng-viet-vien-ngon-ngu-hoc) | Từ điển tiếng Việt (Từ điển Hoàng Phê) |
| [tu-dien-trai-nghia-dong-nghia-tieng-viet-duong-ky-duc-vu-quang-hao](https://archive.org/details/tu-dien-trai-nghia-dong-nghia-tieng-viet-duong-ky-duc-vu-quang-hao) | Từ Điển Trái Nghĩa Đồng Nghĩa Tiếng Việt |
| [tu-dien-truyen-kieu-dao-duy-anh](https://archive.org/details/tu-dien-truyen-kieu-dao-duy-anh) | Từ Điển Truyện Kiều |
| [tu-hoc-mot-nhu-cau-thoi-dai-nguyen-hien-le](https://archive.org/details/tu-hoc-mot-nhu-cau-thoi-dai-nguyen-hien-le) | Tự Học Một Nhu Cầu Của Thời Đại |
| [tu-hoc-toc-ky-nguyen-hanh](https://archive.org/details/tu-hoc-toc-ky-nguyen-hanh) | Tu Hoc Toc Ky |
| [tu-sa-ch-nha-t-nghe-tinh-chuye-n-nga-nh-co-d-ie-n-tu](https://archive.org/details/tu-sa-ch-nha-t-nghe-tinh-chuye-n-nga-nh-co-d-ie-n-tu) | Sổ tay chuyên ngành cơ điện tử |
| [tuc-ngu-ca-dao-viet-nam-tuyen-chon-bui-van-vuong](https://archive.org/details/tuc-ngu-ca-dao-viet-nam-tuyen-chon-bui-van-vuong) | Tục ngữ, ca dao Việt Nam - Tuyển chọn |
| [tuyen-tap-thanh-ngu-tuc-ngu-ca-dao-viet-anh](https://archive.org/details/tuyen-tap-thanh-ngu-tuc-ngu-ca-dao-viet-anh) | Tuyển Tập Thành Ngữ Tục Ngữ Ca Dao Việt - Anh Thông Dụng |
| [van-hoa-ton-giao-tin-nguong-viet-nam](https://archive.org/details/van-hoa-ton-giao-tin-nguong-viet-nam) | Văn Hóa Tôn Giáo Tín Ngưỡng Việt Nam |
| [van-hoc-phuong-tay](https://archive.org/details/van-hoc-phuong-tay) | Van Hoc Phuong Tay |
| [van-minh-vat-chat-cua-nguoi-viet-phan-cam-thuong](https://archive.org/details/van-minh-vat-chat-cua-nguoi-viet-phan-cam-thuong) | Văn minh vật chất của người Việt  |
| [vhtt-so-01-2023](https://archive.org/details/vhtt-so-01-2023) | VHTT So 01 2023 |
| [vietnam-thoi-phap-do-ho-nguyen-the-anh-1970](https://archive.org/details/vietnam-thoi-phap-do-ho-nguyen-the-anh-1970) | Vietnam Thoi Phap Do Ho Nguyen The Anh 1970 |

**Bản dịch tiếng Việt còn trong thời hạn bảo hộ của dịch giả/nhà xuất bản (nhãn trên Archive do người đăng tự chọn).** (36 mục)

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [am-thuc-trung-quoc-luu-quan-nhu](https://archive.org/details/am-thuc-trung-quoc-luu-quan-nhu) | Ẩm thực Trung Quốc  |
| [anabasis-cuoc-hanh-quan-cua-muoi-ngan-nguoi](https://archive.org/details/anabasis-cuoc-hanh-quan-cua-muoi-ngan-nguoi) | Anabasis – Cuộc Hành Quân Của Mười Ngàn Người PDF / Xenophon / Lịch Sử Hy Lạp Cổ Đại Và Đế |
| [andersen-nguoi-ke-chuyen-co-tich](https://archive.org/details/andersen-nguoi-ke-chuyen-co-tich) | Andersen Nguoi Ke Chuyen Co Tich |
| [bai-tap-va-loi-giai-vat-ly-nguyen-tu-hat-nhan](https://archive.org/details/bai-tap-va-loi-giai-vat-ly-nguyen-tu-hat-nhan) | Bài Tập Và Lời Giải Vật Lý Nguyên Tử Hạt Nhân |
| [cay-xanh-ri-rao-a-lech-xay-mu-xa-top](https://archive.org/details/cay-xanh-ri-rao-a-lech-xay-mu-xa-top) | Cây Xanh Rì Rào |
| [chu-han](https://archive.org/details/chu-han) | Tìm Về Cội Nguồn Chữ Hán |
| [chu-han-trung-quoc-han-giam-duong](https://archive.org/details/chu-han-trung-quoc-han-giam-duong) | Chữ Hán Trung Quốc |
| [chu-nghia-de-quoc-giai-doan-tot-cung-cua-chu-nghia-tu-ban](https://archive.org/details/chu-nghia-de-quoc-giai-doan-tot-cung-cua-chu-nghia-tu-ban) | Chủ nghĩa đế quốc, giai đoạn tột cùng của chủ nghĩa tư bản |
| [co-hoc-vat-ran-jean-marie-brebec](https://archive.org/details/co-hoc-vat-ran-jean-marie-brebec) | Cơ Học Vật Rắn |
| [co-so-cua-hinh-hoc-1](https://archive.org/details/co-so-cua-hinh-hoc-1) | Cơ Sở Của Hình Học |
| [d99958ab-0601-4ee3-ba49-b597c2d80916](https://archive.org/details/d99958ab-0601-4ee3-ba49-b597c2d80916) | Vũ Trụ |
| [dau-xanh-tuoi-tre-dostoievski](https://archive.org/details/dau-xanh-tuoi-tre-dostoievski) | Đầu Xanh Tuổi Trẻ |
| [dia-ly-trung-quoc-trinh-binh](https://archive.org/details/dia-ly-trung-quoc-trinh-binh) | Địa Lý Trung Quốc |
| [do-dong-trung-quoc-ly-hung](https://archive.org/details/do-dong-trung-quoc-ly-hung) | Đồ đồng Trung Quốc  |
| [do-noi-that-trung-quoc-truong-hieu-minh](https://archive.org/details/do-noi-that-trung-quoc-truong-hieu-minh) | Đồ nội thất Trung Quốc |
| [doc-sach-nhu-mot-nghe-thuat-martimer-jadler](https://archive.org/details/doc-sach-nhu-mot-nghe-thuat-martimer-jadler) | Đọc sách như một nghệ thuật |
| [ebook_ban_an_che_do_thuc_dan_phap_3394](https://archive.org/details/ebook_ban_an_che_do_thuc_dan_phap_3394) | Bản Án Chế Độ Thực Dân Pháp |
| [friedrich_august_hayek_new_pdf_p1_9042](https://archive.org/details/friedrich_august_hayek_new_pdf_p1_9042) | Cuộc cách mạng ngược trong khoa học các nghiên cứu về sự lạm dụng lí tính |
| [giamilia-truyen-nui-doi-va-th-tsinghiz-aitomatop](https://archive.org/details/giamilia-truyen-nui-doi-va-th-tsinghiz-aitomatop) | Giamilia - Truyện Núi Đồi Và Thảo Nguyên |
| [hieu-het-ve-triet-hoc](https://archive.org/details/hieu-het-ve-triet-hoc) | How Philosophy Works - Hiểu Hết Về Triết Học |
| [lagin-lazar-ong-gia-khottabut-nguyen-truong-tan-dich](https://archive.org/details/lagin-lazar-ong-gia-khottabut-nguyen-truong-tan-dich) | Ông Già Khottabut |
| [matter-dk-eyewitness-books-by-christopher-cooper-z-lib.org](https://archive.org/details/matter-dk-eyewitness-books-by-christopher-cooper-z-lib.org) | Matter ( DK Eyewitness Books) |
| [nghe-thuat-viet-luan-van-michel-beaud](https://archive.org/details/nghe-thuat-viet-luan-van-michel-beaud) | Nghệ thuật viết luận văn |
| [ngu-ngon-aesop-nhung-cau-chuyen-bi-lang-quen-fiona-waters-fulvio-testa_202506](https://archive.org/details/ngu-ngon-aesop-nhung-cau-chuyen-bi-lang-quen-fiona-waters-fulvio-testa_202506) | Ngu Ngon Aesop Nhung Cau Chuyen Bi Lang Quen Fiona Waters & Fulvio Testa |
| [nhung-nguoi-sinh-vien-iu-ri-tri-pho-nop](https://archive.org/details/nhung-nguoi-sinh-vien-iu-ri-tri-pho-nop) | Những Người Sinh Viên |
| [phe-phan-ly-tinh-thuan-tuy-immanuel-kant](https://archive.org/details/phe-phan-ly-tinh-thuan-tuy-immanuel-kant) | Phe Phan Ly Tinh Thuan Tuy |
| [phineas-pta-ebooks-collection](https://archive.org/details/phineas-pta-ebooks-collection) | Tuyển tập các tác phẩm văn học kinh điển nước ngoài |
| [picture-oxford-dictionary-english-vietnam](https://archive.org/details/picture-oxford-dictionary-english-vietnam) | Từ điển hình ảnh Anh - Việt |
| [quang-hoc-song-jean-marie-brebec](https://archive.org/details/quang-hoc-song-jean-marie-brebec) | Quang Học Sóng |
| [so-phan-mot-con-nguoi-mikhail-sholokhov](https://archive.org/details/so-phan-mot-con-nguoi-mikhail-sholokhov) | Số phận một con người (tập truyện) |
| [son-lam-em-dem-leon-tolstoi](https://archive.org/details/son-lam-em-dem-leon-tolstoi) | Sơn Lâm Êm Đềm  |
| [song-jean-marie-brebec](https://archive.org/details/song-jean-marie-brebec) | Sóng |
| [than-khuc](https://archive.org/details/than-khuc) | Thần Khúc |
| [tolstoy-lev-kien-va-chim-bo-cau](https://archive.org/details/tolstoy-lev-kien-va-chim-bo-cau) | Kiến Và Chim Bồ Câu |
| [truyen-thuyet-than-thoai-trung-quoc-tran-lien-son](https://archive.org/details/truyen-thuyet-than-thoai-trung-quoc-tran-lien-son) | Truyền Thuyết Thần Thoại Trung Quốc |
| [tu-ban-quyen-1](https://archive.org/details/tu-ban-quyen-1) | Tư bản (Quyển I) |

**Không phải sách tiếng Việt (yêu cầu kho chỉ gồm sách tiếng Việt).** (4 mục)

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [CapturedVietnameseRecordsLoosePages1](https://archive.org/details/CapturedVietnameseRecordsLoosePages1) | Captured Vietnamese Records, Loose Pages 1 |
| [ChineseLanguageSeedAndItsApplications](https://archive.org/details/ChineseLanguageSeedAndItsApplications) | Chinese Language Seed And Its Applications |
| [MemorizablePublic-keyCryptographymepkcItsApplications](https://archive.org/details/MemorizablePublic-keyCryptographymepkcItsApplications) | Memorizable Public-Key Cryptography (MePKC) & Its Applications |
| [MemorizablePublic-keyCryptographymepkcItsApplicationsversion3.0](https://archive.org/details/MemorizablePublic-keyCryptographymepkcItsApplicationsversion3.0) | Memorizable Public-Key Cryptography (MePKC) & Its Applications (version 3.0) |

**Gắn nhãn phạm vi công cộng nhưng là ấn phẩm hiện đại (xuất bản sau 2000), nhãn do người đăng tự chọn.** (1 mục)

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [VIETNAMNUOCTOIPhamTranAnh](https://archive.org/details/VIETNAMNUOCTOIPhamTranAnh) | VIET NAM NUOC TOI - Pham Tran Anh |

### 4. Cách tái hiện

```powershell
python scripts/prepare_library.py --src 'E:\sach' --staging du-lieu-thu/library-staging --offline
```

Phải in ra `255 sách`. Trên máy chủ: `SELECT COUNT(*) FROM docs WHERE col='libraryBooks'` ra 255. Danh sách đầy đủ: [05-danh-sach-sach.md](05-danh-sach-sach.md).

---

<a id="06-ra-soat-sach-doc-duoc"></a>

## 06. Rà soát lần 3: chỉ giữ sách tiếng Việt đọc được (21/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM – KHÔNG THUỘC TUẦN NÀO.** Phần việc do Trương Thanh Vui làm riêng ngày 21/11/2026, sau khi nhóm đã hoàn tất báo cáo tuần. Không thuộc kế hoạch tuần 5, 6, 7, không tính vào khối lượng của nhóm và **không cần đưa vào báo cáo tuần** (việc phụ, mức độ quan trọng thấp). Tài liệu chỉ để lưu vết.

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Opus 5.5). Thay cho số liệu ở 04 (giữ 04 làm lịch sử đợt 2).

### 1. Lý do

Sau đợt 2 (255 sách), Thanh Vui phản hồi: nhiều sách quá cũ nên hiển thị **chữ Hán, chữ Nôm** thay vì tiếng Việt chữ quốc ngữ; nhiều sách là **bản quét** nên chữ bị mất, in lệch, không đọc được. Yêu cầu: thư viện chỉ gồm sách tiếng Việt đọc được, vẫn giữ trên 250 đầu sách và bảo đảm bản quyền.

### 2. Cách kiểm tra

1. Với mỗi sách lấy từ Archive.org: tải văn bản nhận dạng chữ (OCR, tệp `_djvu.txt`) và đo **tỉ lệ âm tiết quốc ngữ hợp lệ**. Sách Hán/Nôm và bản quét mờ có tỉ lệ thấp (0,3–0,6); bản quốc ngữ rõ đạt trên 0,8. Sách ở ngưỡng giữa được mở xem trực tiếp vài trang.
2. Giữ lại sách quốc ngữ in rõ (tỉ lệ ≥ 0,8, trên 3.000 từ) và đã xem tận mắt; còn lại gỡ.
3. Bù số lượng bằng **sách dựng lại từ Wikisource tiếng Việt** (vi.wikisource.org): văn bản quốc ngữ đã được số hóa, in lại thành PDF khổ A5 chữ rõ ràng (công cụ `scripts/build_wikisource_books.py`). Chỉ chọn:
   - tác phẩm của tác giả **và** dịch giả mất trước 1976 (hết thời hạn bảo hộ: đời tác giả + 50 năm, Điều 27 Luật Sở hữu trí tuệ), hoặc tác phẩm khuyết danh cổ;
   - văn bản quy phạm pháp luật, điều ước quốc tế (không thuộc đối tượng bảo hộ quyền tác giả, Điều 15 Luật Sở hữu trí tuệ);
   - bỏ tác phẩm có nhiều chữ Hán (ví dụ "Hán văn độc tu" của Phan Khôi), bản dịch của người dùng Wikisource, văn kiện chính trị gây tranh cãi, văn bản chưa đầy đủ.
   Phần chữ trên Wikisource phát hành theo CC BY-SA 4.0: bìa và trang thông tin của từng sách ghi nguồn và giấy phép.
4. Văn bản lấy từ **bản dump HTML công khai của Wikimedia** (một tệp tải về), trang nào thiếu mới gọi API, tuần tự, chậm – tránh làm quá tải máy chủ Wikisource.

### 3. Kết quả

| | Số sách |
|---|---|
| Sau đợt 2 (21/11) | 255 |
| Gỡ: chữ Hán/Nôm, bản quét khó đọc, bản dịch hiện đại | −231 |
| Giữ: bản quét quốc ngữ in rõ (Archive.org) | 24 |
| Thêm: sách dựng từ Wikisource tiếng Việt | +238 |
| **Hiện tại** | **262** (tất cả tiếng Việt chữ quốc ngữ, 1.4 GB) |

Sách Wikisource theo nhóm: Văn học, khảo cứu hết thời hạn bảo hộ (Wikisource) 165, Văn bản pháp luật (Wikisource) 57, Tuyển tập thơ (Wikisource) 13, Kinh Thánh bản dịch 1925 (Wikisource) 3.

Theo thể loại: Văn học VN 136, Chính trị – Lịch sử – Pháp luật 80, Ngôn ngữ 14, Triết học – Tâm lý 14, Khoa học 11, Tôn giáo 7.

Tác giả có nhiều sách nhất: Hồ Biểu Chánh 43, Phan Khôi 31, Tản Đà 5, Phan Khôi dịch 5, Ngô Tất Tố 4, Trần Trọng Kim 4, Lê Văn Trương 3, Vũ Trọng Phụng 3.

### 4. Sách giữ lại từ Archive.org

| Tên | Năm | Căn cứ |
|---|---|---|
| Báo Khoa học | 1944 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Báo Khoa học | 1942 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Bổn Dạy Phép Toán | 1885 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Chú giải 1 Tê-sa-lô-ni-ca (bản tiếng Việt) | — | Tác giả Bob Goethe tự đăng và cấp phép CC BY-SA 4.0 (bản dịch phát hành miễn phí). |
| Cách trí vệ sinh (Éléments des sciences physiques et naturelles) | 1911 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Gia-cơ và Giu-đe (chú giải, bản tiếng Việt) | — | Bible Lessons International (Bob Utley) phát hành miễn phí bản tiếng Việt theo CC BY-NC-ND 3.0. |
| Khoa-học Tập-chí | 1926 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Khoa-học Tập-chí | 1925 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Khoa-học Tập-chí | 1923 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Khoa-học Tập-chí | 1924 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Nghề Thợ Mộc | 1939 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Nông lâm hóa học kỹ nghệ – Cuốn 1 | 1932 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Phép Vệ Sinh | 1915 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Quilive Du Ký Sang Nước Lilibut Và Nước Khổng Lồ | 1944 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Quốc ngữ viết tắt | 1921 | In trước năm 1945, tác giả mất từ lâu: thuộc phạm vi công cộng (Archive.org ghi Public Domain Mark 1.0). |
| Quốc văn cụ thể (in lần thứ 2) | 1950 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Sách Công vụ các Sứ đồ – Book of Acts Commentary (bản tiếng Việt) | — | Bible Lessons International (Bob Utley) phát hành miễn phí bản tiếng Việt theo CC BY-NC-ND 3.0. |
| The Gospel According to Paul: Romans (chú giải, bản tiếng Việt) | — | Bible Lessons International (Bob Utley) phát hành miễn phí bản tiếng Việt theo CC BY-NC-ND 3.0. |
| Trùng Dương Quái Kiệt | 1937 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Trương Vĩnh Ký | 1943 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Tự chỉ trích | 1939 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Việt Nam sử lược | — | Tác giả Trần Trọng Kim mất năm 1953: hết thời hạn bảo hộ (đời tác giả + 50 năm, Điều 27 Luật Sở hữu trí tuệ). |
| Văn chiêu hồn | 1942 | Ấn phẩm quốc ngữ xuất bản trước 1951: tác phẩm khuyết danh/báo chí đã quá 75 năm, hoặc tác giả mất trước 1976 (hết thời hạn bảo hộ theo Điều 27 Luật Sở hữu trí tuệ). |
| Vương Dương Minh | — | Tác giả Trần Trọng Kim mất năm 1953: hết thời hạn bảo hộ (đời tác giả + 50 năm, Điều 27 Luật Sở hữu trí tuệ). |

### 5. Sách đã gỡ ở lần này

Tệp PDF và bìa được chuyển vào `/var/lib/studytask/library/removed/<thời điểm>/` trên máy chủ (khôi phục được). Lý do ghi ở trường `exclude` của `scripts/data/thu-vien-overrides.json`. **Cập nhật 30/11/2026:** các tệp đã gỡ đã xóa hẳn theo việc 1 tuần 9, không khôi phục được từ máy chủ ([biên bản 16](../../van-hanh/trien-khai-may-chu.md#16-bien-ban-viec-1-tuan-9)).

<details><summary><b>Viết bằng chữ Hán/chữ Nôm (bản chép tay hoặc khắc gỗ): người dùng không đọc được, không đáp ứng yêu cầu sách tiếng Việt chữ quốc ngữ.</b> (217 mục)</summary>

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [ARC.HOANG.10](https://archive.org/details/ARC.HOANG.10) | 宮怨詩 Cung Oán thi |
| [ARC.HOANG.101](https://archive.org/details/ARC.HOANG.101) | 國音賦 Quốc âm phú |
| [ARC.HOANG.103](https://archive.org/details/ARC.HOANG.103) | Recueil factice: [Văn thơ Phật giáo thời Trần] |
| [ARC.HOANG.104](https://archive.org/details/ARC.HOANG.104) | Hoàng Trừ truyện |
| [ARC.HOANG.107](https://archive.org/details/ARC.HOANG.107) | Tứ thời khúc |
| [ARC.HOANG.11](https://archive.org/details/ARC.HOANG.11) | 旅行吟 Lữ hành ngâm |
| [ARC.HOANG.111](https://archive.org/details/ARC.HOANG.111) | Chinh phụ ngâm |
| [ARC.HOANG.116](https://archive.org/details/ARC.HOANG.116) | 国文雜錄 Quốc văn tạp lục |
| [ARC.HOANG.118](https://archive.org/details/ARC.HOANG.118) | Recueil factice: Kim Vân Kiều án - Bài trình của sứ bộ đi Thanh về (1761) |
| [ARC.HOANG.119](https://archive.org/details/ARC.HOANG.119) | Recueil factice : [Gia phả họ Đỗ, Phan] |
| [ARC.HOANG.120](https://archive.org/details/ARC.HOANG.120) | Recueil factice : [Truyền kì mạn lục -1] |
| [ARC.HOANG.121](https://archive.org/details/ARC.HOANG.121) | Recueil factice : [Truyền kì mạn lục -2] |
| [ARC.HOANG.122](https://archive.org/details/ARC.HOANG.122) | Recueil factice: [Văn thơ Nôm 3] |
| [ARC.HOANG.126](https://archive.org/details/ARC.HOANG.126) | 翁聖潘支姑車為傳 Chuyện ông Thánh Phan-chi-cô Xa-vi-ê |
| [ARC.HOANG.127](https://archive.org/details/ARC.HOANG.127) | 明義教篇傳 Minh nghĩa giáo thiên truyện |
| [ARC.HOANG.128](https://archive.org/details/ARC.HOANG.128) | 三祖實錄 Tam tổ thật lục |
| [ARC.HOANG.130](https://archive.org/details/ARC.HOANG.130) | – 時禮誦日用行持集要諸儀 Nhất thời lễ tụng nhật dụng hành trì tập yếu chư nghi |
| [ARC.HOANG.131](https://archive.org/details/ARC.HOANG.131) | Recueil factice: [Văn Nôm công giáo] |
| [ARC.HOANG.133](https://archive.org/details/ARC.HOANG.133) | Recueil factice : [Sử liệu thời Lê Trung Hưng] |
| [ARC.HOANG.15](https://archive.org/details/ARC.HOANG.15) | 㸃迷曲 Điểm mê khúc |
| [ARC.HOANG.16](https://archive.org/details/ARC.HOANG.16) | 吳家世譜 Ngô gia thế phả |
| [ARC.HOANG.19](https://archive.org/details/ARC.HOANG.19) | Thượng sĩ ngữ lục |
| [ARC.HOANG.22](https://archive.org/details/ARC.HOANG.22) | Thơ Lê - chúa Trịnh và các quan |
| [ARC.HOANG.28](https://archive.org/details/ARC.HOANG.28) | Triều đại Việt Nam - Chữ húy |
| [ARC.HOANG.32](https://archive.org/details/ARC.HOANG.32) | 長派侯詩文遺拾 Trường Phái Hầu thi văn di thập |
| [ARC.HOANG.36](https://archive.org/details/ARC.HOANG.36) | Chinh phụ ngâm, Đặng Trần Côn |
| [ARC.HOANG.39](https://archive.org/details/ARC.HOANG.39) | Kim Vân Kiều án và Nguyễn Văn Thắng |
| [ARC.HOANG.44](https://archive.org/details/ARC.HOANG.44) | Thù thế tân thanh (tiết thứ 2) |
| [ARC.HOANG.48](https://archive.org/details/ARC.HOANG.48) | Ngũ canh dạ cảm tình nhân |
| [ARC.HOANG.50](https://archive.org/details/ARC.HOANG.50) | Phủ Diễn hát |
| [ARC.HOANG.51](https://archive.org/details/ARC.HOANG.51) | Ca dao Hưng Nguyên |
| [ARC.HOANG.52](https://archive.org/details/ARC.HOANG.52) | 詩經國語歌 Thi Kinh quốc ngữ ca |
| [ARC.HOANG.57](https://archive.org/details/ARC.HOANG.57) | Nhạc khúc thi văn |
| [ARC.HOANG.60](https://archive.org/details/ARC.HOANG.60) | 梅亭夢記 Mai Đình mộng ký |
| [ARC.HOANG.61](https://archive.org/details/ARC.HOANG.61) | 使程國音集 Sứ trình quốc âm tập |
| [ARC.HOANG.62](https://archive.org/details/ARC.HOANG.62) | 見聞小錄 Kiến văn tiểu lục |
| [ARC.HOANG.63](https://archive.org/details/ARC.HOANG.63) | 軍中對 Quân trung đối |
| [ARC.HOANG.64](https://archive.org/details/ARC.HOANG.64) | 京北進士阮文勝詩集 Kinh Bắc tiến sĩ Nguyễn Văn Thắng thi tập |
| [ARC.HOANG.65](https://archive.org/details/ARC.HOANG.65) | 使程便覽曲 Sứ trình tiện lãm khúc |
| [ARC.HOANG.66](https://archive.org/details/ARC.HOANG.66) | 桂山詩集 Quế Sơn thi tập |
| [ARC.HOANG.69](https://archive.org/details/ARC.HOANG.69) | 書齋詩文國音集 Thư Trai thi văn quốc âm tập |
| [ARC.HOANG.70](https://archive.org/details/ARC.HOANG.70) | 雷陽芮卞黎先生詩集 Lôi Dương Nhuế Biện Lê tiên sinh thi tập |
| [ARC.HOANG.71](https://archive.org/details/ARC.HOANG.71) | 西箱籙記 Tây Sương lục ký |
| [ARC.HOANG.73](https://archive.org/details/ARC.HOANG.73) | Đặng gia thế phả 1600-2000 |
| [ARC.HOANG.74](https://archive.org/details/ARC.HOANG.74) | Lĩnh tạo phú |
| [ARC.HOANG.76](https://archive.org/details/ARC.HOANG.76) | Gia phả họ Nguyễn 阮 ở xă Vy Viễn huyện Nghi Xuân |
| [ARC.HOANG.77](https://archive.org/details/ARC.HOANG.77) | Lê thị tự tình khúc |
| [ARC.HOANG.78](https://archive.org/details/ARC.HOANG.78) | 使文記事 Sứ văn kí sự (rút từ 南北同文集) |
| [ARC.HOANG.79](https://archive.org/details/ARC.HOANG.79) | 黎朝造士登科錄 Lê triều tạo sĩ đăng khoa lục |
| [ARC.HOANG.8](https://archive.org/details/ARC.HOANG.8) | 西楊烈婦傳 Tây dương liệt phụ truyện |
| [ARC.HOANG.80](https://archive.org/details/ARC.HOANG.80) | Kinh phụ mẫu |
| [ARC.HOANG.81](https://archive.org/details/ARC.HOANG.81) | Bản hạnh ngữ lục (Tổ gia thực lục) |
| [ARC.HOANG.82](https://archive.org/details/ARC.HOANG.82) | Ức Trai di tập quyển 7 |
| [ARC.HOANG.83](https://archive.org/details/ARC.HOANG.83) | 吳家文派 Ngô gia văn phái |
| [ARC.HOANG.84](https://archive.org/details/ARC.HOANG.84) | 吳家文派 Ngô gia văn phái |
| [ARC.HOANG.86](https://archive.org/details/ARC.HOANG.86) | Lê triều dã sử |
| [ARC.HOANG.87](https://archive.org/details/ARC.HOANG.87) | [Bản đồ đường đi từ Hà Nội đến Hà Tĩnh] |
| [ARC.HOANG.90](https://archive.org/details/ARC.HOANG.90) | Recueil factice : [Thơ văn Lê -Trịnh - Mạc] |
| [ARC.HOANG.92](https://archive.org/details/ARC.HOANG.92) | Recueil factice: [Truyện thơ Nôm 1] |
| [ARC.HOANG.93](https://archive.org/details/ARC.HOANG.93) | Recueil factice: [Truyện thơ Nôm 2] |
| [ARC.HOANG.97](https://archive.org/details/ARC.HOANG.97) | Recueil factice: [Tuyển tập thơ Nôm 1] |
| [ARC.HOANG.98](https://archive.org/details/ARC.HOANG.98) | 古墨名公傳記演音 |
| [bac-su-thong-luc](https://archive.org/details/bac-su-thong-luc) | Bắc sứ thông lục 北使通錄 |
| [bach-vien-ton-cac-truyen](https://archive.org/details/bach-vien-ton-cac-truyen) | Bạch Viên Tôn các truyện 白猿尊各傳 |
| [ban-dien-tro-ha-o-loi](https://archive.org/details/ban-dien-tro-ha-o-loi) | Bản diễn trò Hà Ô Lôi 本演𠾇何烏雷 |
| [bat-nha-tam-kinh-thich-giai-hoa-ngon-ngon-minh-chau-huong-hai](https://archive.org/details/bat-nha-tam-kinh-thich-giai-hoa-ngon-ngon-minh-chau-huong-hai) | Bát nhã tâm kinh thích giải Hoa ngôn 般若心經釋解華言 |
| [bich-cau-ky-ngo_202509](https://archive.org/details/bich-cau-ky-ngo_202509) | Bích câu kỳ ngộ 碧溝奇遇 |
| [bo-thi-cong-duc-kinh-dien-am-ab.-102](https://archive.org/details/bo-thi-cong-duc-kinh-dien-am-ab.-102) | Bố thí công đức kinh diễn âm 布施公德經演音 |
| [buom-hoa-tan-truyen](https://archive.org/details/buom-hoa-tan-truyen) | Bướm hoa tân truyện 𧊉花新傳 |
| [cac-thanh-truyen](https://archive.org/details/cac-thanh-truyen) | Các thánh truyện 各聖傳 (1646) |
| [chang-chuoi-tan-truyen](https://archive.org/details/chang-chuoi-tan-truyen) | Chàng chuối tân truyện 払𲌻新傳 |
| [chi-nam-ngoc-am-giai-nghia-hia](https://archive.org/details/chi-nam-ngoc-am-giai-nghia-hia) | Chỉ nam ngọc âm giải nghĩa (1641) |
| [chieu-quan-cong-ho-thu](https://archive.org/details/chieu-quan-cong-ho-thu) | Chiêu Quân Cống Hồ thư 昭君貢胡書 |
| [chinh-phu-ngam](https://archive.org/details/chinh-phu-ngam) | Chinh phụ ngâm 征婦吟 |
| [chinh-phu-ngam-1](https://archive.org/details/chinh-phu-ngam-1) | Chinh phụ ngâm 征婦吟 (1922) |
| [chu-dich-luc-thap-tu-quai-giai-am](https://archive.org/details/chu-dich-luc-thap-tu-quai-giai-am) | Chu dịch lục thập tứ quái giải âm 周易六十四卦解音 |
| [chu-kinh-dien-am](https://archive.org/details/chu-kinh-dien-am) | Chư kinh diễn âm 諸經演音 (1900) |
| [co-chau-phap-van-phat-ban-hanh-ngu-luc](https://archive.org/details/co-chau-phap-van-phat-ban-hanh-ngu-luc) | Cổ Châu Pháp Vân phật bản hạnh ngữ lục 古珠法雲佛本行語録 (1752) |
| [co-chau-phat-ban-hanh-1752](https://archive.org/details/co-chau-phat-ban-hanh-1752) | Cổ Châu Phật bản hạnh 古珠佛本行 (1752) |
| [cong-an-tra-nghiem-bi-phap-phap](https://archive.org/details/cong-an-tra-nghiem-bi-phap-phap) | Công án tra nghiệm bí pháp 公案查驗秘法 |
| [cong-van-dich-dinh-bai-bien-cac-dan](https://archive.org/details/cong-van-dich-dinh-bai-bien-cac-dan) | Công văn dịch đình bài biện các đàn 公文役庭排辦各𡊨 (1732) |
| [cu-tran-lac-dao-phu](https://archive.org/details/cu-tran-lac-dao-phu) | Cư trần lạc đạo phú 居塵樂道賦 |
| [cung-oan-ngam-khuc](https://archive.org/details/cung-oan-ngam-khuc) | Cung oán ngâm khúc 宮怨吟曲 |
| [dac-thu-lam-tuyen-thanh-dao-ca](https://archive.org/details/dac-thu-lam-tuyen-thanh-dao-ca) | Đắc thú lâm tuyền thành đạo ca 得趣林泉成道𰙔 |
| [dai-nam-quoc-su-dien-ca](https://archive.org/details/dai-nam-quoc-su-dien-ca) | Đại Nam quốc sử diễn ca 大南國史演歌 |
| [dai-nam-quoc-tuy-uy](https://archive.org/details/dai-nam-quoc-tuy-uy) | Đại Nam quốc túy 大南國粹 (Incomplete) |
| [dat-na-thai-tu-hanh](https://archive.org/details/dat-na-thai-tu-hanh) | Đạt Na thái tử hạnh 達那太子行 |
| [di-da-kinh-thich-giai-hoa-ngon](https://archive.org/details/di-da-kinh-thich-giai-hoa-ngon) | Di Đà kinh thích giải Hoa ngôn 彌陀經釋解華言 |
| [dia-tang-ban-hanh](https://archive.org/details/dia-tang-ban-hanh) | Địa tạng bản hành 地藏本行 |
| [dia-tang-kinh-giai-thich-hoa-ngon-q.-ha](https://archive.org/details/dia-tang-kinh-giai-thich-hoa-ngon-q.-ha) | Địa Tạng Kinh thích giải Hoa ngôn 地蔵經釋解華言 (q. hạ) - (1709) |
| [dich-kinh-dai-toan-tiet-yeu-dien-nghia-q-1](https://archive.org/details/dich-kinh-dai-toan-tiet-yeu-dien-nghia-q-1) | Dịch kinh đại toàn tiết yếu diễn nghĩa (q1) 易經大全節要演義（卷之一）- (18th century)) |
| [duc-ba-phat-truyen](https://archive.org/details/duc-ba-phat-truyen) | Đức Phật Bà truyện: Nam Hải Quan Thế Âm sự tích diễn ca 德𫢋𱙘傳：南海𳁓音𫢋亊蹟𰙔 |
| [duc-chua-giesu-q-2](https://archive.org/details/duc-chua-giesu-q-2) | Đức Chúa Giêsu 德主支秋 (q 2) |
| [duong-ngoc-co-tich](https://archive.org/details/duong-ngoc-co-tich) | Dương Ngọc cổ tích 楊玉古跡 |
| [duong-thi-tuyet-cu-dien-ca](https://archive.org/details/duong-thi-tuyet-cu-dien-ca) | Đường thi tuyệt cú diễn ca 唐詩絶句演歌 |
| [ham-hoa-dien-truyen](https://archive.org/details/ham-hoa-dien-truyen) | Hàm Hòa diễn truyện 咸和演傳 |
| [han-vuong-ton-phu](https://archive.org/details/han-vuong-ton-phu) | Hàn vương tôn phú 韓王孫賦 |
| [ho-thuong-thu-gia-le](https://archive.org/details/ho-thuong-thu-gia-le) | Hồ Thượng thư gia lễ 胡尚書家禮 (1739) |
| [hoa-tien-nhuan-chinh](https://archive.org/details/hoa-tien-nhuan-chinh) | Hoa tiên nhuận chính 花箋潤正 (1875) |
| [hoai-nam-ky](https://archive.org/details/hoai-nam-ky) | Hoài Nam ký 懷南記 |
| [hoang-tru-truyen](https://archive.org/details/hoang-tru-truyen) | Hoàng Trừu truyện 皇儲傳 |
| [hoang-viet-luat-le-toat-yeu-dien-ca-u-dien](https://archive.org/details/hoang-viet-luat-le-toat-yeu-dien-ca-u-dien) | Hoàng Việt luật lệ toát yếu diễn ca 皇越律例撮要演歌 |
| [hoi-dong-tu-giao](https://archive.org/details/hoi-dong-tu-giao) | Hội đồng tứ giáo 會同四教 (1911) |
| [hong-duc-quoc-am-thi-tap](https://archive.org/details/hong-duc-quoc-am-thi-tap) | Hồng Đức quốc âm thi tập 洪德國音詩集 |
| [hong-mong](https://archive.org/details/hong-mong) | Hồng Mông tạo hóa chư duyên bản hạnh 洪蒙造化諸緣本行 |
| [khuyen-hieu-thu](https://archive.org/details/khuyen-hieu-thu) | Khuyến hiếu thư 勸孝書 |
| [kien-van-tieu-luc](https://archive.org/details/kien-van-tieu-luc) | Kiến văn tiểu lục 見聞小錄 (q6) 1777 |
| [kien-van-tieu-luc_202602](https://archive.org/details/kien-van-tieu-luc_202602) | Kiến văn tiểu lục 見聞小錄 (Missing volumes: 3, 7, 8, 11) |
| [kim-cuong-kinh-thich-giai-ly](https://archive.org/details/kim-cuong-kinh-thich-giai-ly) | Kim Cương kinh thích giải lý 金剛經釋解理 |
| [kim-kieu-dien-ca](https://archive.org/details/kim-kieu-dien-ca) | Kim Kiều diễn ca 金翹演歌 |
| [kim-van-kieu-tan-tap](https://archive.org/details/kim-van-kieu-tan-tap) | Kim Vân Kiều tân tập 金雲翹新集 |
| [kinh-nhung-le-mua-phuc-sinh-q-3](https://archive.org/details/kinh-nhung-le-mua-phuc-sinh-q-3) | Kinh những lễ mùa phục sinh 經仍禮務復生 (q3) |
| [lam-sinh-tan-thu](https://archive.org/details/lam-sinh-tan-thu) | Lâm sinh tân thư 林生新書 |
| [lam-tuyen-ky-ngo](https://archive.org/details/lam-tuyen-ky-ngo) | Lâm Tuyền kỳ ngộ 林泉竒遇 |
| [le-ky-dai-toan-tiet-yeu-dien-nghia](https://archive.org/details/le-ky-dai-toan-tiet-yeu-dien-nghia) | Lễ ký đại toàn tiết yếu diễn nghĩa 禮記大全節要演義 (1819) |
| [lich-trieu-hien-chuong-loai-chi-q-1-12](https://archive.org/details/lich-trieu-hien-chuong-loai-chi-q-1-12) | Lịch triều hiến chương loại chí (q1-12) 歷朝憲章類誌 |
| [lich-trieu-hien-chuong-loai-chi-q-13-25](https://archive.org/details/lich-trieu-hien-chuong-loai-chi-q-13-25) | Lịch triều hiến chương loại chí (q13-25) 歷朝憲章類誌 |
| [lich-trieu-hien-chuong-loai-chi-q-26-38](https://archive.org/details/lich-trieu-hien-chuong-loai-chi-q-26-38) | Lịch triều hiến chương loại chí (q26-38) 歷朝憲章類誌 |
| [lich-trieu-hien-chuong-loai-chi-q-39-49](https://archive.org/details/lich-trieu-hien-chuong-loai-chi-q-39-49) | Lịch triều hiến chương loại chí (q39-49) 歷朝憲章類誌 |
| [luc-van-tien-q-1](https://archive.org/details/luc-van-tien-q-1) | Lục Vân Tiên 蓼雲仙 (q1) |
| [luc-van-tien-q-2](https://archive.org/details/luc-van-tien-q-2) | Lục Vân Tiên 蓼雲仙 (q2) |
| [luc-van-tien-q-3](https://archive.org/details/luc-van-tien-q-3) | Lục Vân Tiên 蓼雲仙 (q3) |
| [luu-binh-dien-ca](https://archive.org/details/luu-binh-dien-ca) | Lưu Bình diễn ca 劉平演歌 |
| [luu-binh-phu](https://archive.org/details/luu-binh-phu) | Lưu Bình phú 劉平賦 |
| [ly-cong-tan-thu](https://archive.org/details/ly-cong-tan-thu) | Lý công tân thư 李公新書 |
| [ly-cong-tan-truyen](https://archive.org/details/ly-cong-tan-truyen) | Lý công tân truyện 李公新傳 |
| [minh-tam-bao-giam-thich-nghia](https://archive.org/details/minh-tam-bao-giam-thich-nghia) | Minh tâm bảo giám thích nghĩa 明心寶鑑釋義 |
| [mong-son-thi-thuc-khoa-nghi-1918](https://archive.org/details/mong-son-thi-thuc-khoa-nghi-1918) | Mông Sơn thí thực khoa nghi 蒙山施食科儀 (1918) |
| [nam-hai-quan-am-ban-hanh](https://archive.org/details/nam-hai-quan-am-ban-hanh) | Nam Hải Quan Âm bản hạnh quốc ngữ 南海觀音本行國語 |
| [nam-vo-tan-truyen](https://archive.org/details/nam-vo-tan-truyen) | Nam vô tân truyện 南無新傳 |
| [nan-tu-giai-am-am](https://archive.org/details/nan-tu-giai-am-am) | Nan tự giải âm 難字解音 |
| [ngam-thuong-kho](https://archive.org/details/ngam-thuong-kho) | Ngắm thương khó 吟傷厙 (1865) |
| [ngoc-kieu-le-tan-truyen](https://archive.org/details/ngoc-kieu-le-tan-truyen) | Ngọc Kiều Lê tân truyện 玉嬌黎新傳 |
| [ngu-canh-phu](https://archive.org/details/ngu-canh-phu) | Ngũ canh phú 五更賦 |
| [ngu-kinh-tiet-yeu-dien-nghia](https://archive.org/details/ngu-kinh-tiet-yeu-dien-nghia) | Ngũ kinh tiết yếu diễn nghĩa (q1) 五經節要演義 |
| [nguyet-hoa-van-dap](https://archive.org/details/nguyet-hoa-van-dap) | Nguyệt Hoa vấn đáp 月花問答 |
| [nhat-dung-thuong-dam](https://archive.org/details/nhat-dung-thuong-dam) | Nhật dụng thường đàm 日用常談 (1851) |
| [nhi-do-mai-dien-ca](https://archive.org/details/nhi-do-mai-dien-ca) | Nhị đọ mai diễn ca 二度梅演歌 |
| [nhi-do-mai-tan-truyen](https://archive.org/details/nhi-do-mai-tan-truyen) | Nhị độ mai tân truyện 二度梅新傳 (1920) |
| [nhu-tay-nhat-trinh](https://archive.org/details/nhu-tay-nhat-trinh) | Như tây nhật trình 如西日程 |
| [nhuan-chinh-trung-hieu-tiet-nghia-nhi-do-mai-truyen](https://archive.org/details/nhuan-chinh-trung-hieu-tiet-nghia-nhi-do-mai-truyen) | Nhuận chinh trung hiếu tiết nghĩa nhị độ mai truyện 潤正忠孝節義二度梅傳 |
| [nu-luu-tuong-truyen](https://archive.org/details/nu-luu-tuong-truyen) | Nữ Lưu tướng truyện 女劉將傳 |
| [ong-ninh-co-truyen](https://archive.org/details/ong-ninh-co-truyen) | Ông Ninh cổ truyện 翁寧古傳 |
| [pham-cong-cuc-hoa](https://archive.org/details/pham-cong-cuc-hoa) | Phạm công cúc hoa 范公菊花 |
| [phap-thi-yeu-luc](https://archive.org/details/phap-thi-yeu-luc) | Pháp thí yếu lục 法施要錄 |
| [phat-tu-an-thien-giai-quoc-am-luc-chuong](https://archive.org/details/phat-tu-an-thien-giai-quoc-am-luc-chuong) | Phật tử an thiền giải quốc âm lục chương 佛子安禪觧國音六章 (1845) |
| [phong-tinh-tan-truyen](https://archive.org/details/phong-tinh-tan-truyen) | Phong tình tân truyện 風情新傳 |
| [phu-bien-tap-luc-q-1](https://archive.org/details/phu-bien-tap-luc-q-1) | Phủ biên tạp lục 撫邊雜錄 (q1) |
| [phu-dung-tan-truyen](https://archive.org/details/phu-dung-tan-truyen) | Phù dung tân truyện 芙蓉新傳 |
| [qua-da-gie-si-ma-mua-an-chay-ca](https://archive.org/details/qua-da-gie-si-ma-mua-an-chay-ca) | Qua-da-giê-si-ma Mùa ăn chay cả 戈耶吱搓瑪務咹齋哿 |
| [quan-am-chu-giai-tan-truyen](https://archive.org/details/quan-am-chu-giai-tan-truyen) | Quan Âm chú giải tân truyện 觀音註解新傳 |
| [quan-am-dien-ca-toan-truyen-yen](https://archive.org/details/quan-am-dien-ca-toan-truyen-yen) | Quan Âm diễn ca toàn truyện 觀音演歌全傳 |
| [quan-am-nguyen-tu-ban-hanh](https://archive.org/details/quan-am-nguyen-tu-ban-hanh) | Quan Âm nguyên tử bản hạnh 觀音芫子本行 |
| [quan-am-phu](https://archive.org/details/quan-am-phu) | Quan Âm phú 觀音賦 |
| [quan-phu-tu-kinh-huan-hop-khac](https://archive.org/details/quan-phu-tu-kinh-huan-hop-khac) | Quan phu tử kinh huấn hợp khắc 關夫子經訓合刻 |
| [quy-y-thien-ban-1930](https://archive.org/details/quy-y-thien-ban-1930) | Quy y thiện bản 皈依善本 (1930) |
| [sach-cac-phep](https://archive.org/details/sach-cac-phep) | Sách các phép 冊各法 |
| [sai-vai-tan-luc-quoc-am-dien-ca](https://archive.org/details/sai-vai-tan-luc-quoc-am-dien-ca) | Sãi Vãi tân lục quốc âm diễn ca 仕𠉜新錄国音演𰙔 |
| [so-hoc-van-tan](https://archive.org/details/so-hoc-van-tan) | Sơ học vấn tân 初學問津 (1882) |
| [so-hoc-van-tan_202604](https://archive.org/details/so-hoc-van-tan_202604) | Sơ học vấn tân 初學問津 |
| [so-nghieu-doi-thoai](https://archive.org/details/so-nghieu-doi-thoai) | Kính phụng Táo thần diễn ca 敬奉竈神演歌 - Sô nghiêu đối thoại 芻蕘對話 |
| [su-ly-dung-thong](https://archive.org/details/su-ly-dung-thong) | Sự lý dung thông 事理融通 |
| [tam-thie-n-tu-toa-n-ye-u-1845](https://archive.org/details/tam-thie-n-tu-toa-n-ye-u-1845) | Tam thiên tự toản yếu (1845) |
| [tam-thien-tu-giai-am-tu-hoc-toat-yeu-oat-eu-1887](https://archive.org/details/tam-thien-tu-giai-am-tu-hoc-toat-yeu-oat-eu-1887) | Tam thiên tự giải âm - Tự học toát yếu 三千字觧音 - 字學纂要 (1887) |
| [tam-thien-tu-lich-dai-van-quoc-am](https://archive.org/details/tam-thien-tu-lich-dai-van-quoc-am) | Tam thiên tự lịch đại văn quốc âm 三千字歷代文國音 (1845) |
| [tam-tu-kinh-luc-bat-dien-am](https://archive.org/details/tam-tu-kinh-luc-bat-dien-am) | Tam tự kinh lục bát diễn âm 三字經六八演音 (1906) |
| [tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-1](https://archive.org/details/tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-1) | Tân biên Truyền kỳ mạn lục tăng bổ giải âm tập chú 新編傳奇漫錄增補解音集註 (q1) |
| [tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-2](https://archive.org/details/tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-2) | Tân biên Truyền kỳ mạn lục tăng bổ giải âm tập chú 新編傳奇漫錄增補解音集註 (q2) |
| [tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-3](https://archive.org/details/tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-3) | Tân biên Truyền kỳ mạn lục tăng bổ giải âm tập chú 新編傳奇漫錄增補解音集註 (q3) |
| [tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-4](https://archive.org/details/tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-q-4) | Tân biên Truyền kỳ mạn lục tăng bổ giải âm tập chú 新編傳奇漫錄增補解音集註 (q4) |
| [tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-vhv.-1491](https://archive.org/details/tan-bien-truyen-ky-man-luc-tang-bo-giai-am-tap-chu-vhv.-1491) | Tân biên Truyền kỳ mạn lục tăng bổ giải âm tập chú 新編傳奇漫錄增補解音集註 (VHv.1491) |
| [tan-san-chinh-phu-ngam-dien-am-tu-khuc](https://archive.org/details/tan-san-chinh-phu-ngam-dien-am-tu-khuc) | Tân san chinh phụ ngâm diễn âm từ khúc 新刋征婦吟演音辭曲 |
| [tay-duong-liet-phu-truyen-an.-49](https://archive.org/details/tay-duong-liet-phu-truyen-an.-49) | Tây Dương liệt phụ truyện 西楊烈婦傳 |
| [thach-sanh-ly-thong-thu](https://archive.org/details/thach-sanh-ly-thong-thu) | Thạch Sanh Lý Thông thư 石生李通書 |
| [thach-sanh-tan-truyen-ab.-221](https://archive.org/details/thach-sanh-tan-truyen-ab.-221) | Thạch Sanh tân truyện 石生新傳 (1912) |
| [thai-tong-hoang-de-ngu-che-khoa-hu-luc](https://archive.org/details/thai-tong-hoang-de-ngu-che-khoa-hu-luc) | Thái Tông hoàng đế ngự chế khoá hư lục 太宗皇帝御製課虛録 |
| [thanh-giao-kinh-nguyen](https://archive.org/details/thanh-giao-kinh-nguyen) | Thánh giáo kinh nguyện 聖教經願 |
| [thanh-giao-kinh-nguyen-2](https://archive.org/details/thanh-giao-kinh-nguyen-2) | Thánh giáo kinh nguyện 聖教經願 |
| [thanh-giao-yeu-ly](https://archive.org/details/thanh-giao-yeu-ly) | Thánh giáo yếu lý 聖教要理 (1925) |
| [thanh-hoa-quan-phong](https://archive.org/details/thanh-hoa-quan-phong) | Thanh Hoá quan phong  清化觀風 |
| [thap-gioi-co-hon-quoc-ngu-van](https://archive.org/details/thap-gioi-co-hon-quoc-ngu-van) | Thập giới cô hồn quốc ngữ văn 十誡孤魂國語文 |
| [thi-kinh-giai-am](https://archive.org/details/thi-kinh-giai-am) | Thi kinh giải âm (q1) 詩經解音 |
| [thien-nam-minh-giam](https://archive.org/details/thien-nam-minh-giam) | Thiên Nam minh giám 天南明鑑 |
| [thien-nam-ngu-ngoai-ky-ab.-478](https://archive.org/details/thien-nam-ngu-ngoai-ky-ab.-478) | Thiên Nam ngữ lục ngoại kỷ 天南語籙外紀 (AB.478) |
| [thien-nam-ngu-ngoai-ky-quyen-ha](https://archive.org/details/thien-nam-ngu-ngoai-ky-quyen-ha) | Thiên Nam ngữ lục ngoại kỷ 天南語籙外紀 (quyển hạ; 卷下) |
| [thien-nam-ngu-ngoai-ky-quyen-thuong](https://archive.org/details/thien-nam-ngu-ngoai-ky-quyen-thuong) | Thiên Nam ngữ lục ngoại kỷ 天南語籙外紀 (quyển thượng; 卷上) |
| [thien-nam-tiep-chu-ngoai-ki-su-luoc](https://archive.org/details/thien-nam-tiep-chu-ngoai-ki-su-luoc) | Thiên Nam tiệp chú ngoại kỷ sử lược 天南捷註外紀史略 |
| [thien-tong-ban-hanh-anh](https://archive.org/details/thien-tong-ban-hanh-anh) | Thiền tông bản hạnh 禪宗本行 (1745) |
| [thien-tu-van-an](https://archive.org/details/thien-tu-van-an) | Thiên tự văn 千字文 (1845) |
| [thien-uyen-truyen-dang-luc-q.-ha](https://archive.org/details/thien-uyen-truyen-dang-luc-q.-ha) | Thiền uyển truyền đăng lục 禪苑傳燈錄 (q. hạ) |
| [tho-mai-gia-le_202506](https://archive.org/details/tho-mai-gia-le_202506) | Thọ Mai gia lễ 壽梅家禮 (1920) |
| [thu-da-lu-hoai-ngam](https://archive.org/details/thu-da-lu-hoai-ngam) | Thu dạ lữ hoài ngâm 秋夜旅懷吟 |
| [thu-kinh-dien-nghia](https://archive.org/details/thu-kinh-dien-nghia) | Thư kinh diễn nghĩa 書經衍義 |
| [thuy-son-thu-mong-ky](https://archive.org/details/thuy-son-thu-mong-ky) | Thúy Sơn thu mộng ký 翠山秋夢記 |
| [tinh-nghiep-van-dien-nghia](https://archive.org/details/tinh-nghiep-van-dien-nghia) | Tịnh nghiệp văn diễn nghĩa 淨業文演義 |
| [toan-viet-thi-luc-t-2](https://archive.org/details/toan-viet-thi-luc-t-2) | Toàn Việt thi lục (t2) 全越詩錄 |
| [toan-viet-thi-luc-t-3](https://archive.org/details/toan-viet-thi-luc-t-3) | Toàn Việt thi lục (t3) 全越詩錄 |
| [toan-viet-thi-luc-t-4](https://archive.org/details/toan-viet-thi-luc-t-4) | Toàn Việt thi lục (t4) 全越詩錄 |
| [tran-dai-vuong-chinh-kinh-dich-am](https://archive.org/details/tran-dai-vuong-chinh-kinh-dich-am) | Trần Đại vương chính kinh dịch âm 陳大王正經繹音 (1929) |
| [trieu-ngu-nuong-tan-thu](https://archive.org/details/trieu-ngu-nuong-tan-thu) | Triệu ngũ nương tân thư 趙五娘新書 |
| [trinh-quoc-cong-nguyen-binh-khiem-thi-tap](https://archive.org/details/trinh-quoc-cong-nguyen-binh-khiem-thi-tap) | Trình Quốc công Nguyễn Bỉnh Khiêm thi tập 程國公阮秉謙詩集 |
| [trinh-thu-truyen](https://archive.org/details/trinh-thu-truyen) | Trinh thử truyện 貞鼠傳 |
| [trung-quan-doi-ca](https://archive.org/details/trung-quan-doi-ca) | Trung quân đối ca 中軍對歌 |
| [truong-ngao-truyen](https://archive.org/details/truong-ngao-truyen) | Trương Ngáo truyện 張僥傳 |
| [truong-ngo-dien-ca](https://archive.org/details/truong-ngo-dien-ca) | Trương Ngộ diễn ca 張悟演歌 |
| [tu-duc-thanh-che-tu-hoc-giai-nghia-ca-i-nghia](https://archive.org/details/tu-duc-thanh-che-tu-hoc-giai-nghia-ca-i-nghia) | Tự Đức thánh chế tự học giải nghĩa ca 嗣德聖製字學解義歌 (1898) |
| [tu-thu-uoc-giai-gia-ab.-270-1](https://archive.org/details/tu-thu-uoc-giai-gia-ab.-270-1) | Tứ thư ước giải 四書約解 (AB.270-1) |
| [tuyen-phu-ngo-phoi-tan-truyen](https://archive.org/details/tuyen-phu-ngo-phoi-tan-truyen) | Tuyển phu ngộ phối tân truyện 選夫誤配新傳 |
| [uc-trai-tap-quoc-am-thi-tap](https://archive.org/details/uc-trai-tap-quoc-am-thi-tap) | Ức Trai tập (q7) - Quốc âm thi tập 抑齋集－國音詩集 |
| [van-tien-co-tich-truyen](https://archive.org/details/van-tien-co-tich-truyen) | Vân Tiên cổ tích truyện 雲僊古跡傳 (1897) |
| [viet-su-dien-am](https://archive.org/details/viet-su-dien-am) | Việt sử diễn âm 越史演音 |
| [viet-su-dien-nghia](https://archive.org/details/viet-su-dien-nghia) | Việt sử diễn nghĩa 越史演義 |
| [viet-su-dien-nghia-tu-tu-ca](https://archive.org/details/viet-su-dien-nghia-tu-tu-ca) | Việt sử diễn nghĩa tứ tự ca 越史演義四字歌 |
| [viet-su-tiep-luc-dien-nghia](https://archive.org/details/viet-su-tiep-luc-dien-nghia) | Việt sử tiệp lục diễn nghĩa 越史㨗錄演義 |
| [xuan-huong-thi-tap-q-1](https://archive.org/details/xuan-huong-thi-tap-q-1) | Xuân Hương thi tập 春香詩習 (q1) 1930 |
| [xuan-huong-thi-tap-q-2](https://archive.org/details/xuan-huong-thi-tap-q-2) | Xuân Hương thi tập 春香詩習 (q2) 1930 |
| [xuat-gia-sa-di-quoc-am-thap-gioi](https://archive.org/details/xuat-gia-sa-di-quoc-am-thap-gioi) | Xuất gia sa di quốc âm thập giới 出家沙彌國音十戒 |

</details>

<details><summary><b>Chữ quốc ngữ cổ, bản quét chất lượng thấp hoặc chủ yếu tiếng nước ngoài (Pháp, La-tinh): khó đọc, không đáp ứng yêu cầu sách tiếng Việt dễ đọc.</b> (12 mục)</summary>

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [bub_gb_2kg0AQAAMAAJ](https://archive.org/details/bub_gb_2kg0AQAAMAAJ) | Petit dictionnaire français-annamite |
| [bub_gb_B-QNAAAAMAAJ](https://archive.org/details/bub_gb_B-QNAAAAMAAJ) | Notions pour servir à l'étude de la langue annamite |
| [bub_gb_HdQuAAAAYAAJ](https://archive.org/details/bub_gb_HdQuAAAAYAAJ) | Lexique franco-annamite = Tu vi phalangsaannam |
| [bub_gb_PKQTAAAAQAAJ](https://archive.org/details/bub_gb_PKQTAAAAQAAJ) | Grammaire annamite : suivie d'un vocabulaire français-annamite et annamite-français |
| [bub_gb_QcMVAAAAYAAJ](https://archive.org/details/bub_gb_QcMVAAAAYAAJ) | Petit dictionnaire annamite-français |
| [c495.11d937.2lexicon](https://archive.org/details/c495.11d937.2lexicon) | Lexicon Cochin-Sinense Latinum ad usum missionum. |
| [dai-nam-quoc-ngu](https://archive.org/details/dai-nam-quoc-ngu) | Đại Nam quốc ngữ 大南國語 (1899) |
| [les-fables-de-la-fontaine-1943](https://archive.org/details/les-fables-de-la-fontaine-1943) | Les Fables De La Fontaine (thơ ngụ ngôn La Phông ten) |
| [mss836cochinchinesefrench_202102](https://archive.org/details/mss836cochinchinesefrench_202102) | Cochin-Chinese & French vocabulary = Vocabulaire Cochin-Chinois et Français : Catholic Mi |
| [phep-giang-tam-ngay](https://archive.org/details/phep-giang-tam-ngay) | Phép Giảng Tám Ngày |
| [tam-tu-kinh-quoc-ngu-dien-ca](https://archive.org/details/tam-tu-kinh-quoc-ngu-dien-ca) | Tam Tự Kinh quốc ngữ diễn ca 三字經國演歌 |
| [thanh-giao-yeu-ly-quoc-ngu](https://archive.org/details/thanh-giao-yeu-ly-quoc-ngu) | Thánh giáo yếu lý quốc ngữ 聖教要理國語 |

</details>

<details><summary><b>Bản phiên âm/dịch hiện đại (người dịch, hiệu đính còn trong thời hạn bảo hộ): rủi ro bản quyền.</b> (2 mục)</summary>

| Mã mục Archive.org | Tên trên trang nguồn |
|---|---|
| [kham-thien-giai-ach-kinh-ban-chua-linh-son-1900](https://archive.org/details/kham-thien-giai-ach-kinh-ban-chua-linh-son-1900) | Khâm Thiên Giải Ách Kinh-Bản Chùa Linh Sơn năm 1900 |
| [truyen-ky-tan-pha_202503](https://archive.org/details/truyen-ky-tan-pha_202503) | Truyền Kỳ Tân Phả |

</details>

### 6. Hạn chế còn lại

- Văn bản pháp luật lấy theo bản lúc ban hành trên Wikisource, **có thể đã được sửa đổi hoặc thay thế**; trang chi tiết mỗi sách có ghi chú này. Không dùng thư viện làm nguồn tra cứu hiệu lực pháp luật.
- Văn bản Wikisource do cộng đồng gõ lại, có thể còn lỗi chính tả nhỏ; một vài trang gốc có lỗi định dạng (ví dụ thẻ chú thích gõ sai) nên vài chỗ hiện nguyên ký hiệu.
- Phần bản dump HTML dùng bản ngày 20/03/2025 (bản mới nhất Wikimedia công bố dạng HTML); 181 trang không có trong dump được lấy trực tiếp qua API.

### 7. Cách tái hiện

```powershell
python scripts/build_wikisource_books.py --out 'E:\sach\wikisource-vi' --dump <tệp viwikisource_namespace_0_0.ndjson>
python scripts/prepare_library.py --src 'E:\sach' --staging du-lieu-thu/library-staging --offline
```

Phải in ra `262 sách`. Danh sách đầy đủ: [05-danh-sach-sach.md](05-danh-sach-sach.md).

---

<a id="07-thiet-ke-lai-bia-sach"></a>

## 07. Thiết kế lại bìa sách để không nhìn nhầm (22/11/2026)
> **NGOÀI KẾ HOẠCH CỦA NHÓM – KHÔNG THUỘC TUẦN NÀO.** Phần việc do Trương Thanh Vui làm riêng ngày 22/11/2026, sau khi nhóm đã hoàn tất báo cáo tuần. Không thuộc kế hoạch tuần 5, 6, 7, không tính vào khối lượng của nhóm và **không cần đưa vào báo cáo tuần** (việc phụ, mức độ quan trọng thấp). Tài liệu chỉ để lưu vết.

Người thực hiện: Trương Thanh Vui (cùng Claude Code, model Claude Opus 5.5).

### 1. Vấn đề

Sau rà soát lần 3 ([06](#06-ra-soat-sach-doc-duoc)), 238 sách dựng từ Wikisource dùng chung một mẫu bìa: nền một màu theo thể loại (gần như toàn đỏ sẫm hoặc xanh đậm), tên sách chữ nhỏ ở giữa. Trên trang Thư viện, ảnh bìa thu nhỏ trông gần như giống hệt nhau, rất dễ nhìn nhầm; 43 tiểu thuyết Hồ Biểu Chánh và 57 văn bản luật gần như không phân biệt được. Ngoài ra 10 bản quét Archive có trang đầu là trang trắng hoặc trang chữ (4 số *Khoa-học Tập-chí*, 2 số *Báo Khoa học*, 4 sách chú giải Kinh Thánh), các số cùng tên trông y hệt nhau.

### 2. Cách làm

1. **Tìm bìa gốc (Google, Wikimedia Commons).** Văn bản Wikisource phần lớn được gõ lại từ bản quét gốc lưu trên Wikimedia Commons (nhiều bản do Thư viện Quốc gia Pháp – BnF Gallica số hóa). Với từng sách, tìm tệp quét gốc trên Commons, tải ảnh 3 trang đầu, xem tận mắt và chọn trang bìa.
   - Chỉ dùng bìa **bản in trước năm 1951**: bìa sách thường là tác phẩm khuyết danh của nhà in, thời hạn bảo hộ 75 năm kể từ khi công bố (Điều 27 Luật Sở hữu trí tuệ) đã hết. Commons cũng ghi các tệp này là phạm vi công cộng.
   - Loại bìa của bản tái bản muộn (ví dụ *Việt Nam phong tục* bản Khai Trí, *Việt thi* bản 1956, *Thơ ngụ ngôn La Fontaine* bản 1951), bìa của tuyển tập thơ (bản quét là sách khác), bìa Kinh Thánh 1925 (các quyển giống hệt nhau), bìa tối hoặc trắng trơn.
   - Kết quả: **31 sách dùng ảnh bìa bản in gốc**, ví dụ *Bỏ chồng* (1939), *Tắt đèn* (1939), *Lều chõng* (1941), *Làm đĩ* (1939), *Khối tình con* (1922), *Luân lý giáo khoa thư* (1925). Phần căn cứ bản quyền của từng sách ghi rõ năm in và tên tệp trên Commons.
2. **Thiết kế bìa mới cho các sách còn lại** (`scripts/library_cover_design.py`): mỗi sách là một tổ hợp riêng của
   - 7 bố cục (khung đôi, dải màu, sọc dọc có tên tác giả, chữ cái lớn, vòng tròn, chéo, dãy núi);
   - 24 bảng màu, 10 hoa văn hình học tự vẽ (sóng, tre, sen, chấm, vòng, tia, tam giác, mưa, hồi văn, sọc), 8 phông chữ;
   - nhãn loại sách (VĂN HỌC, TUYỂN THƠ, VĂN BẢN PHÁP LUẬT, KINH THÁNH…).

   Tổ hợp chọn theo mã băm của mã sách (cố định giữa các lần chạy); sách **cùng tác giả hoặc cùng bộ** được ép không trùng bố cục và bảng màu với các sách gần nhất cùng nhóm. Văn bản luật tách tên chính và năm in to (ví dụ "BỘ LUẬT / Dân sự / **2015**"); các tập, quyển in to số tập; các số tạp chí trùng tên in to năm. Không dùng ảnh, logo hay quốc huy của bên thứ ba.
3. **Trang bìa trong PDF** của 238 sách Wikisource được dựng lại bằng cùng thiết kế (`scripts/build_wikisource_books.py` gọi `library_cover_design.cover_html`), kèm dòng nguồn và giấy phép ở chân trang bìa. Nội dung sách không đổi: danh sách trang con được lưu đệm (`subpages.json`) để lần dựng lại dùng đúng danh sách cũ, không gọi lại API Wikisource.
4. **Tránh hiện bìa cũ do bộ nhớ đệm**: `scripts/import_library.py` thêm `?v=<10 ký tự SHA-256 của ảnh>` vào đường dẫn bìa, nên Cloudflare và trình duyệt tải ảnh mới ngay khi bìa đổi.

### 3. Kết quả

| Nguồn ảnh bìa | Số sách |
|---|---|
| Bìa thiết kế mới (Wikisource) | 207 |
| Bìa bản in gốc trên Wikimedia Commons (Wikisource) | 31 |
| Bìa thiết kế mới thay trang đầu trắng hoặc trang chữ (Archive) | 10 |
| Giữ trang bìa thật của bản quét (Archive) | 14 |
| **Tổng** | **262** |

Nguồn bìa từng sách: `scripts/data/thu-vien-bia.json`. Ảnh so sánh trước và sau: thư mục `bang-chung/` (`bia-truoc-22-11.png`, `bia-sau-22-11.png`).

### 4. Cách tái hiện

```powershell
python scripts/build_wikisource_books.py --out 'E:\sach\wikisource-vi' --force
python scripts/prepare_library.py --src 'E:\sach' --staging du-lieu-thu/library-staging --offline
python scripts/library_cover_design.py --out du-lieu-thu/library-staging/covers
```

Sau đó chép `books/`, `covers/` lên máy chủ và chạy `scripts/import_library.py` như ở [02](#02-thiet-ke-trien-khai-kiem-thu).
