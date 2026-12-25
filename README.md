<div align="center">

<img src="images/icon.png" width="132" alt="星铁排轴计算器图标">

# 星铁排轴计算器

**用你自己的四人队伍找 0T 打法，写成能照着按的攻略。**

告诉你谁开怪、何时插大、哪一步要凹、能过的概率有多大。

[![最新版本](https://img.shields.io/github/v/release/Yunerovo/HSR-TOC-Beta?label=%E6%9C%80%E6%96%B0%E7%89%88%E6%9C%AC&color=ffed52&labelColor=111111)](https://github.com/Yunerovo/HSR-TOC-Beta/releases/latest)
[![平台](https://img.shields.io/badge/%E5%B9%B3%E5%8F%B0-Windows%20x64-111111)](#下载和安装)
[![下载巡检](https://github.com/Yunerovo/HSR-TOC-Beta/actions/workflows/distribution.yml/badge.svg?branch=main)](https://github.com/Yunerovo/HSR-TOC-Beta/actions/workflows/distribution.yml)

[**下载最新版**](https://github.com/Yunerovo/HSR-TOC-Beta/releases/latest) · [快速开始](#快速开始) · [与游戏同步](#与游戏同步) · [常见问题](#常见问题) · [反馈问题](https://github.com/Yunerovo/HSR-TOC-Beta/issues/new/choose)

</div>

![AI排轴结果页：0T 达成率 83.4%，下方按出手顺序列出要凹的步骤、分支和每步能过的概率](images/search.webp)

> 非官方的《崩坏：星穹铁道》玩家工具，在你的电脑上计算，可以断网使用。上图用示例账号打帕姆王，结果只代表这套配装。

## 能做什么

- **找打法**　选好关卡和四个人，点「找 0T 打法」。程序比较开怪人、技能和插大时机，写成一份攻略。0T 写不出来时，依次改写 1T、2T、3T 的。
- **看清风险**　每份攻略另打 5,000 局验证，列出哪一步最该凹、要凹出什么、过了之后还有多大把握。
- **照着打**　时间轴按行动值列出每一键由谁按、按什么、给谁，只在画面会改变打法的地方提问。
- **直接读取配装**　登录游戏就能同步角色、光锥和遗器，不用逐项手抄面板。
- **管理多个账号**　顶栏切换账号，阵容、配装和上阵队伍一起跟着换。
- **分享**　把一局排轴或整套攻略发给队友，对方拖进窗口就能看。

## 界面一览

**编辑阵容**　保存多套队伍，拖动立绘换位，点「切换配装」比较同一角色的不同配装。

![编辑阵容页面，四名角色的立绘、速度、光锥和配装来源](images/lineup.webp)

**角色**　查看星魂、六件遗器的词条、面板和光锥。修改账号角色时会另存为本地配装，原数据不变。

![角色页面，绯英的星魂、六件遗器词条、面板和光锥](images/character.webp)

**演练时间轴**　左侧按行动值排列，右侧是每一步操作、目标和参考伤害。悬浮条显示血量、能量和战技点。

![演练时间轴，左侧行动轴，右侧开局顺序与逐步操作](images/replay.webp)

## 下载和安装

需要 Windows x64，以及一个自己有写入权限的文件夹。

1. 打开[最新版本](https://github.com/Yunerovo/HSR-TOC-Beta/releases/latest)，在 **Assets** 里下载 `HSR-Timeline-Solver-windows-x64.zip`。**Source code** 压缩包不含程序。
2. 完整解压到新文件夹，保留里面的 `assets`、`follow` 和 `sync`。
3. 双击 `HSR-Timeline-Solver.exe`。

### 角色立绘

已下载 99 张立绘的用户只需[下载艾莲、耀嘉音增量包（7.5 MiB）](https://github.com/Yunerovo/HSR-TOC-Beta/releases/download/portraits-v2/HSR-Portraits-99-to-101.zip)。首次安装或缺少其他立绘时，可直接[下载 101 张完整包（369 MiB）](https://github.com/Yunerovo/HSR-TOC-Beta/releases/download/portraits-v2/HSR-Portraits-101.zip)。

退出程序，将包内的 `角色立绘` 文件夹解压到 `HSR-Timeline-Solver.exe` 旁，保留原来的 `local/portraits-v1`，再打开程序。两个包任选其一，校验文件见[立绘资源页](https://github.com/Yunerovo/HSR-TOC-Beta/releases/tag/portraits-v2)。

v0.2.0 的自动下载仍使用[原版 99 张包](https://github.com/Yunerovo/HSR-TOC-Beta/releases/tag/portraits)。这个版本已经支持手动补入两张立绘，无需重新安装程序。

程序没有代码签名，Windows 可能提示「未知发布者」。请只从本仓库的 Releases 下载，并用同名 `.sha256` 文件核对。在下载目录打开 PowerShell，运行下面的命令，结果应与 `.sha256` 文件里的一致：

```powershell
Get-FileHash .\HSR-Timeline-Solver-windows-x64.zip -Algorithm SHA256
```

## 快速开始

1. **准备角色**　点顶栏的「同步游戏」读取账号，见[下一节](#与游戏同步)。也可以点「导入游戏数据」选择 reliquary-archiver 导出的 `archive_output-*.json`，或点「录入新角色」照着游戏面板手动填写。
2. **组队**　在「阵容与配装 → 编辑阵容」点「快速组队」选四个人，核对站位和配装，点「去排轴」。
3. **找打法**　选择关卡，点「找 0T 打法」。Low 档约需 15～30 秒。
4. **照着打**　点「去跟打」，从上往下按。画面和提示一致就继续，对不上时点开那一键，选「这里不一样」，后面的打法会重新算。

完整说明见压缩包里的 `README-使用说明.md`。

## 与游戏同步

1. 点顶栏的「同步游戏」，在系统弹窗中允许管理员权限。
2. 按钮显示「等待游戏登录」后，再到游戏里登录。**必须先开同步，再登录。**
3. 第一次登录的账号会弹出「检测到新账号」，点「导入」并勾选角色。

之后在游戏里换遗器、换光锥或升级，按钮会亮起并显示几位角色有改动。点一下才更新，不会自动刷新页面。

需要管理员权限，是因为 Windows 自带的抓包功能只对管理员开放。同步只读取本机收到的游戏网络数据，不修改游戏，不上传。不想用时，可以一直用文件导入或手动录入。

## 多个账号

![顶栏的账号切换菜单，每个账号显示昵称和 UID，右侧是改名和删除按钮](images/accounts.webp)

- 顶栏左侧切换账号，所有页面一起换。阵容里的账号配装换成新账号的同名角色。没有的角色，位置空出来并写明缺谁，切回去就恢复。
- 换配装时，只列出当前账号和本地仓库的配装。本地仓库由所有账号共用。
- 点铅笔改名，点垃圾桶删除。删除前会再次确认，本地仓库的配装会保留。

## 怎么看结果

- **达成率**是达到目标的局数除以全部验证局数，没法按计划出手的局也算在内。它来自模拟，不能保证游戏里的胜率。
- **要凹的步骤**按出手顺序排列，黄色一行最难。点「看失败局」可以打开卡在这一步的例子。
- **四项余量**分别是伤害随机波动后还能不能走完、打完还剩多少行动值、全程有几处要凹、每次开大溢出多少能量。
- **波动范围**另打 10,000 局，显示伤害、能量和生存会差多少。

## 跟打和分享

- **自动跟打 · 测试**　用中文、16:9 窗口或无边框模式打开游戏，在「演练时间轴」点「自动跟打 · 测试」。小窗显示当前动作和后续按键，识别到技能后自动前进，艾莲的普攻暂时认不出。它只看画面，操作仍由你完成。
- **分享一局**　点「复制这一局」，到聊天窗口粘贴。对方把 `.hsrplan` 拖进窗口即可查看。
- **分享攻略**　在「AI排轴」点「导出攻略」。对方导入后可以跟打，也可以重新验证，不会改动自己的阵容。

## 支持的内容

| 类别 | 内容 |
|---|---|
| 星启 | 深魇蝗灾、天谴之矛、帕姆王 |
| 异相仲裁（第 12 期） | 骑士一、骑士二、骑士三、将杀王棋、绝境 |
| 图鉴 | 101 个角色条目、174 张光锥、64 套遗器，含 4.8 的艾莲和耀嘉音 |
| 游戏同步 | 4.8 版本。游戏更新后，图鉴还没收录的新角色和新光锥会列为「未收录」 |

## 升级和备份

1. 退出旧版，把新版解压到**新文件夹**，旧文件夹先留着。
2. 把旧文件夹里的 `my_roster.json`、`my_battle.json` 和 `account` 文件夹复制到新程序旁。已安装立绘的，请一并复制 `local/portraits-v1` 和手动解压的 `角色立绘` 文件夹（如有）。
3. 打开新版，核对角色和阵容。有异常就退出新版，继续用旧文件夹里的程序。

**从 v0.1.x 升级**　账号数据会丢失，请重新同步或导入每个账号，阵容和本地配装会保留。计算内核也已更新，旧攻略需要重新搜轴。

可以在「设置」里检查更新。启动时自动检查默认关闭。

## 常见问题

<details>
<summary><b>同步一直停在「等待游戏登录」</b></summary>

关闭 VPN，在游戏里退回登录界面，再重新进入。开启同步之前就已经登录的，也要重新登录一次。

</details>

<details>
<summary><b>同步按钮显示「不支持此游戏版本」</b></summary>

游戏更新后需要等本程序出新版。在那之前可以导入文件或手动录入。

</details>

<details>
<summary><b>同步开不起来，或者很快断开</b></summary>

确认 `sync` 文件夹完整，没有被安全软件隔离，然后点按钮重试。

</details>

<details>
<summary><b>游戏里打出来和攻略不一样</b></summary>

先看**第一处对不上的行动**，在「全部细节」里点开那一键，用「这里不一样」填入实际情况。如果是计算有误，请[反馈](https://github.com/Yunerovo/HSR-TOC-Beta/issues/new/choose)，写明是哪一步。

</details>

<details>
<summary><b>数据保存在哪里</b></summary>

都在程序文件夹里。角色和阵容在 `my_roster.json`，演练和打法在 `my_battle.json`，账号在 `account` 文件夹，每个账号一个文件。删除程序文件夹就会一起删掉。

</details>

## 反馈和交流

- [提交反馈](https://github.com/Yunerovo/HSR-TOC-Beta/issues/new/choose)　写明操作步骤、预期结果和实际结果，附上「设置」里复制的诊断信息。
- QQ 群　644562657

**反馈会公开显示。** 请遮挡截图里的 UID、昵称和本机路径，不要上传账号导出文件、`account` 文件夹、存档或备份。

## 下载巡检

[下载巡检](https://github.com/Yunerovo/HSR-TOC-Beta/actions/workflows/distribution.yml)会匿名下载已发布的安装包和立绘包，核对 SHA-256、文件清单和程序版本，每天复查一次。它只检查文件，不运行程序，也不验证计算结果。

## 许可和声明

- 游戏同步使用了 IceDynamix 的 [reliquary-archiver](https://github.com/IceDynamix/reliquary-archiver) 和 [reliquary](https://github.com/IceDynamix/reliquary)，© 2024 IceDynamix，MIT 许可。许可全文随程序放在 `sync/licenses`。
- 本仓库只发布程序、说明和反馈，不含源码。
- 本工具与米哈游无关，未获其认可。《崩坏：星穹铁道》的名称、角色和图片归米哈游所有。是否使用第三方工具请自行判断。
