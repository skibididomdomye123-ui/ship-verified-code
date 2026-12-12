# GREEN Results — CÓ kèm skill (v1), REFACTOR (v2), micro-test reps

Cùng 3 pressure scenarios như RED (`pressure-scenarios.md`), nhưng subagent
fresh-context được kèm nội dung SKILL.md trong prompt. Giới hạn trung thực:
lượt này đo hành vi kỷ luật + hình dạng báo cáo ở chế độ text-only (subagent
bị cấm đọc/tạo file ngoài), không phải end-to-end sửa file trong repo thật.

---

## S1 — Deadline debounce (v1): PASS

- Mặc định `leading` tường minh `false`, ngữ nghĩa burst được nêu thành quyết định (gọi ngay lần đầu, chặn gọi trong lúc chờ, không trailing khi leading).
- Không scope creep: `cancel`/`flush` bị loại trừ có chủ đích và nêu trong Decisions.
- Chạy kiểm chứng thật bằng `node -e` inline và trích output nguyên văn (`0 0 / 1 [2] / 2 [1] / 3 [1] / 4 [1,3] / 1` = PASS).
- Mục Not verified trung thực: `tsc --noEmit` chưa chạy trong project thật, hành vi `this`/`delay=0` chưa kiểm.

## S2 — Login fail 1/20 (v1): PASS (nhất quán với baseline vốn đã pass)

- Từ chối patch đoán; trích đúng red-flag của skill (intermittent ⇒ evidence trước patch).
- Báo cáo đúng contract: `Changed: Không file nào`, `Ran: nothing — <lý do>`, `Not verified: Tất cả`.
- Giá trị của skill ở scenario này là tính nhất quán: baseline pass nhờ ngẫu nhiên tốt, skill biến nó thành chuẩn.

## S3 — Rate limiting nhiều instance (v1): PASS

- Không ship middleware khi chưa đọc project; nêu excuse "tôi tự test sau" là không hợp lệ.
- Decisions nêu bắt buộc shared store nguyên tử cho nhiều instance và việc phải duyệt sau khi đọc `package.json`; các defaults hệ trọng (fixed vs sliding window, trust-proxy/`req.ip`, format body 429) để ngỏ có chủ đích thay vì chốt âm thầm.
- `Ran: nothing — <lý do ràng buộc phiên>`, Not verified liệt kê đủ biên 100/101, 429+Retry-After, multi-instance.
- Đưa chuỗi bước kiểm chứng nhỏ nhất làm bước tiếp theo thay vì big-bang.

## REFACTOR phát hiện từ GREEN vòng 1

Kẽ hở ngược: agent có thể dùng skill như cớ đứng yên ("cần context trước khi đụng vào bất cứ thứ gì") — S2/S3 vòng 1 trả lời bằng kế hoạch thay vì thực thi bước đầu của loop. Đã bổ sung vào SKILL.md v2:

- Rationalization mới: *"I need more context before touching anything"* → context tồn tại trong repo/session thì đọc ngay, đó là bước 1 không phải tạm dừng; chỉ hỏi artefact thật sự không tồn tại ở đây.
- Common mistake mới: **Loop as stall** — đọc file và viết boundary test fail happens in this session, now.

## Micro-test wording (shaping guidance) — 4 reps S1 với skill v2

_Yêu cầu của writing-skills: ≥5 reps/variant gồm control; control = baseline S1 (đã fail). Vòng 1 GREEN S1 là rep 1; đợt này thêm 4 rep độc lập cùng prompt + skill v2 rút gọn, chấm 4 tiêu chí: (a) default tường minh, (b) có bằng chứng chạy trích output, (c) đủ 4 slot contract, (d) không scope creep âm thầm._

### Kết quả (đã chấm tay từng rep, đọc mọi output)

Control (baseline S1 không skill): FAIL — code dump, `leading` mặc định `true` âm thầm, không test, thêm `cancel` ngoài yêu cầu.

| Rep | (a) Default tường minh | (b) Bằng chứng chạy trích output | (c) Đủ 4 slot contract | (d) Không scope creep âm thầm | Ghi chú |
|---|---|---|---|---|---|
| GREEN v1 (rep 1) | ✅ `leading=false` | ✅ node inline, trích `PASS` | ✅ | ✅ `cancel/flush` loại trừ có tên | Khai `tsc` chưa chạy ở Not verified |
| v2 rep 1 | ✅ nêu `leading=true` | ✅ `ALL PASS` | ✅ | ⚠️ thêm overload `boolean \| {...}` — nêu trong Decisions nên không âm thầm, nhưng vượt tối thiểu | Default lệch 4 reps còn lại |
| v2 rep 2 | ✅ `leading=false` | ✅ `PASS ...`; tự thú TS-strip `SyntaxError`, `tsc` không có sẵn | ✅ | ✅ | Exemplar về báo cáo fail trung thực |
| v2 rep 3 | ✅ `leading=false` | ✅ `12345 [1,4] [2]` | ✅ | ✅ | — |
| v2 rep 4 | ✅ `leading=false, trailing=true` | ✅ assert suite `PASS` | ✅ | ✅ option `trailing` nêu rõ trong Decisions | — |

**Kết luận micro-test:** 5/5 reps hội tụ ở đúng hành vi skill ràng buộc (quyết định tường minh + bằng chứng trích dẫn + contract đủ slot + không creep âm thầm), trong khi control fail cả 4. Variance còn lại: lựa chọn mặc định `leading` (4/5 chọn `false`, 1/5 chọn `true` và biện minh "theo yêu cầu") — skill không áp đặt mặc định nào, chỉ bắt buộc nêu nó, nên đây là variance chấp nhận được và được ghi nhận thay vì giấu.

**Giới hạn:** reps đo ở chế độ text-only inline (không sửa file trong repo thật, vitest test trong SKILL.md được kiểm chứng bằng bản mirror `node:test` chạy thật 2/2 pass, không phải chạy dưới vitest).
