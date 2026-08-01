import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { ChatMessage } from '@/lib/chat-messages'

import { dedupeMessagesById, journalDuplicateMessages } from './dedupe-messages'

function msg(id: string, text = 'x', role: ChatMessage['role'] = 'assistant'): ChatMessage {
  return { id, role, parts: [{ type: 'text', text }] }
}

describe('dedupeMessagesById', () => {
  it('collapses a repeated id to its first occurrence (the repeat is the suspect)', () => {
    const input = [msg('a', 'first'), msg('a', 'second'), msg('b')]
    const result = dedupeMessagesById(input)

    expect(result.messages).toHaveLength(2)
    expect(result.removedAny).toBe(true)
    expect(result.messages.map(m => m.id)).toEqual(['a', 'b'])
    // First-seen wins: the repeat is discarded, so the original content stays.
    expect(result.messages[0].parts[0]).toMatchObject({ text: 'first' })
  })

  it('keeps distinct ids untouched and reports no removals', () => {
    const input = [msg('a'), msg('b'), msg('c')]
    const result = dedupeMessagesById(input)

    expect(result.messages).toHaveLength(3)
    expect(result.removedAny).toBe(false)
    expect(result.removed).toHaveLength(0)
  })

  it('does not falsely collapse unrelated streaming-style ids', () => {
    const input = [msg('1700000000000-0-tools'), msg('1700000000000-1-tools'), msg('1700000000001-0-tools')]
    const result = dedupeMessagesById(input)

    expect(result.messages).toHaveLength(3)
    expect(result.removedAny).toBe(false)
  })

  it('records role and char length for each removed duplicate', () => {
    const input = [msg('a', 'hello', 'user'), msg('a', 'world', 'user'), msg('b', 'x')]
    const result = dedupeMessagesById(input)

    expect(result.removed).toEqual([{ id: 'a', role: 'user', charLength: 5 }])
  })

  it('preserves first-seen order when removing later duplicates', () => {
    const input = [msg('z'), msg('z'), msg('y'), msg('y'), msg('x')]
    const result = dedupeMessagesById(input)

    expect(result.messages.map(m => m.id)).toEqual(['z', 'y', 'x'])
  })
})

describe('journalDuplicateMessages', () => {
  beforeEach(() => {
    vi.spyOn(console, 'warn').mockImplementation(() => {})
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('emits a structured warning with context when duplicates are present', () => {
    journalDuplicateMessages(
      [{ id: 'dup-1', role: 'assistant', charLength: 42 }],
      { source: 'reconcileAuthoritativeMessages', sessionId: 'sess-9' }
    )

    expect(console.warn).toHaveBeenCalledTimes(1)
    const [label, payload] = vi.mocked(console.warn).mock.calls[0]
    expect(label).toBe('[transcript-dedup] duplicate message id(s) collapsed during merge')
    expect(payload).toMatchObject({
      source: 'reconcileAuthoritativeMessages',
      sessionId: 'sess-9',
      count: 1,
      duplicates: [{ id: 'dup-1', role: 'assistant', charLength: 42 }],
    })
  })

  it('is a no-op when there are no duplicates', () => {
    journalDuplicateMessages([], { source: 'reconcileAuthoritativeMessages' })
    expect(console.warn).not.toHaveBeenCalled()
  })
})
