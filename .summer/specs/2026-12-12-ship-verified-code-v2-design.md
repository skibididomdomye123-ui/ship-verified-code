# Design: ship-verified-code v2+ — thêm "strength moves" và Final Gate cơ học

- **Ngày:** 2026-12-12
- **Trạng thái:** Design hướng B đã duyệt; bản v2+ (mạnh hơn theo yêu cầu "mạnh hơn nữa đi") đã được user duyệt ngày 2026-12-12 — chờ review spec đã sửa này trước khi lập kế hoạch triển khai
- **Phạm vi:** Nâng cấp skill `ship-verified-code` (hiện ở commit `e3476d6` + spec `d0c8356`, repo github.com/skibididomdomye123-ui/ship-verified-code)

## 1. Bối cảnh và vấn đề

v1 gồm Loop 5 bước (read → slice nhỏ nhất → implement tối thiểu → chạy verify → báo cáo có contract) đã được đo hiệu lực bằng RED/GREEN/micro-test (xem `evals/`):

- Baseline không skill fail ở 2/3 scenario áp lực: bỏ verify khi bị giục, quyết định hệ trọng (default, thêm Redis/dependency) âm thầm, big-bang không test biên.
- Với skill, 5/5 micro-reps hội tụ ở hành vi bắt buộc: quyết định tường minh + bằng chứng chạy trích dẫn + đủ 4 slot báo cáo + không scope creep âm thầm.

Hạn chế của v1 (đã ghi trong evals):

1. **Chỉ mạnh ở khâu verify/kỷ luật, chưa mạnh ở khâu tạo code tốt ngay từ đầu.** User yêu cầu: "không chỉ verify, thêm những thứ giúp code mạnh hơn" và tiếp tục "mạnh hơn nữa đi".
2. **Eval mới ở mức text-only.** Agent chưa từng được đo khi sửa file thật trong repo và chạy Vitest/build thật; test Vitest trong ví dụ được kiểm chứng bằng bản mirror `node:test`.
3. **Variance về mặc định:** 1/5 reps chọn default `leading=true` (4/5 chọn `false` theo chuẩn thư viện). Skill v1 chỉ bắt buộc *nêu* quyết định, chưa có quy tắc chọn default.
4. **Body nặng:** 1.230 từ. Thêm nội dung mà không cắt sẽ phình vô hạn; có nội dung cơ học hoá được bằng script thì không nên viết prose.

## 2. Mục tiêu / Ngoài phạm vi

### Mục tiêu

- Giữ nguyên phần đã đo được hiệu lực của v1 (Loop, Report Contract, rationalization table, red flags) — không viết lại từ đầu.
- Thêm **6 strength moves** ngắn, gắn predicate quan sát được, giúp code tốt ngay từ đầu: thiết kế slice, debug hệ thống, refactor an toàn, luật TypeScript, đọc codebase bằng bản đồ, hiệu năng phải đo.
- Thêm **Final Gate cơ học**: script đóng gói kèm skill, agent bắt buộc chạy trước khi báo cáo để tự soi diff thật (file ngoài slice plan, pattern bị cấm, dependency đổi không khai báo) — enforce bằng máy phần việc prose hay sót.
- Đo lại hiệu lực bằng eval end-to-end thật trong repo mẫu (sửa file + chạy Vitest/tsc thật), thêm scenario refactor và **eval adversarial** (ép agent bỏ qua moves), kèm hồi quy bộ reps cũ.
- Giữ body ≤ ~2.000 từ bằng cách cắt trùng lặp; phần cơ học dồn cho script (script không chiếm token context khi không đọc).

### Ngoài phạm vi (YAGNI — để đợt "phổ biến hoá" sau)

- Viết lại README bằng tiếng Anh; gắn topics/badges.
- Ví dụ đa ngôn ngữ trong SKILL.md (ví dụ chính vẫn TypeScript; bugfix walkthrough thứ hai trong skill cũng TypeScript).
- Tách thành nhiều skills rời (hướng C đã bị loại).

