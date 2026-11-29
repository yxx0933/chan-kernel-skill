# 缠论内核开发 Skill

这是一个用于 OpenCode 的缠论内核开发技能，目标是让 AI 在实现笔、线段、中枢、背驰、买卖点和级别逻辑时遵循同一套规则，减少“凭记忆实现”和规则漂移。

## 包含内容

- `.opencode/skills/chan-kernel/SKILL.md`：skill 入口、工作流程、冻结默认值和禁止事项。
- `references/decisions.md`：25 条已裁决默认值。
- `references/contracts.md`：对象、配置、证书和诊断码契约。
- `references/acceptance.md`：测试清单、黄金用例和验收标准。
- `scripts/check_sync.py`：检查规范、skill 和代码默认值是否同步。
- `scripts/build_references.py`：从权威规范生成 references 文件。
- `references/doc_hashes.json`：权威规范的 SHA256 校验记录。

## 安装

将本仓库中的 `.opencode/skills/chan-kernel` 整个目录复制到你的项目：

```text
你的项目/
└─ .opencode/
   └─ skills/
      └─ chan-kernel/
```

OpenCode 会在匹配到缠论内核开发任务时加载 `SKILL.md`。

## 使用

可以直接对 OpenCode 说：

> 请加载缠论内核开发 skill，按照已裁决默认实现笔/线段/中枢逻辑，并在修改前检查 references 和测试要求。

## 关于权威规范

本仓库只发布 skill 本身，不包含以下原始文档：

- `00_缠论内核唯一规范.md`
- `02_逐课精读.md`
- `03_内核建议.md`

skill 中的 references 已包含开发所需的摘要、契约、验收和 25 条裁决。若要运行同步检查或重新生成 references，请自行准备权威规范目录，并通过 `--docs` 参数或 `CHAN_DOCS_DIR` 环境变量指定路径。

## 免责声明

本 skill 用于工程实现与规则一致性检查，不构成投资建议，也不承诺任何收益或交易结果。
