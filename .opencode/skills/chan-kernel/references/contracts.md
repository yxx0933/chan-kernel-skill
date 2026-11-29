# 对象、配置与诊断契约（自 00 生成）

> 由 `scripts/build_references.py` 逐字提取；不要手改。

## 3. 数据契约

### 3.1 Bar

```text
bar_id
symbol
chart_freq          1m | 5m | 30m | 1d | 1w
start_at
end_at
open, high, low, close
volume, amount
is_final            true 才可进入结构计算
adjustment_mode     NONE | QFQ | HFQ
adjustment_factor
source
source_version
data_hash
```

### 3.2 强制规则

- 只处理 `is_final = true` 的 Bar；未收盘 Bar 不得进入结构。
- 时间严格递增；同一标的同一周期不得重复。
- `high >= max(open, close, low)`，`low <= min(open, close, high)`。
- 原始价、复权价、复权因子分开保存；结构默认使用前复权价，但必须记录模式。
- 父级别与子级别的时间边界必须一致；聚合不得使用未来 Bar。
- 迟到修订生成新的 `CORRECTION` 版本，不回写历史。
- 数据缺失、冲突、非法值时停止新信号，不得用默认值填补。

### 3.3 精度

```text
price_precision       默认 2（A 股）
volume_precision      默认 0
equality_tolerance    默认 0.0
tick                  最小价格变动单位
```

精度与容差进入 `config_hash`；精度变更视为新配置版本。

### 3.4 日历

- 使用交易所交易日历，含午休、早收盘、临时休市。
- 停牌不生成 Bar，不插值；复牌缺口按第 14 节处理。
- 集合竞价、除权除息、拆并股必须显式处理。

---


### 4.3 对象元数据

```text
object_id
version
kind
state
symbol
chart_freq
level_key              (base_id, depth)
input_object_ids[]     闭合到 Bar 或更低级别对象
derivation             规则函数 + 参数
parent_ids[]
rule_id
rule_version
config_hash
data_hash
reason_codes[]
test_case_ids[]
```

### 4.4 快照

快照必须包含：对象全量、规则版本、配置哈希、数据哈希、精度、基例、交易日历版本。同一快照恢复后继续喂 Bar，结果必须与不中断运行逐对象一致。


### 5.1 基例

```text
BaseLevel
  base_id
  source: TRADE | BAR
  chart: 1m | 5m | ...
  aggregation: NONE | TIME | ...
  min_bars
  session_calendar
  version

LevelKey = (base_id, depth)
```

- 任何级别对象必须携带 `LevelKey`；禁止裸 `LevelId`。
- 同一分析内不得混用两个基例。
- 基例、精度、聚合方式进入 `config_hash`。
- 1 分钟 Bar 是常用最低基例；逐笔基例必须显式 `source=TRADE`；秒级不默认支持。
- `BaseLevel.min_bars` 表示基例单位的最少 Bar 数；单 Bar 基例取 1，不得与笔的 7 根混淆。


### 17.6 证书两层

```text
LocalWitness
  level_key
  center_id
  leave_segment_id
  pullback_segment_id
  path_not_reenter
  first_success
  boundary_price
  confirmed_at

GlobalWitness
  trend_id
  center_sequence[]
  level_consistency
  middle_yin_state
  resonance_set
  context_id

BSPCertificate
  bsp_id
  type: BSP1 | BSP2 | BSP3
  local
  global
  measure_id
  status: CONFIRMED | CANDIDATE | REJECTED
```

- `CONFIRMED` 必须局部与全局都通过。
- 只有局部 → `CANDIDATE`；只有全局 → 叙事，不是 BSP。
- 跨基例先投影，跨级别先归一。
- 证书必须能被小可信检查器验证，不能由业务代码自证。
- 共振：不同级别同向买卖点同时成立，且已投影到同一基例；共振是集合，不是新信号，只作权重/上下文，不改变证书。


## 24. 配置

配置必须显式，缺省值写进配置文件，不得藏在代码里。配置变更产生新 `config_hash`，历史对象不重算。

```json
{
  "base_level": {
    "base_id": "1m_bars_v1",
    "source": "BAR",
    "chart": "1m",
    "aggregation": "NONE",
    "min_bars": 1,
    "session_calendar": "SSE_2018",
    "version": "1"
  },
  "precision": {
    "price_precision": 2,
    "equality_tolerance": 0.0,
    "volume_precision": 0,
    "tick": 0.01
  },
  "fractal": "FRACTAL_STRICT_V1",
  "pen": "PEN_STRICT_V1",
  "pen_min_bars": 7,
  "feature_sequence": "FEATURE_SEQUENCE_NORMALIZE_V1",
  "segment": "SEGMENT_FEATURE_TERMINATION_V1",
  "segment_min_pens": 3,
  "segment_legacy_allowed": false,
  "center": "ZS_STRICT_V1",
  "center_strict_only": true,
  "center_proxy_allowed": true,
  "center_extension_max_segments": 9,
  "gap_policy": "GAP_SEGMENT_CASE_V1",
  "decomposition_policy": "SAME_LEVEL_STRICT_V1",
  "macd": { "fast": 12, "slow": 26, "signal": 9 },
  "divergence": "DIV_STRUCT_PRICE_V1",
  "divergence_measure_id": "STRUCT_PRICE_AMP_V1",
  "divergence_threshold": 1.0,
  "divergence_area_approx": "MARK_APPROX",
  "bsp": "BSP_STANDARD_V1",
  "bsp3_min_sublevel_segments": 5,
  "bsp3_requires_path_not_reenter": true,
  "bsp2_only_in_middle_yin": true,
  "bsp2_allow_below_b1": true,
  "execution": {
    "t_plus": 1,
    "lot_size": 100,
    "max_participation_rate": 0.01,
    "fee_model": "A_SHARE_2026",
    "slippage_model": "LINEAR_V1"
  },
  "risk": {
    "risk_per_trade": 0.005,
    "max_positions": 3,
    "max_portfolio_risk": 0.015,
    "daily_stop": 0.01,
    "weekly_stop": 0.03,
    "monthly_stop": 0.06,
    "max_leverage": 1,
    "no_averaging_down": true
  }
}
```

