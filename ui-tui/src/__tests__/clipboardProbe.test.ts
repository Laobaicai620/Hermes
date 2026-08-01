import { describe, expect, it } from 'vitest'

import { CLIPBOARD_QUIET_PROBE_DEBOUNCE_MS, shouldProbeClipboard } from '../lib/clipboardProbe.js'

describe('shouldProbeClipboard', () => {
  // Regression tests for #75150: empty-bracketed-paste events from
  // mouse-tracking fragments must be debounced so they don't flood the
  // OS pasteboard with reads.

  it('allows the first probe when no previous probe has fired', () => {
    expect(shouldProbeClipboard(null, 1000)).toBe(true)
    expect(shouldProbeClipboard(0, 1000)).toBe(true)
  })

  it('blocks a probe within the debounce window', () => {
    expect(shouldProbeClipboard(1000, 2000)).toBe(false)
    expect(shouldProbeClipboard(1000, 1000 + CLIPBOARD_QUIET_PROBE_DEBOUNCE_MS - 1)).toBe(false)
  })

  it('allows a probe after the debounce window has elapsed', () => {
    expect(shouldProbeClipboard(1000, 1000 + CLIPBOARD_QUIET_PROBE_DEBOUNCE_MS)).toBe(true)
    expect(shouldProbeClipboard(1000, 3000)).toBe(true)
  })

  it('respects a custom debounce window', () => {
    expect(shouldProbeClipboard(1000, 1099, 100)).toBe(false)
    expect(shouldProbeClipboard(1000, 1100, 100)).toBe(true)
  })

  it('always allows the probe when debounce is zero', () => {
    expect(shouldProbeClipboard(1000, 1000, 0)).toBe(true)
    expect(shouldProbeClipboard(1000, 1001, 0)).toBe(true)
  })

  it('handles boundary: exactly debounceMs apart', () => {
    expect(shouldProbeClipboard(5000, 5000 + 1500, 1500)).toBe(true)
    expect(shouldProbeClipboard(5000, 5000 + 1499, 1500)).toBe(false)
  })
})
