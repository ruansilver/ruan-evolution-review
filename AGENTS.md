# ruan-evolution-review 维护约定

本仓库只维护一个 Skill。开发前查看 Git 状态，读目标版本说明及对应设计，区分原始设计修订号与正式发布版本。

## 资料和交付

- `design/versions/<MAJOR.MINOR.PATCH>.md` 的 frontmatter 记录 `version` 与 `status`。按三段数字选择最高的 `approved` 版。后续提案用 `draft`，确认范围后再转正。保持历史设计原文，新增版本页说明变化。
- `src/ruan-evolution-review/` 是唯一开发源。入口保留控制流、边界与引用，场景细节放在 `references/`，不要依赖仓库内的设计、验收或私有资料。入口 `metadata.version` 与目标版本保持一致。
- `src/tests/` 只放可复用的开发测试。样本和会话产物放在独立临时目录。保留脱敏后的实际验收结论到 `reports/<版本>.md`。
- `install/ruan-evolution-review/` 与 `install/.release.json` 由构建生成。不要手改或维护第二份 dist。安装器和构建脚本属于仓库工具，不复制到 Skill 内。旧正式版从 Git 标签恢复。
- 原始讨论留在本地，禁止提交聊天记录、令牌、环境文件、临时输出或个人路径。保留已有工作区改动。不得为通过测试而修改同级仓库、已安装的下游或业务项目。

## 迭代顺序

1. 使用本机 `skill-creator`，核实真实入口和校验器。如修改交接，先只读核对本机需求发现的名称与参数、来源定位、核实及提问、目录恢复四项契约。
2. 在开发源运行 `quick_validate.py` 并查名称与引用。用新会话在隔离样本上按对应设计做正反例、恢复、触发及真实交接验收。仅提供原始输入和任务。检查实际产物及业务输入未变，未运行和失败项明确记录。结构测试不能代替行为验收。
3. 确定范围内的行为验收通过后，在仓库根运行以下命令。开发环境需要 Python 3、PyYAML 与本机校验器。非默认路径用 `--validator <quick_validate.py 路径>`。

   ```bash
   python3 -B src/build_release.py --build
   python3 -B src/build_release.py --verify
   python3 -B -m unittest discover -s src/tests -v
   ```

4. 核对 `install/.release.json`、README 版本、报告及 Git 差异。清单记录设计版本页与成品指纹。文本换行统一为 LF，按相对路径排序，对每项的路径、NUL、文件 SHA-256 十六进制及 LF 的拼接计算总 SHA-256。指纹只检查一致性。
5. 安装和发布按用户指定范围执行。推送前检查暂存内容和忽略规则，只提交必要文件。正式标签用 `v<版本>`，不要覆盖既有标签或强制推送。