拒绝未知字段；缺字段按本文件默认值补全并写入 `config_hash`。


### 25.1 可执行性

```text
Executability
  bsp_id
  as_of
  calendar_version
  t_plus: 1
  lot_size
  price_limit_state: NORMAL | LIMIT_UP | LIMIT_DOWN
  suspension_state: TRADING | SUSPENDED
  adv_window
  participation_rate
  capacity_estimate
  fee_model
  slippage_model
  status: EXECUTABLE | CONSTRAINED | REJECTED
  reasons[]
```

- `BSPCertificate(status=CONFIRMED)` 仍必须再过 `Executability`，才能变成 `OrderIntent`。
- T+1：当日买入不可当日卖出；信号当日卖出只能卖已有持仓。
- 涨跌停/停牌：不得假设成交；一字板归 `NO_FILL`，结构照算。
- 成交价默认“信号 Bar 收盘后的下一交易日开盘价或开盘后 VWAP”，不得用信号 Bar 收盘价自成交。
- 止损按实际可成交价计算；跳空穿越止损价时按开盘价成交，不得按止损价假设。
- 容量默认：单笔成交额 ≤ 该标的 20 日 ADV 的 1%；超出降规模或拒绝。
- 费用、滑点、税费模型必须与实盘一致，回测与实盘使用同一模型版本。


## 附录 A：诊断码全集

### 结构/对象

`PARTITION_GAP`、`PARTITION_OVERLAP`、`NON_EQUIVALENCE`、`COVERAGE_GAP`、`COVERAGE_OVERLAP`、`CYCLE_IN_DECOMPOSITION`、`DISCONNECTED_STRUCTURE`、`MULTI_PARENT_CONFLICT`、`DEGENERATE_UNHANDLED`、`ZERO_WIDTH_AS_EMPTY`、`TIE_UNRESOLVED`、`EMPTY_SEGMENT_EMITTED`、`POLICY_NOT_IN_SNAPSHOT`、`PROXY_AS_STRICT`、`CENTER_PROXY_AS_STRICT`、`GAP_AS_THREE_SEGMENTS`、`GAP_SEGMENT_UNMARKED`、`PEN_V0_AS_DEFAULT`、`CENTER_UPGRADE_OVERLAP_MISSING`。

### 完成/活性

`PREMATURE_COMPLETION`、`STARVED`、`COMPLETION_LEVEL_MISMATCH`、`UNIQUENESS_UNPROVABLE`。

### 级别/基例

`NO_BASE_LEVEL`、`BASE_LEVEL_MISMATCH`、`CROSS_BASE_AVERAGE`、`LEVEL_COMPARISON_INVALID`、`LEVEL_BINDING_MISSING`、`TOTAL_ORDER_ASSUMED`、`ORDER_CYCLE`、`NO_JOIN`。

### 买卖点/证书

`LOCAL_ONLY_BSP`、`GLOBAL_WITHOUT_LOCAL`、`LEVEL_CONTEXT_MISSING`、`GLOBAL_CONTRADICTION`、`CERTIFICATE_LAYER_MIX`、`OPPOSITE_BSP_SAME_LEVEL`、`BSP3_ANY_PULLBACK`、`QUASI_BSP_AS_CONFIRMED`。

### 力度/测度

`NO_MEASURE`、`MEASURE_MISMATCH`、`MEASURE_DISAGREEMENT`、`INDICATOR_ONLY_DIVERGENCE`、`MEASURE_OVERFIT`、`MEASURE_UNIT_MIX`。

### 执行/风险/组合

`EXIT_FILL_ASSUMED`、`T1_IGNORED`、`PRICE_STOP_ONLY`、`CHASE_ENTRY`、`HOLD_THROUGH_INVALIDATION`、`SAME_SIZE_BOTH_SIDES`、`CAPACITY_EXCEEDED`、`REFLEXIVITY_IGNORED`、`LOOP_UNSTABLE`、`ZERO_COST_AS_RISK_FREE`、`REALIZED_UNREALIZED_CONFUSION`、`NO_FILL`。

### 数据/时间/版本

`FUTURE_DOMAIN_STATE`、`DOMAIN_UNKNOWN_AS_PASS`、`OUT_OF_DOMAIN`、`SNAPSHOT_MISMATCH`、`UNAUTHORIZED_MUTATION`、`LINEAGE_BREAK`、`LATE_REVISION_WITHOUT_VERSION`、`CONFIG_HASH_MISMATCH`、`PREMISE`。

### 策略/诊断

`SYMMETRIC_LOSS_ASSUMPTION`、`ALPHA_DECAY`、`CROWDING`、`MODAL_OVERCLAIM`、`UNPROVED_THEOREM`、`NARRATIVE_IN_KERNEL`、`INTERVAL_NESTING_BROKEN`、`DECISION_CONFLICT`、`UNSPECIFIED`。

### 严重度

- `ERROR`：阻断证书/订单意图。
- `WARN`：允许继续，必须记录。
- `INFO`：只解释，不影响结果。

---
