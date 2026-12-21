# ruan-evolution-review

**1.0.0** · 面向多轮迭代后的项目演进复盘。

项目做了几版，旧承诺还有哪些有效？某个功能单独看没有问题，和其他模块组合后还能兑现承诺吗？这个 Skill 会沿历代需求和当前代码查证，把值得处理的问题按根因整理成反馈。已查范围合理时，可以零发现结束。

## 何时使用

| 任务 | 处理方式 |
| --- | --- |
| 对照历代决定检查目标偏移、历史补丁、跨模块一致性 | 复盘全项目或指定流程，必要时追踪直接上下游 |
| 中断后继续，或代码更新后复核 | 从同轮 `ENTRY.md` 恢复，沿受影响的承诺和路径复查 |
| 只读看设计、只要审计或只交付反馈 | 按要求停止，只读时仅回复 |
| 单次 PR、单个故障、直接修改代码 | 走对应审查、排查或开发流程 |
| 只有截图或用户反馈要整理成需求 | 直接使用 `ruan-requirement-discovery` |

运行时不依赖 Git、历史材料、模块库或外部服务。缺少历史时，按当前接口和运行证据说明可核实的行为，保留意图未知的边界。复盘不实施业务改动。

## 本机安装

在仓库根目录运行，安装器仅需 Python 3.9+ 标准库。

```bash
python3 install/install.py
python3 install/install.py --check
```

默认安装到 `$CODEX_HOME/skills/ruan-evolution-review/`，未设置时使用 `~/.codex/skills/ruan-evolution-review/`。重复安装同一成品只校验。发现不同内容或链接会停止，升级时先将旧目录备份到 Skills 目录之外。

要选其他工具的扫描目录，可使用 `python3 install/install.py --skills-dir "$HOME/.agents/skills"`，校验时带相同目录和 `--check`。也可以把 [成品目录](install/ruan-evolution-review/) 整个复制到一个 Skills 目录。只需安装一份。新开会话即可用名称调用。

## 调用示例

```text
$ruan-evolution-review 项目已经做了五版。结合以前的需求，复盘导入、后台任务和查询链路，看看有哪些承诺丢了。只交付审计和反馈。
```

也可以说“这个项目迭代了好几版，回头看看有没有越做越偏”，或“继续上次 V5 演进复盘，输入已更新，批量查询的过滤逻辑有调整”。如果只想听结论，加上“只读，不落盘”。

## 产物与交接

优先遵循用户路径和项目约定。默认在 `docs/evolution-review/<版本或日期>/` 保存 `ENTRY.md`，长任务按需增加 `notes/`。有可核实发现才写 `feedback/`。同一根因可以覆盖多个模块，清理建议需逐项核实，不能直接视作批准。

本轮收束、有有效反馈且未限制接续时，默认使用现有需求工具（常称 `ruan-requirement-skills`，[分发仓库](https://github.com/ruansilver/ruan-req-skills)）的实际入口 `$ruan-requirement-discovery`。传入本轮反馈子目录、代码根目录、范围及可选需求目录。下游按文件和标题建索引、复核技术事实、处理冲突并记录真实用户决定。默认输出与 `feedback/` 同级的 `feedback-requirement-discovery/`。

只复盘、只读和零发现时不自动进入需求发现。未完成时先续审，除非用户明确要求分批交接。下游不可用时仍可完成复盘并交付可复用的启动说明。详见[交接契约](src/ruan-evolution-review/references/handoff.md)。

## 版本与维护

| 路径 | 用途 |
| --- | --- |
| [design/versions/1.0.0.md](design/versions/1.0.0.md) | 首次定稿，保留两份 v0.2 原始设计依据 |
| [src/ruan-evolution-review/](src/ruan-evolution-review/) | 唯一开发源，含主入口、界面信息和按需读取的参考文档 |
| [src/build_release.py](src/build_release.py) 和 [src/tests/](src/tests/) | 构建、一致性检查及分发测试 |
| [install/](install/) | 当前成品、发布清单和本机安装器 |
| [reports/1.0.0.md](reports/1.0.0.md) | T01–T10 行为验收及实测边界 |
| [AGENTS.md](AGENTS.md) | 维护步骤与发布规则，历史正式版按 Git 标签追溯 |
