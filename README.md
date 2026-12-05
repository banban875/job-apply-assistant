# Job Apply Assistant

A personal job-application pipeline: screen postings against your own
rules, rank what survives, and get a ready-to-send application message
for each — instead of re-reading every listing and starting from a
blank page.

## Why

Job hunting burns most of its time on listings that were never a fit:
deposit-fee scams, pure phone-sales roles, commission-only "high pay"
posts, piece-rate jobs whose real first-month pay is near zero. Those
can be filtered by rules. This tool encodes the rules once, then every
new batch of listings is screened in seconds.

## How it works

1. **Hard rejects** — any posting containing a deal-breaker keyword
   (deposit, training fee, phone sales, …) is dropped with the reason.
2. **Scoring** — penalties for piece-rate / no-base-pay / slow ramp-up
   wording; bonuses for face-to-face work, guaranteed base salary,
   insurance; a salary-floor check parses ranges like `7-10k`.
3. **Drafting** — each surviving job gets a tailored application
   message built from your profile, written to `outbox.md` for
   review-and-send.

The tool prepares applications; the actual send on any platform is a
manual click by the user. No platform credentials are stored or used.

## Usage

```bash
python3 apply.py --profile examples/profile.example.json \
                 --jobs examples/jobs.example.json
```

Copy the examples, replace them with your own profile and a batch of
real listings (title / company / salary / description), and rerun.
All sample data in `examples/` is fictional.

## Notes

- Python 3, no dependencies.
- Rules live in the profile file, so the filter is fully personal:
  change the keywords and the salary floor to match your own lines.

---

自动投放简历助手：把岗位列表按个人规则先筛后排——押金、培训费、
纯电话岗直接毙掉；计件、无底薪扣分；面谈、无责底薪、五险加分；
再按简历为每个过关的岗位生成一条可直接发送的申请话术。工具只做
准备工作，每个平台的最终发送由本人点击，不保存任何平台账号密码。
示例数据全部为虚构。
