# Agent Skills

按项目安装 Codex 技能。三个技能均可独立安装，按需组合。

| Skill | 用途 |
| --- | --- |
| [codex-orchestration](codex-orchestration/SKILL.md) | 拆分复杂任务，按需调度子代理、选择模型和隔离 Git worktree |
| [heterogeneous-blind-review](heterogeneous-blind-review/SKILL.md) | 让不同模型家族的审查者在全新只读环境中审查最终差异、代码和契约 |
| [dev-conventions](dev-conventions/SKILL.md) | 个人开发约定：环境、沟通、开发效率、数据验证、Git 安全与变更交付规范 |

## 在 Codex Desktop 中安装

打开需要使用技能的项目，把对应提示词发给 Codex。每段提示词只安装一个技能，目标位置为当前项目根目录的 `.agents/skills/`。

**安装 codex-orchestration**

> 从 `deshengluo/agent-skills` 的 `main` 分支用 Git 安装 `codex-orchestration` 到 `.agents/skills/`。已存在则跳过，最后检查 `SKILL.md` 并报告结果。

**安装 heterogeneous-blind-review**

> 从 `deshengluo/agent-skills` 的 `main` 分支用 Git 安装 `heterogeneous-blind-review` 到 `.agents/skills/`。已存在则跳过，最后检查 `SKILL.md` 并报告结果。

**安装 dev-conventions**

> 从 `deshengluo/agent-skills` 的 `main` 分支用 Git 安装 `dev-conventions` 到 `.agents/skills/`。已存在则跳过，最后检查 `SKILL.md` 并报告结果。

安装完成后重启 Codex Desktop，重新打开项目并新建会话。

## 在终端安装

以下命令适用于 macOS 或 Linux，需要 Git、Python 3 和 Codex 自带的 skill-installer。在**目标项目根目录**执行，安装位置为项目内的 `.agents/skills/`。

### 同时安装三个技能

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo deshengluo/agent-skills \
  --path codex-orchestration heterogeneous-blind-review dev-conventions \
  --method git --dest .agents/skills
```

### 只安装一个技能

例如，只安装异构盲审。安装其他技能时，将下方的 `heterogeneous-blind-review` 换成 `codex-orchestration` 或 `dev-conventions`。

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo deshengluo/agent-skills \
  --path heterogeneous-blind-review \
  --method git --dest .agents/skills
```

如果出现 `Destination already exists`，检查 `.agents/skills/`，只安装缺少的技能。安装脚本遇到已有目录会停止。需要更新时，先备份本地修改并将旧目录移出技能目录，再单独安装最新版本。

安装后重启 Codex，在项目新会话中输入 `$` 查找技能。

## 使用示例

**开发约定**

> $dev-conventions 按开发约定排查订单统计异常，先核对数据来源和业务口径。

**编排开发**

> $codex-orchestration 为订单列表增加日期筛选，按需拆分前后端任务并验证结果。

**按风险触发盲审**

仅安装盲审技能即可独立评估。开发收尾时，支付日志改字、常规 CRUD 和普通重构默认跳过。修改结算规则、授权边界或事务一致性等高风险行为才自动进入盲审流程。默认一轮，严重问题修复后才自动复审，含首轮最多三轮。

**显式盲审（跳过风险门槛）**

> $heterogeneous-blind-review 审查当前分支从与 main 的共同祖先到 HEAD 的全部改动。

**组合使用**

> 用 $codex-orchestration 完成订单导出功能并运行测试，再用 $heterogeneous-blind-review 独立审查最终改动，汇总测试结果和审查发现。

编排和盲审技能都服从 Orca 或 Codex 主代理等上级编排器。异构盲审需要可确认的不同模型家族、全新会话和可验证的只读隔离环境。条件不足时，技能会报告缺口并暂停盲审。
