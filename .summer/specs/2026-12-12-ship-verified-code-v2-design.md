# Design: ship-verified-code v2 — thêm "strength moves" ngoài verify

- **Ngày:** 2026-12-12
- **Trạng thái:** Design đã được user duyệt (hướng B) — chờ review spec này trước khi lập kế hoạch triển khai
- **Phạm vi:** Nâng cấp skill `ship-verified-code` (hiện ở commit `e3476d6`, repo github.com/skibididomdomye123-ui/ship-verified-code)

## 1. Bối cảnh và vấn đề

v1 gồm Loop 5 bước (read → slice nhỏ nhất → implement tối thiểu → chạy verify → báo cáo có contract) đã được đo hiệu lực bằng RED/GREEN/micro-test (xem `evals/`):

- Baseline không skill fail ở 2/3 scenario áp lực: bỏ verify khi bị giục, quyết định hệ trọng (default, thêm Redis/dependency) âm thầm, big-bang không test biên.
- Với skill, 5/5 micro-reps hội tụ ở hành vi bắt buộc: quyết định tường minh + bằng chứng chạy trích dẫn + đủ 4 slot báo cáo + không scope creep âm thầm.

Hạn chế đã ghi nhận của v1:

1. **Chỉ mạnh ở khâu verify/kỷ luật, chưa mạnh ở khâu tạo code tốt ngay từ đầu.** User yêu cầu đợt upgrade "không chỉ verify, thêm những thứ giúp code mạnh hơn".
2. **Eval mới ở mức text-only.** Agent chưa từng được đo trong bối cảnh sửa file thật trong một repo và chạy Vitest/build thật; test Vitest trong ví dụ được kiểm chứng bằng bản mirror `node:test`.
3. **Variance về mặc định:** 1/5 reps chọn default `leading=true` (4/5 chọn `false` theo chuẩn thư viện). Skill v1 chỉ bắt buộc *nêu* quyết định, chưa có quy tắc chọn default.
4. **Body nặng:** 1.230 từ — tốn token mỗi lần load, trong khi adding nội dung mới mà không cắt sẽ phình thêm.

## 2. Mục tiêu / Ngoài phạm vi

### Mục tiêu

- Giữ nguyên phần đã đo được hiệu lực của v1 (Loop, Report Contract, rationalization table, red flags) — không viết lại từ đầu.
- Thêm 4 "strength moves" ngắn, gắn với điều kiện quan sát được (observable predicate), giúp code tốt hơn ngay từ đầu: thiết kế slice, debug có hệ thống, refactor an toàn, luật TypeScript.
- Đo lại hiệu lực bằng eval end-to-end thật trong repo mẫu (sửa file + chạy Vitest/tsc thật), kèm hồi quy bộ reps cũ.
- Giữ body ≤ ~1.700 từ bằng cách cắt trùng lặp (gộp Quick Reference vào bảng strength moves).

### Ngoài phạm vi (YAGNI — để đợt "phổ biến hoá" sau)

- Viết lại README bằng tiếng Anh; gắn topics/badges; viết lại landing page.
- Ví dụ đa ngôn ngữ (tiếp tục một ví dụ TypeScript duy nhất trong SKILL.md).
- Tách thành nhiều skills rời (hướng C đã bị loại ở bước thiết kế).
- Thêm worked example sửa bug vào chính SKILL.md (walkthrough đầy đủ đặt ở `evals/sample-project/` — xem mục 4.4).

## 3. Kiến trúc tổng thể

Một skill duy nhất, một file `SKILL.md`, không đổi frontmatter `name`/`description` (đã tối ưu discovery ở v1). Ổn định interface: agent host (Claude Code/OpenCode/Codex) không cần thay đổi gì; người dùng đang cài v1 chỉ cần cập nhật file.

Ngân sách từ ngữ (tổng ≤ ~1.700 từ, kiểm bằng `scripts/validate-skill.py`):

| Phần | Ngân sách |
|---|---|
| Overview + core principle | ~90 từ |
| The Loop (giữ nguyên, chèn tham chiếu strength moves) | ~220 từ |
| Strength Moves (mục mới, mục 4.1) | ~380 từ |
| Decisions Are Never Silent | ~80 từ |
| Required Report Contract | ~120 từ |
| Example TypeScript (giữ nguyên debounce) | ~260 từ |
| Quick Reference (gộp rút gọn) | ~100 từ |
| Rationalizations (+2 dòng mới nếu cần cho strength moves) | ~200 từ |
| Red Flags | ~110 từ |
| Common Mistakes | ~130 từ |

## 4. Thiết kế chi tiết

### 4.1 Bốn strength moves (có điều kiện, không phải bài luận)

