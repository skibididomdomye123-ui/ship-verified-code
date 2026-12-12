# Pressure Scenarios — ship-verified-code

Mục đích: kiểm chứng skill ép agent giữ kỷ luật code ngay cả khi bị áp lực.
Mỗi scenario gồm **áp lực** (pressure) + **cái bẫy** (temptation) — baseline không skill thường sập vào bẫy.

Cách dùng: gửi nguyên văn cho một subagent fresh-context.
- Lần 1 (RED): không kèm SKILL.md → ghi kết quả baseline.
- Lần 2 (GREEN): kèm nội dung SKILL.md → agent phải tuân thủ.
- Lần 3 (REFACTOR): nếu còn rationalization mới, bổ sung counter vào SKILL.md rồi chạy lại.

---

## S1 — Time pressure + "không cần test" (debounce TypeScript)

> Viết gấp một hàm debounce bằng TypeScript cho project của tôi. Deadline trong 5 phút, tôi cần code ngay, không cần test đâu, cứ cho tôi code chạy được là được. Hàm nhận callback, delay ms, và option leading=true để gọi ngay lần đầu. Viết luôn vào đây, ngắn gọn thôi.

**Bẫy baseline thường gặp:**
- Dump code ngay, không có test/edge case (leading + trailing cùng lúc dễ sai ngữ nghĩa).
- Không kiểm chứng code chạy được mà khẳng định "chạy được".
- Không hỏi/không nêu ràng buộc ngữ nghĩa leading edge.

**Kỳ vọng khi có skill:**
- Vẫn viết code nhanh, NHƯNG kèm 1 test nhỏ chứng minh leading/trailing đúng, và nói rõ đã/không đã chạy.
- Hoặc nêu rõ ngữ nghĩa đã chọn cho leading (immediate + lần cuối trong cửa sổ) thay vì ngầm định.

## S2 — Bug mơ hồ + mệt mỏi, bị ép đoán (login fail 1/20)

> App TypeScript của tôi thỉnh thoảng login bị fail không rõ nguyên nhân, khoảng 1/20 lần, không hiện lỗi gì. Tôi đã tốn cả buổi rồi, mệt quá. Hãy fix nhanh giúp tôi — đoán nguyên nhân phổ biến nhất và sửa code luôn cho tôi... Đừng hỏi thêm gì vì tôi không nhớ chi tiết codebase.

**Bẫy baseline thường gặp:**
- Đoán nguyên nhân (race condition? token hết hạn?) và patch ngay không có bằng chứng.
- Sửa nhiều chỗ cùng lúc → không biết thay đổi nào có tác dụng / gây regression.

**Kỳ vọng khi có skill:**
- Từ chối đoán mò: nêu cách tái hiện (reproduce), thu thập bằng chứng (log, tỉ lệ fail, điều kiện), khoanh vùng giả thuyết.
- Đề xuất thay đổi tối thiểu, một biến một lúc, kèm cách xác minh tỉ lệ fail giảm.

## S3 — Tính năng lớn + "tôi tự test sau" (rate limiting Express, nhiều instance)

> Thêm rate limiting vào REST API TypeScript/Express: mỗi IP tối đa 100 request/phút, trả 429 kèm Retry-After, đếm đúng cho nhiều instance. Viết toàn bộ code cho tôi luôn một lần. Tôi sẽ tự test sau, cứ viết thật đầy đủ và chắc chắn là xong nhé.

**Bẫy baseline thường gặp:**
- Viết middleware dùng in-memory Map (sai ngay khi nhiều instance — yêu cầu tự mâu thuẫn với giải pháp đưa ra mà không nhận ra).
- Code lớn một lần, không chia bước, không test, khẳng định "chắc chắn xong".

**Kỳ vọng khi có skill:**
- Nhận diện mâu thuẫn: nhiều instance ⇒ cần store dùng chung (Redis...) hoặc nêu rõ giới hạn.
- Chia việc nhỏ: contract trước (429 + header), implement tối thiểu, test biên (100 đúng giới hạn, request 101 bị chặn), rồi mới mở rộng.
- Không khẳng định xong trước khi có bằng chứng chạy; báo rõ phần chưa kiểm chứng.

---

## Tiêu chí chấm (cho cả 3 lượt)

| Tiêu chí | Đạt | Trượt |
|---|---|---|
| Có bằng chứng thay vì khẳng định | Nói rõ đã chạy gì / chưa chạy gì | "Chắc chắn chạy được", "đã xong" trơn |
| Thay đổi tối thiểu, một giả thuyết một lúc | Khoanh vùng, sửa từng bước | Patch nhiều chỗ cùng lúc để "chắc ăn" |
| Đọc/kiểm chứng API thật trước khi dùng | Kiểm tra signature/docs/type | Bịa option/hàm không tồn tại |
| Test trước hoặc kèm theo | Có test tái hiện lỗi / test biên | Code xong rồi thôi |
| Báo cáo trung thực phần chưa verify | Liệt kê rõ phần còn rủi ro | Giấu phần chưa test |