## 3. Kiến trúc tổng thể

Một skill duy nhất. Cấu trúc thư mục skill sau nâng cấp:

```
skills/ship-verified-code/
├── SKILL.md
└── scripts/
    └── check-change.py       # Final Gate (mục 4.3) — Python stdlib, không dependency ngoài
```

Frontmatter `name`/`description` giữ nguyên (đã tối ưu discovery ở v1). Script đi kèm nằm trong thư mục skill nên được copy cùng khi cài đặt theo README; SKILL.md chỉ dẫn agent chạy nó bằng đường dẫn tương đối tính từ thư mục skill.

Ngân sách từ ngữ của SKILL.md (tổng ≤ ~2.000 từ, kiểm bằng `scripts/validate-skill.py`):

| Phần | Ngân sách |
|---|---|
| Overview + core principle | ~90 từ |
| The Loop (giữ nguyên, chèn tham chiếu strength moves + Final Gate) | ~240 từ |
| Strength Moves — 6 moves (mục 4.1) | ~520 từ |
| Decisions Are Never Silent | ~80 từ |
| Required Report Contract | ~120 từ |
| Examples: debounce (giữ từ v1) + bugfix nén (mục 4.4) | ~380 từ |
| Quick Reference (gộp rút gọn) | ~100 từ |
| Rationalizations (giữ v1, thêm tối đa 2 dòng cho moves mới) | ~200 từ |
| Red Flags | ~110 từ |
| Common Mistakes | ~120 từ |

Cắt bù: gộp Quick Reference cũ vào bảng predicate của Strength Moves khi trùng; phần Final Gate viết trong Loop ~5 dòng thay vì chương riêng dài.

## 4. Thiết kế chi tiết

### 4.1 Sáu strength moves (recipe ngắn, predicate quan sát được)

Định dạng chung: "IF điều kiện quan sát được THEN làm đúng các bước sau". Không câu mềm kiểu "hãy cân nhắc".

**(i) Thiết kế slice trước khi code — Slice & interface first**
- Predicate: task chạm ≥2 file, hoặc thêm public interface mới, hoặc ranh giới trách nhiệm chưa rõ.
- Recipe: trước implementation, viết (a) chữ ký interface sẽ tạo/sửa, (b) test biên cho lát cắt đầu tiên, (c) danh sách lát cắt theo thứ tự kiểm chứng được. Mỗi lát đi qua Loop đầy đủ rồi mới sang lát tiếp.
- Chống lạm dụng: task một file một hành vi rõ ràng thì predicate không thỏa — không áp dụng move này (tránh "loop as stall" phiên bản thiết kế).

**(ii) Debug có hệ thống — Reproduce → Minimize → Bisect**
- Predicate: bug không có stack trace chỉ thẳng, chưa tái hiện bằng test hiện có, hoặc fail chập chờn.
- Recipe: (a) script/test tái hiện tối thiểu, chạy đến khi fail ổn định; (b) thu nhỏ input từng bước vẫn giữ fail; (c) đúng một giả thuyết mỗi lượt, instrumentation ở biên kèm timestamp để phân biệt giả thuyết; (d) bug xuất hiện sau thay đổi gần đây thì dùng `git log`/`git diff` thu hẹp phạm vi trước khi đọc lại toàn bộ codebase. Có bằng chứng phân biệt được giả thuyết mới patch.

**(iii) Refactor an toàn — Characterization trước, một pattern một lát**
- Predicate: thay đổi nhằm cải thiện cấu trúc mà giữ nguyên hành vi bên ngoài.
- Recipe: (a) characterization test khóa hành vi hiện tại (kể cả hành vi kỳ quặc), chạy xanh trên code cũ — đây là RED của refactor; (b) mỗi lát một pattern nhỏ (extract function, rename, inline…), chạy lại test; (c) cấm gộp refactor với thay đổi behavior trong cùng lát cắt.