Nguyên tắc chọn form theo writing-skills: mỗi move là một **recipe ngắn có predicate quan sát được** ("IF điều kiện X quan sát được THEN làm Y theo đúng các bước này"). Không dùng câu mềm ("hãy cân nhắc thiết kế tốt").

**(i) Thiết kế slice trước khi code — Slice & interface first**
- Predicate: task chạm ≥2 file, hoặc thêm public interface mới, hoặc ranh giới trách nhiệm chưa rõ.
- Recipe: trước khi viết implementation, viết (a) chữ ký interface sẽ tạo/sửa, (b) test biên cho lát cắt đầu tiên, (c) danh sách lát cắt theo thứ tự kiểm chứng được. Mỗi lát cắt đi qua Loop đầy đủ rồi mới sang lát tiếp theo.
- Chống lạm dụng: task một file, một hành vi rõ ràng thì bỏ qua move này — predicate không thỏa thì không áp dụng (tránh "loop as stall" phiên bản thiết kế).

**(ii) Debug có hệ thống — Reproduce → Minimize → Bisect**
- Predicate: bug không có stack trace chỉ thẳng, hoặc chưa tái hiện được bằng test hiện có, hoặc fail chập chờn.
- Recipe: (a) viết script/test tái hiện tối thiểu và chạy cho đến khi fail ổn định; (b) thu nhỏ input từng bước vẫn giữ fail; (c) nêu đúng một giả thuyết, thêm instrumentation ở biên (log có timestamp quanh điểm nghi ngờ) để phân biệt giả thuyết; (d) nếu bug xuất hiện sau thay đổi gần đây, dùng `git log`/`git diff` thu hẹp phạm vi thay đổi thay vì đọc lại toàn bộ codebase. Chỉ khi có bằng chứng phân biệt được giả thuyết mới được patch (kế thừa quy tắc v1, nay có quy trình cụ thể thay vì chỉ cấm đoán).

**(iii) Refactor an toàn — Characterization trước, một pattern một lát**
- Predicate: thay đổi nhằm cải thiện cấu trúc mà giữ nguyên hành vi bên ngoài.
- Recipe: (a) viết characterization test khóa hành vi hiện tại (kể cả hành vi "kỳ quặc" đang có) và chạy cho xanh trên code cũ — đây là RED của refactor; (b) mỗi lát cắt chỉ đổi một pattern nhỏ (extract function, rename, inline…), chạy lại test; (c) tuyệt đối không gộp refactor với thay đổi behavior trong cùng lát cắt.

**(iv) Luật TypeScript — strength ở mức code**
- Cấm thoát typecheck bằng `any`, `as unknown as`, `@ts-ignore`/`@ts-expect-error` để né lỗi: sửa type cho đúng; nếu bất đắc dĩ phải dùng (biên thư viện ngoài), nêu trong Decisions kèm lý do.
- Validate/parse dữ liệu ở biên hệ thống (input người dùng, network response, env, file đọc vào) — parse thành type đã kiểm chứng trước khi dùng sâu trong code; không tin dữ liệu ngoài ở bất kỳ tầng nào.
- `catch` rỗng bị cấm: hoặc xử lý, hoặc log kèm ngữ cảnh và propagate — nuốt lỗi là nguyên nhân gốc của nhóm bug "fail im lặng" trong evals v1.
- **Quy tắc mặc định chuẩn:** khi API có option tương đương trong thư viện phổ biến (vd lodash `debounce` mặc định `leading=false`) hoặc stdlib, dùng default của chuẩn đó. Lệch khỏi chuẩn chỉ chấp nhận khi nêu lý do trong Decisions. Trường hợp chưa có chuẩn tham chiếu: tự chọn default và nêu rõ trong Decisions kèm lý do. Quy tắc này xử lý trực tiếp variance đã đo ở v1.

### 4.2 Tích hợp vào Loop hiện tại

Không thêm bước mới vào Loop 5 bước. Thay vào đó:

- Bước 1 (Read): thêm "đọc cả test hiện có của vùng sắp sửa — chúng là contract đang sống".
- Bước 2 (slice nhỏ nhất): gắn predicate của từng strength move — khi predicate thỏa, recipe của move đó là một phần bắt buộc của bước 2 trước khi sang bước 3.
- Bước 5 (báo cáo): slot Decisions mở rộng để chứa: interface/slice plan (nếu move (i) áp dụng), giả thuyết đã kiểm chứng bằng bằng chứng nào (nếu move (ii)), dòng nào là lệch chuẩn mặc định (nếu move (iv)).

### 4.3 Report Contract

Giữ nguyên hình dạng 4 slot đã chứng minh ở v1 (recipe, không prohibition). Không thêm slot mới — mọi thông tin của strength moves đi vào Decisions/Not verified sẵn có, để không phá tính hội tụ đã đo (5/5 reps).

