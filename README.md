# 星铁排轴计算器 · HSR-TOC Beta

用自己的四人队伍找 0T 打法，查看谁开怪、何时插大、战技点够不够，再用多局模拟评估这套操作的稳定性。

**Windows x64 · 本机计算 · 支持离线使用**

[![公开下载巡检](https://github.com/Yunerovo/HSR-TOC-Beta/actions/workflows/distribution.yml/badge.svg?branch=main)](https://github.com/Yunerovo/HSR-TOC-Beta/actions/workflows/distribution.yml)

这是非官方的《崩坏：星穹铁道》玩家工具。本仓库用于分发内测包、查阅说明和反馈问题。

[查看内测下载](https://github.com/Yunerovo/HSR-TOC-Beta/releases) · [阅读 v0.1.1-beta 说明](notes/v0.1.1-beta.md) · [提交反馈](https://github.com/Yunerovo/HSR-TOC-Beta/issues/new/choose)

## 下载和启动

1. 在 **Releases** 找到以版本号开头的 Windows 内测版。「角色立绘资源包」只含图片。
2. 展开 **Assets**，下载 `HSR-Timeline-Solver-windows-x64.zip`。同名 `.sha256` 文件供校验使用。**Code → Download ZIP** 和 **Source code** 压缩包都不含程序。
3. 完整解压到自己有写入权限的新文件夹。保留 `assets`，双击 `HSR-Timeline-Solver.exe`。更多操作见包内的 `README-使用说明.md`。

## 角色立绘

从 v0.1.1-beta 起，首次打开时，若缺少立绘，程序会弹窗并自动下载 99 张角色立绘，约 362 MiB，建议预留 800 MiB 空间。可选「后台下载」继续排轴。选择「取消下载」后，重启不再自动下载。到「设置 → 角色立绘」可继续下载。断网时使用头像，不影响计算。

也可[手动下载立绘包](https://github.com/Yunerovo/HSR-TOC-Beta/releases/download/portraits/HSR-Portraits.zip)，将其中的「角色立绘」文件夹解压到程序旁。已有手动立绘优先使用。新版第一次启动前，可将旧目录中自动安装的 `local/portraits-v1` 复制到新目录的 `local` 下，避免重复下载。

## 第一次找打法

| 在哪里 | 怎么操作 |
| --- | --- |
| 阵容与配装 | 点「录入新角色」手动填写局外面板，或点「导入游戏数据」选择 reliquary-archiver 导出的 `archive_output-*.json`。选满四人，核对速度、星魂、光锥和站位。 |
| 找最优打法 | 选择关卡，先用「快速」点击「找 0T 打法」。等验证完成后，看模型达成率、验证局数和风险提示。想少试几次，可以看看「最低凹度」推荐。 |
| 演练时间轴 | 打开选中的打法，按开场提示和「只看按键」操作。战技点对不上时，切到「全部细节」查看两次操作之间发生的事件。 |

**想照着按，请先看打法类型。**「严格照抄」按固定顺序执行。「一次变招」或「少量变招」要按提示判断下一步。「自由策略」由电脑临场决定动作，仅供比较。

![演练时间轴示例，左侧按行动值排列，右侧列出花火和黄泉的开场顺序、银狼的战技与终结技等操作](images/replay.png)

上图用示例面板和自定义敌人演练了一局。左侧看行动顺序，右侧看按键和时机。这一局自动出招用了 1T，单局结果无法说明达成率。

## 怎么看成绩

- 模型把恰好 150 行动值计入 1T，250 计入 2T。搜不到 0T 仍可能有其他解法。自动续打只展示一局，不能据此判断 1T 达成率。
- 模型达成率按全部验证局计算，无法按计划出手的局也计入分母。即使模拟全部成功，也请在游戏内核对同刻出手顺序、受击回能和存活情况。
- 分享一局用「复制排轴文件」生成的 `.hsrplan`。想让朋友用同一队伍和样本复验，请用「导出作业 JSON」。两类文件都包含队伍与配装，分享前请确认内容。

## 更新和备份

可在「设置」手动检查更新。升级前退出程序，保留旧目录。将新版解压到新目录，只复制旧目录中已有的 `my_roster.json`、`my_account.json`、`my_battle.json` 到新程序旁。核对角色和阵容，再重新搜轴。若迁移异常，可退出新版并从原目录启动旧版。

## 下载校验

[公开下载巡检](https://github.com/Yunerovo/HSR-TOC-Beta/actions/workflows/distribution.yml)在发布、编辑版本、推送到主分支时运行，也可手动触发。每天北京时间 09:23 计划复查更新列表、最新 Windows 包和立绘包。手动运行或主分支推送还会下载检查更新列表中的历史版本。

巡检会匿名下载并核对 SHA-256、文件清单、程序版本和 GitHub 生成的源码归档。运行记录中的摘要列出了实际检查的版本和校验值。巡检只检查分发文件，不运行程序，也不验证游戏计算结果。

## 反馈问题

[选择反馈模板](https://github.com/Yunerovo/HSR-TOC-Beta/issues/new/choose)，写明操作步骤、预期结果和实际结果。实战与模拟不同时，指出**第一处对不上的行动**最有帮助。可从「设置」复制诊断信息。

**反馈会公开显示。** 请遮挡截图中的 UID、昵称和本机路径。请勿上传账号原始导出文件、个人存档或备份。
