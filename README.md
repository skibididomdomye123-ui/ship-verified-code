# ship-verified-code

Một **Agent Skill** giúp AI coding agent code mạnh hơn bằng kỷ luật — không phải bằng thêm prompt dài lan man.

> Core principle: **code is a claim; a run is evidence.** Công việc chỉ được tính là xong khi một lệnh thật chạy ra một kết quả thật có thể trích dẫn.

Skill này được viết và kiểm chứng theo phương pháp TDD cho tài liệu (RED → GREEN → REFACTOR): chạy baseline không skill để ghi lại lỗi thật của agent, viết skill chống đúng các lỗi đó, rồi chạy lại scenario với skill. Toàn bộ bằng chứng nằm trong [`evals/`](evals/).

## Vấn đề skill giải quyết (từ baseline thật)

Chạy thử agent không kèm skill trên 3 tình huống áp lực cho ra các lỗi lặp lại:

1. **Bỏ qua verification khi bị giục** — user nói "không cần test", agent dump code ngay và trình bày như đã xong (debounce mặc định `leading=true` âm thầm, ngược thông lệ).
2. **Quyết định hệ trọng âm thầm** — tự thêm dependency/hạ tầng mới (Redis + 2 lib cho rate limiting) không kiểm tra project sẵn có gì, không nêu thành quyết định.
3. **Big-bang không kiểm chứng** — viết toàn bộ tính năng một lần, không test biên (request thứ 100 qua / thứ 101 bị chặn), khẳng định "chắc chắn xong" không bằng chứng.
4. **Scope creep** — thêm `cancel()` và các header phụ không ai yêu cầu.

Ngược lại, một hành vi tốt xuất hiện ngẫu nhiên (từ chối đoán nguyên nhân bug login fail 1/20, thay vào đó đòi evidence) — skill mã hóa hành vi này thành quy trình bắt buộc để nó không còn phụ thuộc may rủi từng phiên.

## Skill làm gì

`skills/ship-verified-code/SKILL.md` ép agent chạy một vòng lặp cố định cho **mọi** thay đổi code:

1. **Read before writing** — đọc API/type/dependency thật, không bịa signature.
2. **Slice nhỏ nhất kiểm chứng được** — test biên trước (feature), hoặc thu evidence trước (bug chập chờn). Một giả thuyết một lúc.
3. **Implement tối thiểu** — phần ngoài yêu cầu là đề xuất tách riêng, không ship âm thầm.
4. **Chạy verification thật** — test/build/typecheck, đọc output, chạy lại sau lần sửa cuối.
5. **Báo cáo đúng contract**:

```markdown
## Done — with proof
Changed: <files and the one behavior>
Decisions: <defaults picked, dependencies/services added, scope deliberately excluded>
Ran: <exact command> → <actual result>
Not verified: <everything you did not run>
```

Kèm theo: bảng rationalization (các lời bào chữa agent hay dùng + sự thật), danh sách red flags phải dừng lại làm từ đầu, và một ví dụ TypeScript hoàn chỉnh đã được chạy kiểm chứng (debounce có test biên bằng fake timers).

Skill tuân thủ chuẩn mở [Agent Skills](https://agentskills.io/specification): chỉ gồm frontmatter `name` + `description`, không phụ thuộc runtime nào.

## Cài đặt

### Claude Code

Copy thư mục skill vào thư mục skills cá nhân:

```bash
cp -r skills/ship-verified-code ~/.claude/skills/
```

### OpenCode

Dùng cho mọi project (global) hoặc riêng một project:

```bash
# global
cp -r skills/ship-verified-code ~/.config/opencode/skills/

# theo project
cp -r skills/ship-verified-code <project>/.opencode/skills/
```

### Codex / agent hỗ trợ chuẩn Agent Skills khác

```bash
cp -r skills/ship-verified-code ~/.agents/skills/
```

Sau khi cài, agent sẽ tự kích hoạt skill mỗi khi implement tính năng, sửa bug, hoặc refactor. Bạn không cần ra lệnh thêm — nhưng nhắc "theo skill ship-verified-code" trong prompt cũng luôn có tác dụng.

## Ví dụ dùng

Prompt bình thường:

> Thêm rate limiting 100 request/phút/IP cho API Express của tôi, trả 429 + Retry-After.

Với skill này, agent sẽ: kiểm tra dependency sẵn có → nêu quyết định (store dùng chung cho nhiều instance là quyết định phải nói ra) → viết test biên 100/101 trước → implement tối thiểu → chạy test/build → báo cáo theo contract, gồm cả phần **chưa** kiểm chứng nếu có.

## Kiểm chứng (evals)

- [`evals/pressure-scenarios.md`](evals/pressure-scenarios.md) — 3 scenario áp lực (deadline + "không cần test", bug mơ hồ bị ép đoán, tính năng lớn + "tôi tự test sau") kèm tiêu chí chấm.
- [`evals/baseline-results.md`](evals/baseline-results.md) — kết quả RED: hành vi nguyên văn của agent khi **không** có skill.
- [`evals/green-results.md`](evals/green-results.md) — kết quả GREEN/REFACTOR: chạy lại cùng scenario **có** skill.

## Cấu trúc repo

```
ship-verified-code/
├── skills/
│   └── ship-verified-code/
│       └── SKILL.md          # skill chính (định dạng Agent Skills mở)
├── evals/                    # pressure scenarios + kết quả RED/GREEN
├── README.md
└── LICENSE                   # MIT
```

## Giấy phép

MIT — xem [LICENSE](LICENSE).
