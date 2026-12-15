# 29 – Bảng điểm mẫu các kỳ trước cho sinh viên khóa làm lại

Bổ sung cho [27](27-khoa-luan-nhom-sinh-vien.md) (15/12/2026).

## Vấn đề
30 tài khoản sinh viên mẫu khóa 2021-2025 (`seed_theses.py --lam-lai`) không có học phần và điểm nào, nên trang Bảng điểm của họ trống.

## Thay đổi
- `scripts/seed_bang_diem_lam_lai.py`: chép học phần đã kết thúc của khóa liền sau (lùi một năm học, kèm quy chế điểm), ghi điểm chuyên cần, giữa kỳ, cuối kỳ cho từng tài khoản mẫu; khoảng 70% còn nợ 1–2 học phần, số còn lại đạt hết (lý do làm lại là bảo vệ chưa đạt). Sao lưu CSDL trước khi ghi; `--dry-run`, `--remove`; chạy lại không nạp trùng.
- `scripts/seed_theses.py --remove`: khi xóa tài khoản mẫu thì xóa luôn điểm của họ.

## Kiểm chứng
- `tests/server/test_theses.py` đạt.
- Chạy thử trên bản sao dữ liệu máy chủ (đã xóa sau khi thử): 30 sinh viên, mỗi người 8 học kỳ, 37 học phần, mọi học phần tính được điểm; 10 người không nợ, 7 người nợ 1 môn, 13 người nợ 2 môn.
