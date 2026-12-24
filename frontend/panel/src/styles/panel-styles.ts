import { css } from "lit";

export const stdPanelExtrasStyles = css`
  .std-view-wrap {
    display: flex;
    flex-direction: column;
    gap: var(--faserf-space-md, 1rem);
    font-variant-numeric: tabular-nums;
  }

  .ha-std-kpi-grid {
    grid-auto-rows: 1fr;
  }

  .ha-std-card {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .std-config-copy {
    margin: 0;
    font-size: 0.88rem;
    line-height: 1.5;
    color: var(--faserf-text-muted, var(--muted));
  }

  .std-config-actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--faserf-space-xs, 0.5rem);
    margin-block-start: var(--faserf-space-sm, 0.75rem);
  }

  .std-link-btn {
    display: inline-flex;
    align-items: center;
    min-height: var(--faserf-tap-min, 44px);
    padding: 0 14px;
    border-radius: var(--faserf-radius-sm, 10px);
    border: 1px solid var(--faserf-border, var(--border));
    background: var(--faserf-surface-2, var(--surface-2));
    color: var(--faserf-text, var(--primary-text-color));
    text-decoration: none;
    font-size: 0.82rem;
    font-weight: 600;
  }

  .std-link-btn:focus-visible {
    outline: 2px solid var(--faserf-focus-ring, Highlight);
    outline-offset: 2px;
  }

  svg text {
    fill: currentColor;
  }
`;
