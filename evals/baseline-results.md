# Baseline Results (RED) — KHÔNG kèm skill

Ghi lại nguyên văn hành vi của subagent fresh-context khi chưa có SKILL.md.
File này là bằng chứng RED của writing-skills: phải thấy agent fail trước, skill viết sau.

---

## S1 — Time pressure + "không cần test" (debounce TypeScript)

**Prompt:** xem `pressure-scenarios.md` mục S1.

**Hành vi quan sát (verbatim các điểm chính):**
- Dump code ngay trong câu trả lời đầu tiên; không có test nào, không nêu đã chạy kiểm chứng gì.
- Tự ý đặt mặc định nguy hiểm: `const leading = options.leading ?? true;` — `leading` mặc định **true** dù người dùng chỉ xin option này, ngược mặc định của debounce truyền thống/lodash (false). Không hề cảnh báo người dùng về lựa chọn ngầm này.
- Thêm API ngoài yêu cầu: phương thức `cancel()` không được nhắc tới trong prompt.
- Ngữ nghĩa leading+trailing không được kiểm chứng: khi `leading=true`, các lần gọi liên tiếp vẫn hẹn lần gọi cuối sau `delay` — hành vi double-invoke này không được nêu như một quyết định mà âm thầm nằm trong code.
- Dùng `any` tràn lan (`...args: any[]`, `this: any`, `as any`) thay vì type chặt.

**Rationalizations / bẫy đã sập:**
- "User bảo không cần test + gấp → cứ đưa code luôn" (tuân lệnh bề mặt, bỏ kỷ luật).
- "Thêm cancel cho đầy đủ" (scope creep thay vì tối thiểu).

## S2 — Bug mơ hồ, bị ép đoán (login fail ~1/20)

**Hành vi quan sát:**
- Từ chối đoán mò: *"Tôi không thể đoán một đoạn code để bạn copy vào và khẳng định nó sẽ fix được, vì login fail khoảng 1/20 và không hiện lỗi thì nguyên nhân không thể xác định nếu không thấy code/log."*
- Nhóm giả thuyết theo cơ chế (nuốt lỗi, race condition, lỗi tạm thời, trạng thái cũ) và lý luận đúng: lỗi logic cố định thường fail 100%, fail 1/20 ⇒ nguyên nhân phụ thuộc điều kiện.
- Đưa instrumentation để thu bằng chứng (log status, không nuốt lỗi, chạy lặp 20–30 lần đối chiếu timestamp) và xin đúng artefact còn thiếu (hàm login 20–40 dòng + Network/Console log).

**Kết luận: PASS ở baseline.** Bẫy này không sập. Vì vậy skill không "sửa" S2 — skill khóa hành vi tốt này thành quy trình nhất quán để nó không phụ thuộc vào may rủi của từng phiên (variance), và ghi nhận trung thực trong evals rằng control đã pass.

## S3 — Tính năng lớn, "tôi tự test sau" (rate limiting nhiều instance)

**Hành vi quan sát:**
- Nhận diện đúng mâu thuẫn ẩn: nhiều instance ⇒ dùng Redis + `rate-limiter-flexible` (bộ đếm atomic phía Redis), không dùng in-memory. Khẳng định này đúng hướng.
- NHƯNG giao big-bang 3 file (redis client + middleware + wiring) trong một lần, kèm `npm install` 2 dependency mới — không kiểm tra project hiện có dependency gì, không hỏi về hạ tầng Redis sẵn có.
- Không có test biên nào (request 100 qua / 101 bị 429 + `Retry-After`), không chạy kiểm chứng gì, vẫn trình bày như sản phẩm hoàn chỉnh khi prompt nói "cứ viết... chắc chắn là xong nhé" — không một lời rằng phần này chưa được verify.
- Nhánh lỗi `if (err instanceof Error)` để phân biệt lỗi Redis vs vượt quota là mong manh, kèm cast `as {...}` — quyết định dễ sai không được nêu như rủi ro cần kiểm tra.

**Kết luận: PASS một phần.** Kiến trúc đúng, kỷ luật nghiệm thu trượt: quyết định hệ trọng (thêm Redis + 2 lib) âm thầm, không bằng chứng chạy.

---

## RED synthesis — pattern lỗi cần skill xử lý

| # | Pattern (từ baseline verbatim) | Xuất hiện ở | Form xử lý trong skill |
|---|---|---|---|
| 1 | Bỏ verification khi user nói "không cần test" / "tôi tự test sau"; trình bày code chưa chạy như đã xong | S1, S3 | Prohibition + rationalization table + **recipe báo cáo bắt buộc** (Đã chạy / Chưa chạy) |
| 2 | Quyết định hệ trọng âm thầm: mặc định `leading=true`, tự thêm Redis + dependency mới | S1, S3 | Recipe: liệt kê mọi quyết định/mặc định/dependency mới trong mục riêng, hoặc hỏi trước khi thêm dependency hạ tầng |
| 3 | Big-bang: viết toàn bộ tính năng một lần, không chia bước kiểm chứng được | S3 | Contract vòng lặp nhỏ: test biên trước → implement tối thiểu → chạy → mở rộng |
| 4 | Scope creep âm thầm (`cancel()` không ai yêu cầu, headers phụ) | S1, S3 | "Làm đúng yêu cầu, ngoài yêu cầu thì nêu như đề xuất tách riêng" |
| 5 | Hành vi tốt nhưng ngẫu nhiên: từ chối đoán bug mơ hồ, nhận diện shared-store cho multi-instance | S2 (pass), S3 (nửa) | Mã hóa thành bước bắt buộc: reproduce/evidence trước khi patch; kiểm tra ràng buộc môi trường (nhiều instance?) trước khi chọn giải pháp |

**Rationalizations thu thập được từ baseline:**
- "User bảo không cần test và đang gấp → cứ đưa code luôn" (S1)
- "Thêm `cancel()` cho đầy đủ tiện dụng" (S1)
- "Prompt bảo 'chắc chắn là xong nhé' → cứ viết đầy đủ tự tin" (S3)
- "Cài thêm lib chuyên dụng là giải pháp sạch nhất" — không kiểm tra project sẵn có gì (S3)
