# Contributing

Thanks for wanting to improve this project. This repo follows a **branch + pull request** model: `main` is always releasable, and every change — including documentation — arrives through a reviewed PR.

**English** | [中文](#中文贡献指南)

---

## 1. Branch model

`main` is protected in spirit and (once enabled) in settings. Never commit directly to it.

| Branch | Purpose | Lifetime |
| --- | --- | --- |
| `main` | Always releasable. Only receives merges from PRs. | permanent |
| `<type>/<slug>` | A single change. | delete after merge |
| `<type>/<issue>-<slug>` | A change tied to an issue. | delete after merge |

`<type>` is one of the commit types below. Keep the slug lowercase and hyphenated.

```bash
git checkout -b feat/12-webcam-mirror
git checkout -b fix/neck-shadow-clipping
git checkout -b docs/contributing-guide
```

## 2. Commit messages

[Conventional Commits](https://www.conventionalcommits.org/) are mandatory — the release notes and version bumps are derived from them.

```
<type>(<scope>): <subject>
```

| Type | Use for |
| --- | --- |
| `feat` | A new capability visible to users |
| `fix` | A bug fix |
| `perf` | Performance work with no behaviour change |
| `refactor` | Internal restructuring, no behaviour change |
| `docs` | Documentation only |
| `style` | Formatting, whitespace, no logic change |
| `test` | Tests only |
| `build` / `ci` | Build system, workflows, packaging |
| `chore` | Everything else (deps, gitignore) |

Rules:

- Subject in imperative mood, no trailing period, ≤ 72 characters.
- Optional scope names the subsystem: `engine`, `physics`, `assets`, `scripts`, `ci`.
- Breaking changes get a `!` after the type **and** a `BREAKING CHANGE:` footer.

```bash
git commit -m "fix(physics): clamp dt to prevent pendulum explosion on tab switch"
git commit -m "feat(engine)!: switch to premultiplied alpha blending" -m "BREAKING CHANGE: custom shaders must now output premultiplied colour."
```

## 3. Opening a pull request

1. Push your branch: `git push -u origin <branch>`
2. Open a **draft** PR against `main` — draft first, ready when CI is green.
3. Fill in the PR template. Link issues with `Refs #12`, **never** `Closes #12` — closing is a human decision made at merge time.
4. Keep the PR scoped to one concern. Two unrelated fixes = two PRs.
5. Rebase on `main` if you fall behind, but **never rebase a branch someone else is reviewing** without telling them.

## 4. Review and merge

- At least one approval is required before merge.
- Reviewers check behaviour first, style second. If you disagree, say so in the thread rather than silently rewriting.
- **Squash merge** into `main`, so the PR title becomes the commit subject — keep it conventional.
- Merge is performed by the maintainer, not by the PR author.
- `git push --force` is forbidden on shared branches. If your branch diverged, diagnose instead of overwriting.

## 5. Project-specific checks

Before requesting review, verify:

- **Character assets**: if you add, remove, or rename a part, update the matching `character*.md` contract and re-derive `N`. The `zIndex` range must stay contiguous with no gaps or duplicates.
- **Non-mirrored parts**: anything marked `†` must not gain a mirrored twin in `parts/`.
- **Engine changes**: the engine lives inside the `build_preview.py` template — after editing it, re-run `python scripts/build_preview.py --char all` and commit the regenerated `dist/*.html`, otherwise the shipped demo drifts from the source.
- **Large files**: `dist/*.html` (~7.3 MB each) and `dist/*.psd` are regenerated artifacts. Do not add new large binaries; `dist/setup.exe` stays gitignored.

## 6. Release

Maintainers only. Version bumps follow the commits since the last tag: `BREAKING CHANGE` → major, `feat` → minor, `fix`/`perf`/`refactor` → patch. Tags are never overwritten; a new tag is created instead.

---

# 中文贡献指南

感谢你愿意改进这个项目。本仓库采用 **分支 + PR** 模式：`main` 始终保持可发布状态，任何改动——包括文档——都通过评审后的 PR 进入。

## 1. 分支模型

`main` 受保护（规则启用后由设置强制），**禁止直接提交**。

| 分支 | 用途 | 生命周期 |
| --- | --- | --- |
| `main` | 始终可发布，只接受 PR 合并 | 永久 |
| `<type>/<描述>` | 单一改动 | 合并后删除 |
| `<type>/<issue>-<描述>` | 关联 issue 的改动 | 合并后删除 |

`<type>` 取下方提交类型之一；描述用小写字母与连字符。

```bash
git checkout -b feat/12-webcam-mirror
git checkout -b fix/neck-shadow-clipping
git checkout -b docs/contributing-guide
```

## 2. 提交信息

强制遵循 [Conventional Commits](https://www.conventionalcommits.org/)——版本号与 Release Notes 都由它推导。

```
<type>(<scope>): <主题>
```

| 类型 | 适用场景 |
| --- | --- |
| `feat` | 用户可见的新能力 |
| `fix` | 缺陷修复 |
| `perf` | 性能优化，行为不变 |
| `refactor` | 内部重构，行为不变 |
| `docs` | 仅文档 |
| `style` | 格式、空白，不改逻辑 |
| `test` | 仅测试 |
| `build` / `ci` | 构建系统、工作流、打包 |
| `chore` | 其他（依赖、gitignore） |

规则：

- 主题用祈使句，结尾不加句号，**不超过 72 字符**。
- `scope` 可选，标明子系统：`engine`、`physics`、`assets`、`scripts`、`ci`。
- 破坏性变更在类型后加 `!`，**并且**在正文写 `BREAKING CHANGE:` 脚注。

```bash
git commit -m "fix(physics): 切换标签页时钳制 dt，避免摆链炸开"
git commit -m "feat(engine)!: 改用预乘 alpha 混合" -m "BREAKING CHANGE: 自定义着色器需输出预乘颜色。"
```

## 3. 提交 PR

1. 推送分支：`git push -u origin <分支名>`
2. 向 `main` 开 **draft PR**，CI 全绿后再转为 ready。
3. 按模板填写正文。关联 issue 用 `Refs #12`，**不要**用 `Closes #12`——关闭是合并时的人工决策。
4. 一个 PR 只做一件事。两个无关修复就开两个 PR。
5. 落后时用 rebase 跟进，但**不要**在别人正在评审时擅自 rebase。

## 4. 评审与合并

- 合并前至少需要一次 approve。
- 评审先看行为，再看风格。有异议就在讨论串里说，不要默默改掉别人的实现。
- 合入 `main` 用 **squash merge**，PR 标题会成为提交主题，因此标题也要符合提交规范。
- 合并由维护者执行，不由 PR 作者自行合并。
- 共享分支**禁止** `git push --force`；分支分叉时先诊断，不要覆盖。

## 5. 项目专属检查

请求评审前请确认：

- **角色资产**：增删或重命名部件时，同步更新对应的 `character*.md` 契约并重新推算 `N`，`zIndex` 必须连续、无空缺、无重复。
- **禁镜像件**：标 `†` 的部件不得在 `parts/` 中生成镜像副件。
- **引擎改动**：引擎位于 `build_preview.py` 的模板中，改完必须重跑 `python scripts/build_preview.py --char all` 并提交重新生成的 `dist/*.html`，否则线上演示会与源码脱节。
- **大文件**：`dist/*.html`（各约 7.3 MB）与 `dist/*.psd` 是生成产物，不要新增其他大体积二进制文件；`dist/setup.exe` 始终由 `.gitignore` 排除。

## 6. 发版

仅维护者执行。版本号依据上个 tag 以来的提交推断：`BREAKING CHANGE` → major，`feat` → minor，`fix`/`perf`/`refactor` → patch。已存在的 tag 绝不覆盖，一律新建。
