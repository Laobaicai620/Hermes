/**
 * Clipboard probe debounce utilities.
 *
 * An empty-bracketed-paste event (zero text) triggers a *speculative* clipboard
 * probe: the terminal delivers image pastes as zero-text, so the TUI
 * speculatively asks the gateway for clipboard image data and stays silent if
 * nothing is there.
 *
 * With the default ``mouse_tracking: all``, torn mouse-report / focus-event
 * escape fragments get parsed as empty bracketed-paste sequences repeatedly.
 * Without a debounce each one fires an OS-level pasteboard read, causing a
 * macOS privacy-prompt storm and infinite image auto-attach.
 *
 * (#75150, regression of #23984)
 */

/** Minimum gap (ms) between speculative clipboard probes. */
export const CLIPBOARD_QUIET_PROBE_DEBOUNCE_MS = 1500

/**
 * Decide whether a speculative clipboard probe may fire now.
 *
 * @param lastProbeMs  Timestamp (ms) of the previous quiet probe, or ``0`` /
 *                     ``null`` if none has fired yet.
 * @param nowMs        Current timestamp (ms).
 * @param debounceMs   Minimum gap enforced.  Defaults to the standard window.
 * @returns ``true`` when the probe should proceed; ``false`` to suppress it.
 */
export function shouldProbeClipboard(
  lastProbeMs: number | null,
  nowMs: number,
  debounceMs = CLIPBOARD_QUIET_PROBE_DEBOUNCE_MS
): boolean {
  if (lastProbeMs === null || lastProbeMs === 0) {
    return true
  }

  return nowMs - lastProbeMs >= debounceMs
}
