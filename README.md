# ABWU & Blog Daily Monitor

홈페이지(`abwubeautyacademy.vercel.app`), 티스토리(`buy-going`, `abwu`), 제이준 게임노트(`jaejune-game.blogspot.com` 및 `?m=1`)의 HTTP 상태와 사이트맵을 매일 자동 점검하는 저장소입니다.

## GitHub Actions 활성화 방법 (1회)
GitHub App 보안 정책상 `.github/workflows/` 파일은 직접 푸시할 수 없어, 아래 내용으로 저장소 내 **Actions → set up a workflow yourself** (또는 `Add file → Create new file` → `.github/workflows/daily-monitor.yml`)에 붙여넣어 커밋해 주세요.

```yaml
name: Daily Site & Blog Monitor

on:
  schedule:
    - cron: "30 22 * * *" # 매일 한국시간 오전 07:30
  workflow_dispatch:

permissions:
  contents: read
  issues: write

jobs:
  check-sites:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Run site & sitemap checks
        id: monitor
        continue-on-error: true
        run: python3 monitor.py
      - name: Open GitHub Issue on failure
        if: steps.monitor.outcome == 'failure'
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const status = JSON.parse(fs.readFileSync('last-status.json', 'utf-8'));
            await github.rest.issues.create({
              owner: context.repo.owner,
              repo: context.repo.repo,
              title: `[Monitor Alert] Site check failed (${status.checked_at})`,
              body: `Automated check detected an issue:\n\n${status.failures.join('\n')}`
            });
            core.setFailed('Site monitor failed; issue created.');
```
