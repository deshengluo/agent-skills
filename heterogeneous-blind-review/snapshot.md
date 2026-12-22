# 协调者快照步骤

在仓库根目录核对 git status --short、git diff、git diff --cached 和审查目标。分支审查通常以目标分支和待审提交的 merge-base 为基线。本地未提交改动通常以 HEAD 为基线。不要猜测不明确的基线。

下列片段在独立 sh 进程执行，保留 review_dir 供后续挂载。base 和 target 使用已核实的提交哈希。仅审提交时 include_local=no。审当前工作区最终内容时 target 必须为 HEAD，include_local=yes，位置参数仅传逐一确认的新增文件路径（包括已暂存新增和重命名目标）。禁止传目录或批量包含未跟踪文件。已暂存新增但随后在工作区删除（AD，含重命名目标）的路径不属于最终工作区；若调用方仍传入，先使用源索引确认其为相对 HEAD 新增且当前缺失的文件，再将其排除。其他缺失路径应报错，不得静默忽略。仅审暂存区时用 git write-tree 得到目标树，作为 target 并关闭本地覆盖，此时 AD 文件仍属于审查范围。

先确认工作区稳定，排除合并冲突、稀疏检出、未物化的子模块或 LFS、异常过滤器及可能泄漏数据的钩子。必要时先在受控环境准备完整材料。临时目录应位于仓库外。不要向 Worker 暴露临时目录根。

```sh
set -eu
if [ "$include_local" = yes ]; then
    # 在切换临时索引前，使用源索引识别 AD；保留其余显式文件。
    for path do
        shift
        if [ -L "$path" ] || { [ -e "$path" ] && [ ! -d "$path" ]; }; then
            set -- "$@" "$path"
        elif [ ! -e "$path" ] && git cat-file -e ":$path" 2>/dev/null &&
             ! git cat-file -e "HEAD:$path" 2>/dev/null; then
            continue
        else
            printf 'Invalid or missing snapshot path: %s\n' "$path" >&2
            exit 1
        fi
    done
fi
review_dir=$(mktemp -d)
git worktree add --detach --no-checkout "$review_dir/code" "$base"
(
    export GIT_INDEX_FILE="$review_dir/index"
    git read-tree "$target"
    if [ "$include_local" = yes ]; then
        git add -u
        if [ "$#" -gt 0 ]; then
            git --literal-pathspecs add -- "$@"
        fi
    fi
    git diff --cached --no-ext-diff --no-textconv --binary "$base" -- > "$review_dir/final.diff"
    git write-tree > "$review_dir/tree"
)
tree=$(cat "$review_dir/tree")
git -C "$review_dir/code" read-tree -u -m "$tree"
git -C "$review_dir/code" diff --quiet "$tree" --
git -C "$review_dir/code" diff --cached --quiet "$tree" --
mkdir "$review_dir/contracts"
```

比对净差异文件清单与预期范围，检查实际检出内容、符号链接、二进制文件和未跟踪文件。若净差异包含过程记录、凭据或不可公开给审查模型的数据，先解决输入范围问题。将必要正式契约放入 contracts。仅把规定输入映射给审查者，挂载策略由实际运行器实现。上述命令仅准备快照。

结束或失败时核对 git worktree list --porcelain 和临时路径归属。确认 Worker 已退出、卸载完成、快照与记录树一致、没有额外文件或其他工作后，才可将该临时 worktree 的索引和文件恢复到基线并用 git worktree remove 正常回收。仅清理本次生成的临时材料。有意外变化则保留并报告路径。禁止强删或操作源目录。

回归测试（在本技能仓库根目录运行）：`python3 -m unittest discover -s tests -v`。测试直接执行上面的 shell 片段，不连接外部模型。
