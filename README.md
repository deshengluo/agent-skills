# Agent Skills

按项目安装 Codex 技能。两个技能可以独立使用，也可以先编排开发，再做异构盲审。

| Skill | 用途 |
| --- | --- |
| [codex-orchestration](codex-orchestration/SKILL.md) | 拆分复杂任务，按需调度子代理、选择模型和隔离 Git worktree |
| [heterogeneous-blind-review](heterogeneous-blind-review/SKILL.md) | 让不同模型家族的审查者在全新只读环境中审查最终差异、代码和契约 |

## 在 Codex Desktop 中安装

打开需要使用技能的项目，将下面这段话发给 Codex。只需要一个技能时，删去另一个名称。

> 请从 https://github.com/deshengluo/agent-skills 仓库的 main 分支，用 Git 方式把 codex-orchestration 和 heterogeneous-blind-review 安装到当前项目根目录的 .agents/skills/ 下。跳过已安装的技能，检查每个技能目录中的 SKILL.md 是否存在。

安装完成后重启 Codex Desktop，重新打开项目并新建会话。

## 在终端安装

以下命令适用于 macOS 或 Linux，需要 Git、Python 3 和 Codex 自带的 skill-installer。在**目标项目根目录**执行，安装位置为项目内的 `.agents/skills/`。

### 同时安装两个技能

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo deshengluo/agent-skills \
  --path codex-orchestration heterogeneous-blind-review \
  --method git --dest .agents/skills
```

### 只安装一个技能

例如，只安装异构盲审。要单独安装编排技能，将下方的 `heterogeneous-blind-review` 换成 `codex-orchestration`。

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo deshengluo/agent-skills \
  --path heterogeneous-blind-review \
  --method git --dest .agents/skills
```

如果出现 `Destination already exists`，检查 `.agents/skills/`，只安装缺少的技能。安装脚本遇到已有目录会停止。需要更新时，先备份本地修改并将旧目录移出技能目录，再单独安装最新版本。

安装后重启 Codex，在项目新会话中输入 `$` 查找技能。

## 使用示例

**编排开发**

> $codex-orchestration 为订单列表增加日期筛选，按需拆分前后端任务并验证结果。

**单独盲审**

> $heterogeneous-blind-review 审查当前分支从与 main 的共同祖先到 HEAD 的全部改动。

**组合使用**

> 用 $codex-orchestration 完成订单导出功能并运行测试，再用 $heterogeneous-blind-review 独立审查最终改动，汇总测试结果和审查发现。

两个技能都服从 Orca 或 Codex 主代理等上级编排器。异构盲审需要可确认的不同模型家族、全新会话和可验证的只读隔离环境。条件不足时，技能会报告缺口并暂停盲审。