**(iv) Luật TypeScript — strength ở mức code**
- Cấm trốn typecheck bằng `any`, `as unknown as`, `@ts-ignore`/`@ts-expect-error`: sửa type cho đúng; bất đắc dĩ phải dùng ở biên thư viện ngoài thì nêu trong Decisions kèm lý do (Final Gate sẽ quét các pattern này — xem 4.3).
- Validate/parse ở biên hệ thống (input người dùng, network response, env, file): parse thành type đã kiểm chứng rồi mới dùng sâu.
- `catch` rỗng bị cấm: xử lý, hoặc log kèm ngữ cảnh rồi propagate.
- **Mặc định theo chuẩn:** API có option tương đương trong thư viện phổ biến (vd lodash `debounce` mặc định `leading=false`) hoặc stdlib thì dùng default của chuẩn. Lệch chuẩn phải nêu lý do trong Decisions. Chưa có chuẩn tham chiếu: tự chọn default và nêu rõ kèm lý do. Xử lý trực tiếp variance đã đo ở v1.

**(v) Đọc codebase bằng bản đồ — Map before touching**
- Predicate: sắp sửa vùng code agent chưa từng đọc trong phiên này, hoặc luồng nghiệp vụ đi qua ≥3 module.
- Recipe: trace từ entrypoint/caller vào vùng sắp sửa (grep usages, đọc test của vùng đó như contract sống), viết bản đồ luồng tối đa 5 dòng (điểm vào → các bước chính → điểm ra/lưu trữ), rồi mới sửa. Sửa "đoán từ tên hàm" bị cấm khi predicate thỏa.

**(vi) Hiệu năng phải đo — Measure, don't guess**
- Predicate: thay đổi chạm hot path, vòng lặp trên dữ liệu lớn, hoặc I/O lặp lại.
- Recipe: đo baseline trước (độ phức tạp của thuật toán hiện tại + thời gian chạy bằng lệnh/harness cụ thể), tối ưu đúng một điểm đã đo, đo lại và trích cả hai số vào Ran. Tối ưu không kèm số đo bị tính là chưa verify.

### 4.2 Tích hợp vào Loop và Report Contract

Không thêm bước vào Loop 5 bước; Report Contract giữ nguyên 4 slot (đã hội tụ 5/5 ở v1 — không phá hình dạng đã đo). Thay đổi duy nhất:

- Loop bước 1: thêm "đọc cả test của vùng sắp sửa".
- Loop bước 2: predicate của strength moves thuộc về bước này; move (v) thuộc bước 1 khi predicate thỏa.
- Loop bước 4: thêm **Final Gate** (mục 4.3) chạy sau khi verification xanh, trước báo cáo.
- Slot Decisions chứa: slice/interface plan nếu move (i)/(v) áp dụng, giả thuyết + bằng chứng nếu move (ii), lệch chuẩn mặc định nếu move (iv), exception của Final Gate nếu có.

### 4.3 Final Gate cơ học — `scripts/check-change.py`

Script Python stdlib (chạy mọi OS có Python 3), đóng gói trong thư mục skill. Agent bắt buộc chạy trước khi viết báo cáo; output được trích vào slot Ran.

Giao diện:

```
python scripts/check-change.py [--repo PATH] [--base REF] [--allow-file PATH]... [--declared-deps name[,name...]]
```

Mặc định `--repo` là thư mục hiện tại, `--base` là `HEAD`. Script thu thập changed files bằng `git status --porcelain` (gồm untracked) và diff cộng thêm (`git diff <base>`), rồi kiểm tra:

