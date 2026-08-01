import type { ChatMessage } from '@/lib/chat-messages'

/**
 * Transcript reconciliation must never inject a duplicate message id into the
 * renderer cache. A duplicate stored row (same `id` twice) would render twice
 * — the exact "message shows up doubled but the DB has it once" symptom a user
 * reported on 2026-07-31. The store has no dedup today, so this collapses any
 * repeated id defensively, then journals what it removed so a recurrence is
 * observable instead of a phantom.
 *
 * Keyed by `ChatMessage.id` (string). Live/streaming ids are already unique
 * per-turn (e.g. `<ts>-<n>-tools`), so this never collapses legitimate rows —
 * only true repeats survive the Set and get dropped.
 */

export interface DedupeResult {
  /** Messages with duplicate ids collapsed to the last occurrence seen. */
  messages: ChatMessage[]
  /** True when one or more duplicate ids were removed. */
  removedAny: boolean
  /** Per-duplicate-id detail, for journaling. */
  removed: Array<{ id: string; role: string; charLength: number }>
}

/**
 * Return a copy of `messages` with any repeated `id` collapsed to its last
 * occurrence. Stable order (first-seen position kept, later dup removed).
 */
export function dedupeMessagesById(messages: ChatMessage[]): DedupeResult {
  const seen = new Set<string>()
  const kept: ChatMessage[] = []
  const removed: DedupeResult['removed'] = []

  for (const message of messages) {
    const id = message.id
    if (seen.has(id)) {
      removed.push({
        id,
        role: message.role,
        charLength: charLengthOf(message),
      })
      continue
    }
    seen.add(id)
    kept.push(message)
  }

  return {
    messages: kept,
    removedAny: removed.length > 0,
    removed,
  }
}

/**
 * Emit a structured, dev-only warning when duplicate message ids were found
 * during a transcript merge. This is the evidence collector: in a dev build the
 * duplicate is reported with enough context (id, role, merge source) to file a
 * reproduction-backed issue. No-op in production builds.
 */
export function journalDuplicateMessages(
  removed: DedupeResult['removed'],
  context: { source: string; sessionId?: string | null }
): void {
  if (!import.meta.env.DEV || removed.length === 0) {
    return
  }

  console.warn('[transcript-dedup] duplicate message id(s) collapsed during merge', {
    source: context.source,
    sessionId: context.sessionId ?? null,
    count: removed.length,
    duplicates: removed,
  })
}

function charLengthOf(message: ChatMessage): number {
  let total = 0
  for (const part of message.parts ?? []) {
    if (typeof part === 'object' && part !== null && 'text' in part && typeof part.text === 'string') {
      total += part.text.length
    }
  }
  return total
}
