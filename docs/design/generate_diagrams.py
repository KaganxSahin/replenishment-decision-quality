# -*- coding: utf-8 -*-
"""Generate the final Week 8 diagrams from the implemented architecture.

Figure 3.1: integrated pipeline as implemented in src/rdq (Week 7 verified).
Figure 3.2: known-answer self-validation as implemented in
tests/test_week6_validation.py. The emulator injects forecast error only;
warehouse and rule constraints are separate simulator scenario inputs.
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams['font.family'] = 'DejaVu Sans'
OUT = Path(__file__).resolve().parent

C_GEN = '#E8F1FB'; C_GEN_E = '#2E5395'
C_FC = '#FBF3E3'; C_FC_E = '#B8860B'
C_SIM = '#EAF6EC'; C_SIM_E = '#3A7D44'
C_EV = '#FDECEA'; C_EV_E = '#B03A2E'
C_DASH = '#F3EAF6'; C_DASH_E = '#7D3C98'


def box(ax, x, y, w, h, face, edge, title, lines, title_size=9.5, body_size=8.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                 boxstyle='round,pad=0.02,rounding_size=0.03',
                 linewidth=1.6, edgecolor=edge, facecolor=face))
    cx = x + w / 2
    title_h = 0.11 + 0.16 * title.count('\n')
    ax.text(cx, y + h - 0.11, title, ha='center', va='top',
            fontsize=title_size, fontweight='bold', color=edge)
    if lines:
        ax.text(cx, y + h - title_h - 0.17, '\n'.join(lines), ha='center',
                va='top', fontsize=body_size, color='#222222')


def arrow(ax, p1, p2, label='', color='#333333', dashed=False, rad=0.0,
          label_off=(0, 0.03), fs=7.6):
    a = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=14,
                        lw=1.5, color=color,
                        linestyle=(0, (5, 3)) if dashed else 'solid',
                        connectionstyle=f'arc3,rad={rad}')
    ax.add_patch(a)
    if label:
        mx = (p1[0] + p2[0]) / 2 + label_off[0]
        my = (p1[1] + p2[1]) / 2 + label_off[1]
        ax.text(mx, my, label, ha='center', va='center', fontsize=fs,
                style='italic', color=color,
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.9))


# ================= FIGURE 3.1: final integrated architecture =================
fig, ax = plt.subplots(figsize=(13.2, 7.6))
ax.set_xlim(0, 13.5); ax.set_ylim(0, 8.2); ax.axis('off')

box(ax, 0.3, 2.7, 3.1, 3.6, C_GEN, C_GEN_E, '1. SYNTHETIC WORLD\nGENERATOR',
    ['generate_world(WorldConfig)', '',
     'stores, products,', 'warehouse stock snapshot', '',
     'sales_history (training window)', '',
     'true_demand (hidden future,', 'ground truth)'])
box(ax, 4.4, 4.2, 3.4, 2.2, C_FC, C_FC_E, '2. FORECASTER (pluggable)',
    ['Forecaster protocol', 'fit(history) / predict(start, horizon)', '',
     'ErrorInjectionEmulator [implemented]', 'known bias / variance / seasonal drift', '',
     'Real statistical/ML model [not implemented]'])
box(ax, 4.4, 0.5, 3.4, 2.5, C_SIM, C_SIM_E, '3. REPLENISHMENT\nSIMULATOR',
    ['', 'simulate_replenishment(...)', '',
     'min-stock and pack-size rules,', 'finite warehouse allocation', '',
     'shipments, sales, lost sales,', 'overstock, stock-out flags', '',
     'heuristic cause labels', '(stock > rule > model > other)'])
box(ax, 8.9, 2.4, 4.1, 3.6, C_EV, C_EV_E, '4. EVALUATION FRAMEWORK',
    ['evaluate_results(outcomes, products)', '',
     'forecast vs true demand:', 'WAPE / MAPE / bias, overall and', 'by store / category / season / pair', '',
     'summarizes simulator cause labels', '(no independent causal inference)', '',
     'outcome indicators:', 'stock-outs, overstock, lost sales'])
box(ax, 9.1, 0.4, 3.7, 1.0, C_DASH, C_DASH_E, '5. CLI + STREAMLIT DASHBOARD',
    ['run_pipeline shared by both', 'filters: store / category / date'])

# data-flow arrows (matching run_pipeline in src/rdq/pipeline.py)
arrow(ax, (3.4, 5.3), (4.4, 5.3), 'sales_history', label_off=(0, 0.16))
arrow(ax, (3.4, 1.75), (4.4, 1.75), 'products, warehouse', label_off=(0, 0.16))
arrow(ax, (6.1, 4.2), (6.1, 3.0), 'forecasts', label_off=(0.75, 0.0))
arrow(ax, (3.4, 2.85), (4.4, 2.35), 'true_demand', color=C_EV_E, dashed=True,
      label_off=(0, -0.22))
arrow(ax, (7.8, 1.75), (8.9, 3.1), 'outcomes (forecast, truth,', rad=-0.12,
      label_off=(0.15, -0.3))
arrow(ax, (10.95, 2.4), (10.95, 1.4), 'metrics + causes', label_off=(0.85, 0.0))

ax.text(8.5, 1.8, 'labels, shipped, lost)', ha='center', fontsize=7.6,
        style='italic', color='#333333')
ax.text(2.0, 2.3, '(future truth: simulator only,', ha='center', fontsize=7.0,
        style='italic', color=C_EV_E)
ax.text(2.0, 2.08, 'never the forecaster)', ha='center', fontsize=7.0,
        style='italic', color=C_EV_E)
ax.text(6.75, 7.75, 'Figure 3.1 - Final Integrated System Architecture (Week 8)',
        ha='center', fontsize=12, fontweight='bold', color='#1F3864')
ax.text(6.75, 7.35, 'run_pipeline(PipelineConfig) orchestrates all components with in-memory pandas DataFrames; no database, API or external file',
        ha='center', fontsize=8, style='italic', color='#555555')
fig.tight_layout()
fig.savefig(OUT / 'architecture.png', dpi=180, bbox_inches='tight', facecolor='white')
plt.close(fig)

# ================= FIGURE 3.2: known-answer self-validation =================
fig, ax = plt.subplots(figsize=(12.5, 6.6))
ax.set_xlim(0, 13); ax.set_ylim(0, 7.4); ax.axis('off')

box(ax, 0.3, 4.3, 3.6, 1.9, C_FC, C_FC_E, 'ERROR-INJECTION EMULATOR',
    ['', 'fitted on constant synthetic history', 'known bias / variance / drift', '(forecast error only)'])
box(ax, 0.3, 1.0, 3.6, 2.2, C_GEN, C_GEN_E, 'CONTROLLED SCENARIO INPUTS',
    ['', 'independently specified:', 'actual demand, pack size,', 'warehouse stock, minimum stock', '(stock/rule limits are NOT injected', 'by the emulator)'])
box(ax, 4.8, 2.5, 3.6, 2.3, C_SIM, C_SIM_E, 'REPLENISHMENT SIMULATOR',
    ['', 'applies rules and stock limits', '',
     'outputs: shipped, lost sales,', 'heuristic cause label'])
box(ax, 9.2, 2.5, 3.5, 2.3, C_DASH, C_DASH_E, 'KNOWN-ANSWER TEST\n(unittest, NFR-03)',
    ['', 'expected quantities and cause', 'hand-computed from scenario', '',
     'assert expected == actual', 'PASS / FAIL'])

arrow(ax, (3.9, 5.1), (5.7, 4.8), 'forecast', rad=-0.15, label_off=(0, 0.22))
arrow(ax, (3.9, 2.1), (4.8, 2.9), 'scenario constraints', label_off=(0, -0.25))
arrow(ax, (8.4, 3.65), (9.2, 3.65), 'actual result', label_off=(0, 0.2))
ax.text(6.5, 6.95, 'Figure 3.2 - Known-Answer Self-Validation (implemented in tests/test_week6_validation.py)',
        ha='center', fontsize=11.5, fontweight='bold', color='#1F3864')
ax.text(6.5, 6.5, 'Emulator injects forecast error; stock and rule constraints are separate scenario inputs. Tests cover isolated and overlapping causes.',
        ha='center', fontsize=8.2, style='italic', color='#555555')
ax.text(6.5, 0.35, 'Scope: validates documented heuristic behavior in controlled scenarios - not independent real-world causal attribution.',
        ha='center', fontsize=8.2, style='italic', color=C_EV_E)
fig.tight_layout()
fig.savefig(OUT / 'emulator-selfvalidation.png', dpi=180, bbox_inches='tight', facecolor='white')
plt.close(fig)

print('Final diagrams written:', OUT / 'architecture.png', 'and', OUT / 'emulator-selfvalidation.png')