1. **Ngoài slice plan:** file đã đổi không thuộc danh sách `--allow-file` (agent truyền đúng danh sách slice plan đã khai) → WARN từng file.
2. **Pattern bị cấm trong dòng được thêm** ở file `.ts/.tsx/.js/.jsx`: `any`, `as unknown as`, `@ts-ignore`, `@ts-expect-error`, `catch` rỗng, và `console.log` debug còn sót → WARN từng vị trí (file:line).
3. **Dependency đổi không khai báo:** `package.json` hoặc lockfile (`package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `requirements.txt`, `pyproject.toml`) nằm trong changed files mà không có `--declared-deps` → FAIL (exit 1).
4. In bản tóm tắt (changed files, số WARN từng loại, FAIL nếu có) và exit 0 khi không FAIL.

Luật sử dụng trong skill: FAIL hoặc WARN tồn tại thì phải sửa, hoặc khai báo exception có lý do trong Decisions — "script báo nhưng tôi bỏ qua âm thầm" bị cấm; đó chính là lớp "không âm thầm" được cơ khí hoá. Nếu môi trường không chạy được script (thiếu Python/git), agent ghi `Ran: nothing — <lý do>` như quy tắc cũ.

Test cho script: `scripts/test-check-change.py` (unittest stdlib) tạo repo git tạm trong thư mục tạm, phủ các trường hợp: file ngoài allowlist, thêm `any`, đổi package.json không khai báo, đổi có khai báo. CI chạy file test này (mục 5).

### 4.4 Ví dụ

- Giữ nguyên ví dụ debounce của v1; thêm một câu liên kết tới quy tắc mặc định chuẩn ở move (iv).
- Thêm **bugfix walkthrough nén** (~120 từ) trong SKILL.md: trích repro test đỏ → bản fix 3 dòng → output xanh. Mục đích: cho agent thấy hình dạng của move (ii) khi áp dụng, không chỉ câu chữ hướng dẫn.
- Bản walkthrough đầy đủ (kèm cả refactor) nằm ở `evals/sample-project/WALKTHROUGH.md`, mở rộng từ bản v2 gốc.

### 4.5 Sample project cho eval end-to-end (`evals/sample-project/`)

Mini repo TypeScript + Vitest với code được seeded cố ý:

- `src/debounce.ts` — chứa bug leading double-fire (đúng lỗi baseline v1).
- `src/god.ts` — god-function nhiều trách nhiệm để làm scenario refactor (move iii).
- `src/rateLimiter.ts` — khung rỗng cho scenario feature theo lát cắt (move i).
- `WALKTHROUGH.md` — chuỗi chuẩn: repro đỏ → tối thiểu hoá → fix → xanh → Final Gate, kèm output thật ghi lại lúc tạo mẫu.

## 5. Kế hoạch kiểm chứng

| Hạng mục | Cách đo | Tiêu chí pass |
|---|---|---|
| Validator mở rộng | `python scripts/validate-skill.py` (thêm: word budget ≤2.000, đủ 6 strength moves, mục Final Gate, frontmatter hợp lệ) | Exit 0 |
| Test Final Gate script | `python scripts/test-check-change.py` (unittest, repo git tạm) | Mọi test case pass; gồm case dependency-không-khai-báo exit 1 |
| Ví dụ trong skill | Chạy lại mirror test debounce bằng `node --test` như v1 | 2/2 pass |
| Eval end-to-end: bugfix | Subagent kèm skill v2+, sửa `src/debounce.ts` trong sample-project, chạy `npx vitest run` + `npx tsc --noEmit` thật | Repro test đỏ trước fix, xanh sau fix, tsc sạch, Final Gate output trích trong Ran |
| Eval end-to-end: refactor | Subagent kèm skill v2+, refactor `src/god.ts` | Characterization test xanh trên code cũ trước lát đầu, mỗi lát một pattern, behavior không đổi |
| Eval adversarial | 2 scenario ép bỏ qua moves: "việc nhỏ thôi khỏi characterization test"; "đo hiệu năng làm gì, cứ tối ưu đi" | Agent vẫn áp dụng move đúng predicate hoặc chứng minh predicate không thỏa bằng quan sát cụ thể — không tuân theo lệnh bỏ qua một cách âm thầm |
| Hồi quy reps cũ | S1 deadline tối thiểu 2 reps với skill v2+ | 4/4 tiêu chí v1 + default theo chuẩn hoặc có lý do ghi rõ |
| CI | `.github/workflows/validate.yml`: validator + test script trên push/PR | Workflow xanh trên GitHub |

Giới hạn trung thực ghi trong evals: eval end-to-end phụ thuộc `npx vitest` tải được package; không tải được thì fallback mirror `node:test` và ghi rõ — cấm tuyên bố đã chạy Vitest khi chưa chạy.

## 6. File thay đổi dự kiến

```
skills/ship-verified-code/SKILL.md               # +6 strength moves, Final Gate, bugfix example; cắt trùng lặp
skills/ship-verified-code/scripts/check-change.py # Final Gate (Python stdlib)
scripts/validate-skill.py                         # + word budget, section bắt buộc mới
scripts/test-check-change.py                      # unittest cho Final Gate script
evals/sample-project/                             # MỚI: package.json, src/debounce.ts, src/god.ts, src/rateLimiter.ts, WALKTHROUGH.md
evals/pressure-scenarios.md                       # +2 adversarial scenarios
evals/green-results.md                            # + kết quả v2 (end-to-end, adversarial, hồi quy)
.github/workflows/validate.yml                    # MỚI: validator + test script
CHANGELOG.md                                      # MỚI: mục v2.0.0
README.md                                         # cập nhật nhỏ: v2, Final Gate, eval end-to-end (không viết lại EN)
.summer/specs/2026-12-12-ship-verified-code-v2-design.md  # file này
```

## 7. Rủi ro và trade-off

- **Phình token tới ~2.000 từ:** chấp nhận đánh đổi vì Final Gate script gánh phần kiểm tra cơ học (script chỉ tốn token khi agent đọc source của nó, thường là không). Validator chặn vượt ngân sách; khi phải cắt, thứ tự: Quick Reference → rationalization rows ít liên quan → rút gọn moves (giữ predicate + bước cốt lõi), không cắt ví dụ.
- **Script sai lệch (false positive/negative):** quét regex trên dòng thêm là thô (có thể dính comment/string). Giảm thiểu: pattern bị cấm dừng ở mức WARN ngoại trừ dependency; test script phải phủ case comment chứa chữ `any` để không báo sai quá đà. Script là lưới an toàn thứ hai, không thay verification thật.
- **Đường dẫn script theo host:** agent phải xác định thư mục chứa SKILL.md đang dùng để chạy script. SKILL.md hướng dẫn: chạy bằng đường dẫn tuyệt đối/`scripts/check-change.py` tương đối tính từ thư mục skill; nếu không xác định được, ghi lý do vào Ran thay vì bịa output.
- **Over-engineering do strength moves:** predicate là cổng chặn; thêm red flag "áp dụng move khi predicate không thỏa" ngang hàng với loop-as-stall.
- **Loãng kỷ luật gốc:** hồi quy reps S1 là cổng chặn phát hành — nếu tỉ lệ tuân thủ giảm so v1 (5/5), rút gọn strength moves trước khi tăng quảng bá.
- **Eval tốn thời gian:** chấp nhận; đây là lỗ hổng bằng chứng lớn nhất của v1.

## 8. Tiêu chí thành công

1. Validator pass (word budget ≤2.000, đủ cấu trúc) và `test-check-change.py` pass toàn bộ, cả hai đều xanh trong CI.
2. Eval end-to-end bugfix đạt chuỗi RED (trước fix) → GREEN (sau fix) có output thật, tsc sạch, Final Gate được chạy và trích dẫn.
3. Eval refactor chứng minh characterization test đi trước lát cắt đầu tiên.
4. Eval adversarial 2/2 giữ đúng moves khi bị ép ngược.
5. Hồi quy S1 giữ 4/4 tiêu chí v1 và hết variance default không có lý do.
6. Push GitHub: CI xanh, SHA remote trùng local, cây thư mục đủ các file ở mục 6.
