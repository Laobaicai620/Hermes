# Contribution Todo List

> 按优先级排序，标记预估工作量和成功概率
> 最后更新: 2026-07-29 11:00

## 🟡 等待 Review (已提交 PR)

### [Issue #73175] → PR #73302
- **PR**: fix(tool-search): validate deferred tool_call arguments
- **状态**: 🟢 open / mergeable / CI pending

### [Issue #73144] → PR #73304
- **PR**: fix(test): prevent test-isolation leak in test_config
- **状态**: 🟢 open / mergeable / CI pending

### [Issue #73395] → PR #73784
- **PR**: fix(browser): check .cmd shim on Windows
- **状态**: 🟢 open / mergeable / CI pending

### [Issue #73391] → PR #73792
- **PR**: fix(error-classifier): fallback on resource_exhausted
- **状态**: 🟢 open / mergeable / CI pending

### [Issue #73389] → PR #73805
- **PR**: feat(api): expose tool call success/failure counts in chat/completions
- **状态**: 🟢 open / mergeable / CI pending
- **备注**: hermes.tool_calls 字段暴露 requests/successful/failed，全部失败时 warning

## 🔥 High Priority (可继续贡献)

### [Issue #73381] Windows Desktop update fails — venv missing cryptography + file locking
- **预估工作量**: 4-6h
- **成功概率**: ⭐⭐⭐⭐
- **理由**: P2 bug，涉及安装更新流程。与用户体验直接相关。
- **相关文件**: `cli/` 或安装相关模块
- **筛选优先级匹配**: 🧑‍🤝‍🧑 用户建模
- **状态**: ⚪ 待开始

### [Issue #73369] Kanban dispatcher can leave blocker_auth tasks permanently ready
- **预估工作量**: 4-8h
- **成功概率**: ⭐⭐⭐⭐
- **理由**: P3 bug，cron/Kanban 系统问题。与调度自动化相关。
- **相关文件**: `cron/`, `plugins/`
- **筛选优先级匹配**: ⏰ 调度自动化
- **状态**: ⚪ 待开始

## 🔵 Medium Priority (中等潜力)

### [Issue #73258] Codify autonomous-run ownership of fixable mid-run discoveries
- **预估工作量**: 2-3d
- **成功概率**: ⭐⭐⭐
- **理由**: P3 feature，涉及 skills/cron/delegation 系统。
- **筛选优先级匹配**: 🎯 Learning Loop + ⏰ 调度自动化
- **状态**: ⚪ 待开始

### [Issue #73277] Kanban reclaim skips local worker termination after hostname change
- **预估工作量**: 4-8h
- **成功概率**: ⭐⭐⭐⭐
- **理由**: P3 bug，涉及 cron/Kanban 系统。
- **筛选优先级匹配**: ⏰ 调度自动化
- **状态**: ⚪ 待开始

## ❌ Rejected / 已有人处理

### [Issue #73388] Agent repeatedly retries tool_search on non-deferred tools
- **原因**: 有贡献者 zyz619963502zyz 在 issue #73388 表示在处理

### [Issue #73379] Bug: hermes update permanently orphans non-systemd dashboard
- **原因**: 已有贡献者提交 PR #73412 处理
