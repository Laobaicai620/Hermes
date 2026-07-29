# My PRs Tracker

> 自动/手动更新 PR 状态、CI、审查反馈

## Active PRs

### PR #73302: fix(tool-search): validate deferred tool_call arguments against full JSON Schema
- **仓库**: NousResearch/hermes-agent
- **分支**: fix/issue-73175-mcp-schema-validation
- **状态**: 🟢 open
- **创建时间**: 2026-07-28
- **关联 Issue**: #73175
- **CI 状态**: ⏳ pending
- **Review 状态**: ⏳ pending
- **合并状态**: ✅ mergeable
- **链接**: [github.com/NousResearch/hermes-agent/pull/73302](https://github.com/NousResearch/hermes-agent/pull/73302)
- **描述**: 扩展 validate_deferred_call_args 函数，增加对 type/enum/nested required/additionalProperties 的验证

### PR #73304: fix(test): prevent test-isolation leak in test_migrate_reports_normalized_line_formatting
- **仓库**: NousResearch/hermes-agent
- **分支**: fix/issue-73144-test-isolation
- **状态**: 🟢 open
- **创建时间**: 2026-07-28
- **关联 Issue**: #73144
- **CI 状态**: ⏳ pending
- **Review 状态**: ⏳ pending
- **合并状态**: ✅ mergeable
- **链接**: [github.com/NousResearch/hermes-agent/pull/73304](https://github.com/NousResearch/hermes-agent/pull/73304)
- **描述**: 修复测试隔离问题，清理 capsys 缓冲区并使用更健壮的断言

### PR #73784: fix(browser): check .cmd shim on Windows before falling back to bare agent-browser
- **仓库**: NousResearch/hermes-agent
- **分支**: fix/issue-73395-windows-browser-shim
- **状态**: 🟢 open
- **创建时间**: 2026-07-29
- **关联 Issue**: #73395
- **CI 状态**: ⏳ pending
- **Review 状态**: ⏳ pending
- **合并状态**: ✅ mergeable
- **链接**: [github.com/NousResearch/hermes-agent/pull/73784](https://github.com/NousResearch/hermes-agent/pull/73784)
- **描述**: Windows 上先检查 agent-browser.cmd，修复 OSError 193 (%1 不是有效的 Win32 应用程序，添加 3 个回归测试，38/38 测试通过

### PR #73792: fix(error-classifier): trigger fallback on resource_exhausted and worker quota errors
- **仓库**: NousResearch/hermes-agent
- **分支**: fix/issue-73391-worker-rate-limit-fallback
- **状态**: 🟢 open
- **创建时间**: 2026-07-29
- **关联 Issue**: #73391
- **CI 状态**: ⏳ pending
- **Review 状态**: ⏳ pending
- **合并状态**: ✅ mergeable
- **链接**: [github.com/NousResearch/hermes-agent/pull/73792](https://github.com/NousResearch/hermes-agent/pull/73792)
- **描述**: _classify_by_error_code 增加 should_fallback=True，RATE_LIMIT_PATTERNS 增加 Worker local total request limit，212/212 测试通过，修复 NVIDIA worker quota 只重试不切换 fallback 导致 32/32→267/32 递增

### PR #73805: feat(api): expose tool call success/failure counts in chat/completions response
- **仓库**: NousResearch/hermes-agent
- **分支**: feat/issue-73389-tool-call-success-signal
- **状态**: 🟢 open
- **创建时间**: 2026-07-29
- **关联 Issue**: #73389
- **CI 状态**: ⏳ pending
- **Review 状态**: ⏳ pending
- **合并状态**: ✅ mergeable
- **链接**: [github.com/NousResearch/hermes-agent/pull/73805](https://github.com/NousResearch/hermes-agent/pull/73805)
- **描述**: run_agent._compute_tool_call_stats 统计 messages 中 assistant tool_calls 请求 + tool/function 角色 成功/失败，API 响应附加 hermes.tool_calls={requests,successful,failed}，全部失败时加 warning 字符串，223 测试通过

## Merged PRs

| # | Title | Merged At | Merged By | 🎉 |
|---|-------|-----------|-----------|-----|
| (暂无) | - | - | - | - |

## Closed (Won't Merge)

| # | Title | Closed At | Reason |
|---|-------|-----------|--------|
| (暂无) | - | - | - |