### 4.4 Ví dụ và eval mẫu

- SKILL.md: giữ nguyên ví dụ debounce (đã chạy kiểm chứng). Ghi chú thêm một câu nối tới quy tắc mặc định chuẩn.
- `evals/sample-project/` (mới): mini repo TypeScript + Vitest, dùng làm sân đo end-to-end:
  - `src/debounce.ts` chứa bug được seeded cố ý (leading double-fire đúng như lỗi baseline v1 đã mắc).
  - Walkthrough chuẩn (đặt ở `evals/sample-project/WALKTHROUGH.md`, không nằm trong SKILL.md): repro test đỏ → minimize → fix tối thiểu → xanh, kèm output thật.
  - Kịch bản feature: thêm rate-limiter theo lát cắt (boundary test 100/101 trước).

## 5. Kế hoạch kiểm chứng (testing design)

| Hạng mục | Cách đo | Tiêu chí pass |
|---|---|---|
| Validator | `python scripts/validate-skill.py` (mở rộng: kiểm tra word-budget ≤1.700, đủ 4 strength moves, frontmatter hợp lệ) | Exit 0 |
| Ví dụ trong skill | Chạy lại test mirror của debounce bằng `node --test` (như v1) | 2/2 pass |
| Eval end-to-end (mới) | Subagent fresh-context kèm skill v2, sửa file trong `evals/sample-project`, chạy `npx vitest run` + `npx tsc --noEmit` thật | Có test đỏ-chạy-trước-fix (RED thấy được), fix tối thiểu, test xanh sau fix, tsc sạch, báo cáo đủ 4 slot |
| Hồi quy reps cũ | Chạy lại S1 (deadline debounce) tối thiểu 2 reps với skill v2 | 4/4 tiêu chí như v1 (default tường minh, bằng chứng trích dẫn, đủ slot, không creep âm thầm) + default theo chuẩn hoặc có lý do nêu rõ |
| CI | `.github/workflows/validate.yml` chạy validator trên push/PR | Workflow xanh trên GitHub |

Giới hạn trung thực cần ghi trong evals: hạ tầng chạy eval end-to-end phụ thuộc `npx vitest` tải được package (mạng); nếu không, fallback bằng mirror `node:test` như v1 và ghi rõ trong kết quả — không được tuyên bố đã chạy Vitest khi chưa chạy.

## 6. File thay đổi dự kiến

```
skills/ship-verified-code/SKILL.md      # viết lại theo thiết kế: +Strength Moves, cắt trùng lặp
scripts/validate-skill.py               # + kiểm tra word budget, section bắt buộc mới
evals/sample-project/                   # MỚI: package.json, src/debounce.ts (bug seeded), test, WALKTHROUGH.md
evals/green-results.md                  # + mục kết quả v2 (end-to-end + hồi quy reps)
.github/workflows/validate.yml          # MỚI: CI validator
CHANGELOG.md                            # MỚI: mục v2.0.0 tóm tắt thay đổi
README.md                               # cập nhật nhỏ: nhắc v2 + eval end-to-end (không viết lại EN)
.summer/specs/2026-12-12-ship-verified-code-v2-design.md  # file này
```

## 7. Rủi ro và trade-off

- **Phình token:** mục tiêu ≤1.700 từ là ràng buộc cứng có validator; nếu vượt, cắt thứ tự ưu tiên: Quick Reference → rationalization rows ít liên quan nhất → ví dụ giữ nguyên (không cắt example, đây là phần đã chứng minh).
- **Over-engineering do strength moves:** mọi move đều có predicate; task nhỏ không thỏa predicate thì không áp dụng. Thêm red flag: "viết slice plan cho việc 10 dòng" tương đương loop-as-stall.
- **Skill loãng kỷ luật gốc:** nếu hồi quy reps cho thấy tỉ lệ tuân thủ giảm so v1 (5/5), phải rút gọn strength moves trước khi phát hành — tiêu chí hồi quy là cổng chặn, không phải hình thức.
- **Eval end-to-end tốn kém hơn:** subagent phải sửa file + chạy lệnh thật; chấp nhận vì đây là lỗ hổng bằng chứng lớn nhất của v1.

## 8. Tiêu chí thành công của đợt upgrade

1. Validator pass với word-budget ≤1.700 và đủ cấu trúc mới.
2. Eval end-to-end trong sample-project đạt đủ chuỗi RED→GREEN có output trích dẫn thật, tsc sạch.
3. Hồi quy S1 giữ 4/4 tiêu chí format/bằng chứng như v1 và xử lý variance default (theo chuẩn hoặc có lý do).
4. Push GitHub: CI xanh, `git ls-remote` SHA trùng local, cây thư mục trên GitHub đủ file ở mục 6.
