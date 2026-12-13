---
title: Geant4 11.4.2 · RE03 学习笔记
date: "2026-12-13"
category: Geant4学习
post: true
description: 按执行顺序逐行学习 RE03 官方示例，涵盖主程序、几何、粒子源、计分网格、输出及构建。
---

# Geant4 11.4.2 · RE03 学习笔记

<PostMeta />

> **配套源码：** <a href="/geant4/re03/index.html" target="_blank" rel="noopener">在线浏览 RE03 示例文件</a> · <a href="/geant4/re03/RE03.zip" download>下载 RE03 源码 ZIP</a>
>
> 本文依据本地 Geant4 11.4.2 RE03 示例整理。文中源码链接可直接跳转对应文件和行号；本地编译缓存及临时验证文件不随博客公开。示例源码保留原版权及许可声明，使用时遵循 [Geant4 软件许可](https://cern.ch/geant4/license)。
 
这份笔记面向已经了解基础辐射物理、刚开始读 C++ 和 Geant4 源码的读者。以本工作区的 `RE03/` 为准，沿着一次模拟的执行顺序读。当前已完成学习导读、文件地图和全部八课。

每次问一个主题。解答同步写入对应章节，新主题按学习顺序追加，追问尽量并入原节。若发现前面的说法需要修正，直接更新对应段落，并用本地文件和行号注明依据。

源码课程按「行号｜原始代码｜这行的讲解」逐行对照。版权、分隔注释和空行按用途标注。

## 学习导读 · 先认识这次模拟

Geant4 启动后先建立空气世界和水模体，再执行指定的命令宏。以 `run.mac` 为例，宏创建一个与水盒范围重合的虚拟计分网格，把粒子枪切换到负缪子，然后模拟 2,000 个事件。每个事件发射一颗动能为 1 GeV 的负缪子。Geant4 追踪初级与次级粒子，把各体素里的 γ 输运步数累计起来，最后写入 `nOfStepGamma.txt`。程序注册的物理表是 `FTFP_BERT`，粒子枪在宏覆盖前默认发射电子。 <a href="/geant4/re03/index.html?file=RE03.cc#L74" target="_blank" rel="noopener">程序入口</a> · <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L38" target="_blank" rel="noopener">粒子枪</a> · <a href="/geant4/re03/index.html?file=run.mac#L14" target="_blank" rel="noopener">主宏</a>

```text
main()
  → 注册几何、物理表和用户动作，初始化内核
  → 按顺序执行 run.mac
  → 建计分网格，设置负缪子，执行 /run/beamOn 2000
  → 每个事件生成初级粒子，逐步输运，累加计分
  → 执行 /score/dumpQuantityToFile，写出各体素的 γ 步数
```

### 已学 · 什么是宏

Geant4 命令宏是一份文本命令清单，通常以 `.mac` 结尾。程序按顺序执行这些命令，效果类似于在交互界面逐条输入。用 `./RE03 run.mac` 启动，程序会将 `run.mac` 交给 Geant4 执行。 <a href="/geant4/re03/index.html?file=RE03.cc#L99" target="_blank" rel="noopener">批处理入口</a>

```text
/gun/particle mu-
/run/beamOn 2000
```

第一行切换粒子种类，第二行启动 2,000 个事件。改宏中的事件数后，运行该宏即可使用新设置，无需重新编译。事件数和粒子种类是本次运行的配置。C++ 中用 `#define` 定义的宏属于预处理机制，这里讲的是 Geant4 的命令宏。 <a href="/geant4/re03/index.html?file=run.mac#L34" target="_blank" rel="noopener">run.mac</a>

### 怎样读每一课

先问清楚**谁调用这个函数、什么时候调用、调用后产生了什么**，再把结果对回物理问题。遇到 C++ 语法，只补读懂当前例子需要的部分。每读完一节，挑一个值或状态做核对，例如在 `run.out` 中找出粒子切换、运行开始和文件导出的先后顺序。

整个例子反复用到四个词。**Run** 是一批事件，**event** 是一次初级入射及之后产生的全部历史，**track** 是一颗粒子的轨迹，**step** 是 Geant4 推进这条轨迹的一段。这里的 γ 步数反映输运如何分步，步的终点可以由物理过程或几何边界决定。

## 分步学习与可复制的提问提示词

每次复制一条即可。有追问可以先停留在当前课。

### 第 1 课 · 从 `main()` 到执行宏

> 请带我从上到下读本地 `RE03/RE03.cc` 的 `main()`。从 `main(int argc, char** argv)` 开始，解释 `argc`、`argv[1]`、`auto*` 和 `->`。对比 `./RE03` 与 `./RE03 run.mac` 的执行顺序，指出何时初始化、何时读取宏、哪条命令才真正开始模拟。每段都标出本地源码位置，并给我一道检查理解的小题。

### 第 2 课 · 空气、水盒和几何坐标

> 请讲解 `RE03DetectorConstruction.hh` 和 `.cc`。从谁调用 `Construct()` 开始，说明材料、形状、逻辑体积和物理放置的关系。带我用半边长算出空气盒、水盒、入射面的坐标和粒子在空气中的起始距离。

### 第 3 课 · 用户动作与初级粒子

> 请一起讲解 `RE03ActionInitialization` 和 `RE03PrimaryGeneratorAction` 的头文件与实现。画出从 `Build()` 到 `GeneratePrimaries()` 再到 `G4ParticleGun` 的调用关系，说明默认电子如何被宏切换成负缪子，以及动能、方向、位置和每事件粒子数如何确定。先以串行为主，再补充两种并行方式。

### 第 4 课 · 物理表、事件和输运

> 请沿 `/run/beamOn` 追踪一个事件。用一颗 1 GeV 的负缪子从空气进入水、产生次级粒子的例子，解释 `FTFP_BERT` 的职责，以及 run、event、track、step 的层级。标清哪些步骤由 RE03 用户代码执行，哪些由 Geant4 内核执行。

### 第 5 课 · 宏中的网格、计分器和筛选器

> 请逐段讲解 `run.mac` 的 `/score` 命令。帮我算出体素尺寸，解释质量几何和平行世界的分工，以及每个粒子筛选器绑定到哪个计分器。用一颗 γ 穿过几个体素的例子说明步数为何会随分格改变。

### 第 6 课 · 输出文件和自定义 writer

> 请用 `run.out` 和已验证的 `nOfStepGamma.txt` 追踪从事件计分到写文件的过程。选一行数据解释体素索引、步数和、平方和与 `entry`。再读 `RE03UserScoreWriter.hh` 和 `.cc`，对比默认三维逐格输出与沿 z 求和的二维投影，并说明当前程序实际调用了哪一个。

### 第 7 课 · 可视化与三个变体

> 请讲解 `vis.mac`、`draw.mac`、`drawSlice.mac`、`drawCylinderSlice.mac` 和 `run2.mac` 至 `run4.mac`。分别指出它们在什么时机执行、创建或读取哪张网格、画的是切片还是投影、会不会导出文件。再对比相接盒网格、重叠盒网格和圆柱网格的布置。

### 第 8 课 · 构建、运行和复盘

> 请讲解 `CMakeLists.txt`、`GNUmakefile`、`build-vis/`、`README.md`、`History` 和 `run.out`。用本地工程说明如何区分源码、构建产物与运行输出，以及如何从日志核对 Geant4 版本、物理表、运行模式和事件数。最后给我一个基于临时宏的练习，保留工程源码。

### 通用追问

> 我对第 ___ 课里「___」这句话有疑问。请用本地代码或本次输出核对，给我一个具体例子。如果原表述有误或容易误解，请同步修改 `RE03_Study.md` 的对应段落。

## 文件地图

| 文件 | 在本地示例中的作用 |
|---|---|
| <a href="/geant4/re03/index.html?file=RE03.cc" target="_blank" rel="noopener">RE03.cc</a> | 程序入口，注册 Geant4 组件，决定执行哪份宏并在退出时清理。 |
| <a href="/geant4/re03/index.html?file=include%2FRE03DetectorConstruction.hh" target="_blank" rel="noopener">RE03DetectorConstruction.hh</a> | 声明几何构造类和它保存的材料、体积成员。 |
| <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc" target="_blank" rel="noopener">RE03DetectorConstruction.cc</a> | 定义空气、水材料以及两个嵌套盒子的尺寸和位置。 |
| <a href="/geant4/re03/index.html?file=include%2FRE03ActionInitialization.hh" target="_blank" rel="noopener">RE03ActionInitialization.hh</a> | 声明动作初始化类及 `Build()` 和 `BuildForMaster()`。 |
| <a href="/geant4/re03/index.html?file=src%2FRE03ActionInitialization.cc" target="_blank" rel="noopener">RE03ActionInitialization.cc</a> | 按运行模式安装初级粒子生成动作，包含子事件并行分支。 |
| <a href="/geant4/re03/index.html?file=include%2FRE03PrimaryGeneratorAction.hh" target="_blank" rel="noopener">RE03PrimaryGeneratorAction.hh</a> | 声明初级粒子生成动作及其粒子枪成员。 |
| <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc" target="_blank" rel="noopener">RE03PrimaryGeneratorAction.cc</a> | 设置粒子枪默认值，在每个事件开始时生成初级顶点。 |
| <a href="/geant4/re03/index.html?file=include%2FRE03UserScoreWriter.hh" target="_blank" rel="noopener">RE03UserScoreWriter.hh</a> | 声明可选 writer 及其导出接口。 |
| <a href="/geant4/re03/index.html?file=src%2FRE03UserScoreWriter.cc" target="_blank" rel="noopener">RE03UserScoreWriter.cc</a> | 实现沿第三个体素索引求和的二维输出，当前构建的入口使用 Geant4 默认 writer。 |
| <a href="/geant4/re03/index.html?file=run.mac" target="_blank" rel="noopener">run.mac</a> | 主算例，定义一张盒网格，运行负缪子射束并导出 γ 步数。 |
| <a href="/geant4/re03/index.html?file=run2.mac" target="_blank" rel="noopener">run2.mac</a> | 演示沿 z 相接的三张盒网格。 |
| <a href="/geant4/re03/index.html?file=run3.mac" target="_blank" rel="noopener">run3.mac</a> | 演示空间重叠的粗、细两张盒网格。 |
| <a href="/geant4/re03/index.html?file=run4.mac" target="_blank" rel="noopener">run4.mac</a> | 演示圆柱网格和圆柱切片。 |
| <a href="/geant4/re03/index.html?file=vis.mac" target="_blank" rel="noopener">vis.mac</a> | 交互启动时配置查看器、几何显示和轨迹显示。 |
| <a href="/geant4/re03/index.html?file=draw.mac" target="_blank" rel="noopener">draw.mac</a> | 设置色标并循环调用盒网格切片宏。 |
| <a href="/geant4/re03/index.html?file=drawSlice.mac" target="_blank" rel="noopener">drawSlice.mac</a> | 读取变量指定的层号，绘制一张盒网格切片。 |
| <a href="/geant4/re03/index.html?file=drawCylinderSlice.mac" target="_blank" rel="noopener">drawCylinderSlice.mac</a> | 读取方向和层号变量，绘制一张圆柱网格切片。 |
| <a href="/geant4/re03/index.html?file=CMakeLists.txt" target="_blank" rel="noopener">CMakeLists.txt</a> | 找到 Geant4，编译链接可执行程序，把宏复制到构建目录。 |
| <a href="/geant4/re03/index.html?file=GNUmakefile" target="_blank" rel="noopener">GNUmakefile</a> | 提供依赖 Geant4 旧式 make 配置的构建入口。 |
| <a href="/geant4/re03/index.html?file=README.md" target="_blank" rel="noopener">README.md</a> | 示例说明。物理表与初级粒子的描述和本地实际代码有出入，实际配置见本页导读。 |
| <a href="/geant4/re03/index.html?file=History" target="_blank" rel="noopener">History</a> | 记录示例版本和功能变更。 |
| <a href="/geant4/re03/index.html?file=run.out" target="_blank" rel="noopener">run.out</a> | 一次既有串行运行的终端日志。 |
| build-vis/（本地构建产物，未公开） | 已有可执行文件、宏副本和生成的构建文件。 |

## 第 1 课 · 逐行读 `RE03.cc` 的 `main()`

### 先认识四种写法

| 写法 | 在当前程序里的含义 |
|---|---|
| `argc` | 命令行参数项数，通常把程序启动名称也算一项。`./RE03` 是 1 项，`./RE03 run.mac` 是 2 项。 |
| `argv[1]` | 参数列表中下标为 1 的一项。C++ 下标从 0 开始，所以 `argv[0]` 通常是程序启动名称，`argv[1]` 是第一个额外参数。在本例的批处理命令中，它是 `run.mac`。函数参数位置上的 `char** argv` 可以理解成一列 C 风格的文本字符串。 |
| `auto*` | 请编译器从右侧表达式推断指针指向的类型。第 58 行得到 `G4RunManager*`，也就是一个指向运行管理器的指针。实际创建的是哪种运行管理器，由工厂选择。 |
| `->` | 通过指针访问对象的成员。`runManager->Initialize()` 相当于 `(*runManager).Initialize()`，是在被指向的运行管理器对象上调用 `Initialize()`。 |

#### 追问 · 我怎么给 main 传参数

在终端启动程序时，把要传的内容写在程序名后面。Shell 拆分命令行，程序启动时，C++ 运行环境将项数和各项文本交给 `main()`。同一条命令行就提供了这两个值。

| 在终端输入 | `argc` | `argv[0]` | 第一个额外参数 |
|---|---:|---|---|
| `./RE03` | 1 | `"./RE03"` | 无 |
| `./RE03 run.mac` | 2 | `"./RE03"` | `argv[1] = "run.mac"` |

在本例中，`argc == 1` 让第 53 行先创建交互会话对象。程序继续初始化，然后在第 101 行执行 `vis.mac`。其中的 `/vis/open` 打开可视化查看器，第 102 行的 `SessionStart()` 等待后续命令。这里的 `1` 只是启动项数，选择交互模式是 RE03 代码为这个值规定的行为。 <a href="/geant4/re03/index.html?file=RE03.cc#L48" target="_blank" rel="noopener">RE03.cc 第 48 行</a> · <a href="/geant4/re03/index.html?file=RE03.cc#L99" target="_blank" rel="noopener">交互分支</a> · <a href="/geant4/re03/index.html?file=vis.mac#L2" target="_blank" rel="noopener">查看器命令</a>

`new` 创建一个动态分配的对象并返回指针，`nullptr` 表示空指针，`delete` 销毁指针指向的对象并释放其内存。谁负责销毁，要看对象的所有权。本例把几何、物理表和用户动作初始化对象交给运行管理器管理。

### 第 48–71 行 · 决定界面模式，创建运行和计分管理器

| 行 | 这行代码做什么 |
|---|---|
| 48 | `int main(int argc,char** argv)` 定义程序入口。两个参数接收命令行，前面的 `int` 表示程序结束时返回一个整数状态。 |
| 49 | `{` 打开 `main()` 函数体。 |
| 51 | `G4UIExecutive* ui = nullptr;` 声明界面对象的指针，先将它设为空。 |
| 52 | `if ( argc == 1 ) {` 检查是否只有程序启动名称。如果是，就进入交互界面创建块。 |
| 53 | `ui = new G4UIExecutive(argc, argv);` 创建交互会话对象，把它的地址保存到 `ui`。会话要到第 102 行才开始。 |
| 54 | `}` 结束这段条件分支。 |
| 58 | `G4RunManagerFactory::CreateRunManager()` 通过工厂创建运行管理器，返回的指针存到 `runManager`。`::` 表示在工厂类的作用域中找这个方法。 |
| 59 | `runManager->SetNumberOfThreads(4);` 在支持该设置的并行模式中请求 4 个工作线程。线程数决定如何分配计算，事件数由后面的宏决定。 |
| 62 | `GetRunManagerType() == G4RunManager::subEventMasterRM` 比较当前运行管理器的类型，判断是否为子事件并行的主运行管理器。`==` 是比较，`=` 用于赋值。 |
| 63 | `{ G4GeometryManager::GetInstance()->RequestParallelOptimisation(false); }` 在上一个条件成立时，取几何管理器并关闭并行几何优化。花括号在同一行，给这个条件分支划定范围。优化涉及几何导航的准备方式。 |
| 66 | `G4ScoringManager::GetScoringManager()` 取得计分管理器的指针并启用命令式计分。稍后宏才能用 `/score/...` 来定义网格和计分量。 |
| 67 | `scManager->SetVerboseLevel(1);` 将计分日志的详细级别设为 1，比如输出计分配置相关信息。 |
| 71 | `// scManager->SetScoreWriter(new RE03UserScoreWriter());` 已被注释。此行展示如何替换 writer，当前实际走 Geant4 的默认 writer。 |

源码中的 `//` 行是注释，分隔线和空行用于排版。上表特意解释了第 71 行，因为它虽然被注释，却能帮助判断实际采用哪个 writer。 <a href="/geant4/re03/index.html?file=RE03.cc#L48" target="_blank" rel="noopener">RE03.cc 第 48 行</a>

### 第 76–97 行 · 注册应用部件并初始化

| 行 | 这行代码做什么 |
|---|---|
| 76 | `G4VUserDetectorConstruction* detector = new RE03DetectorConstruction;` 创建本例的几何构造对象，用 Geant4 约定的几何基类指针接住它。基类可以理解为框架规定的接口，具体材料和体积在本例的类里定义。 |
| 77 | `runManager->SetUserInitialization(detector);` 把几何构造对象交给运行管理器。初始化几何时，框架会调用本例的 `Construct()` 来建立空气世界和水盒。 |
| 79 | `G4VUserPhysicsList* physics = new FTFP_BERT;` 创建 `FTFP_BERT` 物理表，用 Geant4 的物理表基类指针保存。物理表为粒子配置可参与的物理过程。 |
| 80 | `runManager->SetUserInitialization(physics);` 把物理表交给运行管理器。同名的 `SetUserInitialization` 接受不同类型的参数，C++ 按参数类型确定调用哪个版本。 |
| 84 | `RE03ActionInitialization* actions = new RE03ActionInitialization;` 创建本例的动作初始化对象。它负责配置之后生成初级粒子的动作。 |
| 85 | `runManager->SetUserInitialization(actions);` 注册这个对象。具体何时调用 `Build()` 或 `BuildForMaster()` 取决于运行模式，例如串行模式在注册这一步就调用 `Build()`。安装粒子源与实际发射一颗粒子是两个时刻。 |
| 88 | `G4VisManager* visManager = new G4VisExecutive;` 创建可视化管理器。交互与批处理都经过此行。 |
| 89 | `visManager->Initialize();` 初始化可视化系统，例如注册可用的图形驱动。实际打开查看器的命令在 `vis.mac` 中。 |
| 93 | `runManager->Initialize();` 初始化 Geant4 内核，准备质量几何和物理过程。并行模式还可在初始化阶段准备工作线程。这一行尚未开始输运 `run.mac` 请求的 2,000 个事例。 |
| 97 | `G4UImanager* UImanager = G4UImanager::GetUIpointer();` 取得 Geant4 的命令管理器。它负责解释命令字符串。第 51 行的 `ui` 是交互会话对象的指针，两种启动方式都可以通过这里的命令管理器执行宏。 |

<a href="/geant4/re03/index.html?file=RE03.cc#L74" target="_blank" rel="noopener">RE03.cc 第 74 行</a>

### 第 99–121 行 · 执行宏、等待交互和退出

| 行 | 这行代码做什么 |
|---|---|
| 99 | `if (ui)` 判断交互会话指针是否非空。第 53 行创建过会话才走这一支。 |
| 100 | `{` 打开交互分支。 |
| 101 | `UImanager->ApplyCommand("/control/execute vis.mac");` 执行可视化宏，打开查看器，绘制几何并配置轨迹显示。 |
| 102 | `ui->SessionStart();` 开始交互会话，这个调用等到会话结束才返回。期间可以输入 `/control/execute run.mac` 等命令。 |
| 103 | `delete ui;` 会话结束后销毁这个交互对象。 |
| 104 | `}` 结束交互分支。 |
| 105 | `else` 选择另一个分支。在这里对应启动时提供了额外参数的情况。 |
| 106 | `{` 打开批处理分支。 |
| 107 | `G4String command = "/control/execute ";` 保存执行宏的命令前缀，末尾空格把命令名和文件名分开。 |
| 108 | `G4String fileName = argv[1];` 将第一个额外参数复制到 `fileName`。例如 `run.mac`。 |
| 109 | `UImanager->ApplyCommand(command+fileName);` 把两段文字拼接成 `/control/execute run.mac`，交给 Geant4 执行。宏中的命令依次运行。 |
| 110 | `}` 结束批处理分支。 |
| 117 | `delete visManager;` 销毁可视化管理器。 |
| 118 | `delete runManager;` 销毁运行管理器。它也负责清理已经交给它管理的几何、物理表和用户动作等对象。 |
| 120 | `return 0;` 结束程序并返回退出状态 0。这里没有用 `ApplyCommand()` 的返回值设置进程退出状态，宏是否完整执行还可以查看日志和输出文件。 |
| 121 | `}` 关闭整个 `main()` 函数体。 |

<a href="/geant4/re03/index.html?file=RE03.cc#L99" target="_blank" rel="noopener">RE03.cc 第 99 行</a> · <a href="/geant4/re03/index.html?file=vis.mac" target="_blank" rel="noopener">vis.mac</a>

### 两种启动方式与真正的事件起点

两条路径都先经过第 93 行，准备几何和物理。区别在于初始化之后谁选择运行什么命令。

| 启动方式 | 初始化后的执行顺序 |
|---|---|
| `./RE03` | 第 101 行执行 `vis.mac`，第 102 行进入交互会话。现有 `vis.mac` 只有可视化设置。若在会话中输入 `/control/execute run.mac`，才会接着走主宏的模拟流程。退出会话后清理。 |
| `./RE03 run.mac` | 第 109 行直接执行 `run.mac`。宏先配置网格，第 37 行切换到负缪子，第 38 行 `/run/beamOn 2000` 开始处理 2,000 个事件。运行结束后第 45 行导出 γ 步数，宏执行完毕后程序清理并退出。 |

因此，第 89 行准备可视化，第 93 行准备模拟内核，第 101 或 109 行交由 Geant4 执行宏。**真正触发这批粒子历史的是 `run.mac` 第 38 行的 `/run/beamOn 2000`**。从物理上说，初始化准备好“粒子走在哪里、用什么物理规则走”，`beamOn` 才让 Geant4 开始生成事件和抽样输运。 <a href="/geant4/re03/index.html?file=run.mac#L37" target="_blank" rel="noopener">主宏中的运行与导出命令</a>

### 追问 · 写自己的 Geant4 程序时，main 里哪些代码常用

`main()` 通常负责把程序的部件装配起来。新项目可以沿用 RE03 的执行顺序，再把注册的几何类、物理表和动作替换成适合该问题的配置。

| 常见步骤 | RE03 中的代码和变化点 |
|---|---|
| 创建运行管理器 | 第 58 行 `G4RunManagerFactory::CreateRunManager()`。它负责管理初始化和运行。 |
| 注册三个部件 | 第 76–85 行用 `SetUserInitialization(...)` 注册几何、物理表和动作初始化对象。这个注册方式常用，具体的类和物理表随项目变化。 |
| 初始化 | 第 93 行 `runManager->Initialize()`。RE03 直接在 C++ 中调用，也有程序通过 `/run/initialize` 来安排初始化时机。 |
| 发起运行 | RE03 在第 109 行执行指定的宏，由宏里的 `/run/beamOn 2000` 发起运行。纯 C++ 控制的程序也可以在初始化后调用 `runManager->BeamOn(n)`。 |
| 清理资源 | 第 117–118 行 `delete` 释放前面用 `new` 或工厂创建、由 `main()` 管理的对象。 |

第 59 行的线程数按运行方式设置。第 62–63 行针对子事件并行。第 66 行的 `G4ScoringManager` 用于 RE03 这种通过 `/score/...` 建网格的命令式计分；其他程序也可以在 C++ 中配置敏感探测器和计分。第 88–89 行和第 101–102 行负责可视化与交互，可按项目需要选用。第 79 行的 `FTFP_BERT` 是本例选用的物理表，选择取决于你要研究的粒子、能区和过程。 <a href="/geant4/re03/index.html?file=RE03.cc#L58" target="_blank" rel="noopener">RE03.cc 第 58 行</a>

从 RE03 起步时，想改**水盒尺寸或材料**，先找 `RE03DetectorConstruction.cc`。想改**这一次的粒子种类、事件数、网格或导出量**，先找 `run.mac`。想改**程序的默认粒子枪设置或发射抽样逻辑**，先找 `RE03PrimaryGeneratorAction.cc`。当你需要换物理表、注册另一套应用组件或改变程序入口的运行方式，才优先看 `RE03.cc`。 <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L78" target="_blank" rel="noopener">几何</a> · <a href="/geant4/re03/index.html?file=run.mac#L14" target="_blank" rel="noopener">主宏</a> · <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L38" target="_blank" rel="noopener">粒子枪</a>

### 自测

假设你用 `./RE03` 启动，窗口已显示水盒，但你还没有输入命令。此时 `argc` 是多少？已经执行到 `main()` 的哪个调用，处理了多少个物理事件？接下来，在窗口里输入哪条命令可以用 `run.mac` 发起模拟？该宏中的哪一行真正开始处理事件？

#### 自测答案

1. **`argc = 1`。** 命令行里只有程序启动名称 `./RE03`，它是 `argv[0]`。
2. **程序在第 102 行的 `ui->SessionStart()` 里等待输入，此时已处理 0 个物理事件。** 第 101 行已经执行 `vis.mac` 并画出水盒，所以窗口里可以先看到几何。
3. **在窗口中输入 `/control/execute run.mac`。** `/control/execute` 后面要跟要执行的宏文件名。程序会按顺序执行 `run.mac` 中的命令。
4. **`run.mac` 第 38 行的 `/run/beamOn 2000` 开始处理 2,000 个事件。** 同样的 `/control/execute` 也能用来执行 `vis.mac`。它会执行指定文件里的命令，文件里有 `/run/beamOn` 才会启动这批粒子事件。

<a href="/geant4/re03/index.html?file=RE03.cc#L99" target="_blank" rel="noopener">交互会话入口</a> · <a href="/geant4/re03/index.html?file=run.mac#L38" target="_blank" rel="noopener">开始处理事件的命令</a>

## 第 2 课 · 空气、水盒和几何坐标

### 谁调用 Construct()

```text
RE03.cc 的 main()
  → 第 76 行创建 RE03DetectorConstruction 对象
  → 第 77 行把对象注册给运行管理器
  → 第 93 行调用 runManager->Initialize()
    → Geant4 内核初始化几何
      → 运行管理器经由基类指针调用 RE03DetectorConstruction::Construct()
        → DefineMaterials()
        → SetupGeometry()
        → 返回世界体积 fWorldPhys
```

第 76 行的 `new` 会先调用 C++ 构造函数 `RE03DetectorConstruction()`，把四个指针初始化为空，把 `fConstructed` 设为 `false`。框架稍后调用的 `Construct()` 是另一个方法。首次进入时 `!fConstructed` 为真，代码把标志设为 `true`，取得材料、建好体积，然后返回世界。如果同一个对象再次进入 `Construct()`，它按本例的实现直接返回已有世界。 <a href="/geant4/re03/index.html?file=RE03.cc#L74" target="_blank" rel="noopener">程序注册和初始化</a> · <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L49" target="_blank" rel="noopener">构造函数与 Construct</a>

### 头文件和实现文件怎么分工

| 本地位置 | 读到的内容 |
|---|---|
| `.hh` 第 29–36 行 | `#ifndef`、`#define` 和文件末尾的 `#endif` 一起防止头文件被重复处理。随后引入基类声明，并提前声明后面仅通过指针使用的类型。 |
| `.hh` 第 38–46 行 | `public G4VUserDetectorConstruction` 表示继承 Geant4 的几何接口。`virtual` 让框架经由基类指针调用到本例的实现。这里声明构造函数、析构函数、`Construct()` 和 `ConstructSDandField()`。 |
| `.hh` 第 48–57 行 | `private` 下的 `DefineMaterials()` 和 `SetupGeometry()` 是内部步骤。成员保存空气、水、世界放置、水盒放置及是否已建好的标志。 |
| `.cc` 第 49–85 行 | 构造函数设初值，析构函数体为空。`Construct()` 负责串起材料和几何。`G4NistManager` 查找或构建标准材料 `G4_WATER` 与 `G4_AIR`。 |
| `.cc` 第 88–116 行 | 创建两个盒子的形状、逻辑体积和放置，为水盒设置白色可见属性。`ConstructSDandField()` 的方法体为空，本例的计分网格由宏定义。 |

<a href="/geant4/re03/index.html?file=include%2FRE03DetectorConstruction.hh#L29" target="_blank" rel="noopener">RE03DetectorConstruction.hh</a> · <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L49" target="_blank" rel="noopener">RE03DetectorConstruction.cc</a>

### 材料、形状、逻辑体积和物理放置

| 层次 | 以水盒为例 |
|---|---|
| 材料 `G4Material` | `fWater` 指向 `G4_WATER`，提供组成、密度等物理属性。 |
| 形状 `G4Box` | `phantomSolid` 定义一个盒子，沿三轴的半边长各为 1 m。形状对象在源码中命名为 `Calor`。 |
| 逻辑体积 `G4LogicalVolume` | `phantomLogical` 把盒形状与水材料绑定，逻辑体积命名为 `Phantom`。 |
| 物理放置 `G4PVPlacement` | `fPhantomPhys` 指向水盒的一次实际放置。它把 `Phantom` 放进母体 `worldLogical`，相对母体平移为 `(0,0,0)`、旋转为零。 |

空气世界也经历相同三步 `G4Box → G4LogicalVolume → G4PVPlacement`。它的世界放置没有母体。水盒是它的子体积，Geant4 在水盒范围内使用水材料，在水盒外且世界内使用空气。水盒显示为白色由可视化属性决定。 <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L88" target="_blank" rel="noopener">形状、材料绑定和放置</a>

### 用半边长算坐标

`G4Box` 的三个尺寸参数分别是 `x`、`y`、`z` 方向的半边长。对没有旋转的盒子，每轴的范围是「中心减半边长」到「中心加半边长」，全长是半边长的两倍。

| 体积 | 世界坐标中心 | 三轴半边长 | 每轴的坐标范围 | 全尺寸 |
|---|---|---|---|---|
| 空气世界 `World` | `(0,0,0)` | `(2,2,2) m` | `[-2,+2] m` | 4 m × 4 m × 4 m |
| 水盒 `Phantom` | `(0,0,0)` | `(1,1,1) m` | `[-1,+1] m` | 2 m × 2 m × 2 m |

粒子枪在 `(0,0,-1.01 m)`，初始方向 `(0,0,1)` 指向 `+z`。枪的位置满足 `-2 m < -1.01 m < -1 m`，因此处于空气中。沿初始方向直线前进时，先到水盒的负 `z` 面 `z = -1.00 m`，名义入射点为 `(0,0,-1.00 m)`。

```text
沿 z 轴向右 (+z)

-2.00 m              -1.01 m    -1.00 m                 +1.00 m      +2.00 m
世界边界 ─── 空气 ──── 粒子枪 ──── 水入口 ═══════ 水盒 ═══════ 水出口 ── 空气 ── 世界边界
                         └─ 1 cm ─┘
```

发射点到水面的轴向间距是 `(-1.00 m) - (-1.01 m) = 0.01 m = 1 cm`。这是按起始方向算出的几何距离，实际输运会由 Geant4 抽样步长及可能发生的相互作用。 <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L93" target="_blank" rel="noopener">两个盒子的半边长和放置</a> · <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L48" target="_blank" rel="noopener">粒子枪位置和方向</a>

### 逐行读 RE03DetectorConstruction.hh

两份文件的第 1–25 行都是 Geant4 的版权、许可和免责注释。第 26 行的 `@file` 对应源码中的 `\file` 文档标签，第 27 行的 `\brief` 概述文件职责，头文件是类声明，实现文件是方法定义。第 28 行和其余空行用于分段。以下行号参照本地文件。 <a href="/geant4/re03/index.html?file=include%2FRE03DetectorConstruction.hh" target="_blank" rel="noopener">头文件</a>

| 行 | 解释 |
|---|---|
| 29 | `#ifndef RE03DetectorConstruction_h` 检查这个预处理宏是否尚未定义，满足条件才处理下面的内容。 |
| 30 | `#define RE03DetectorConstruction_h 1` 定义标记。同一编译单元再次包含这个头文件时，第 29 行的条件就不成立。这是 C++ 的头文件保护。 |
| 32 | 引入 Geant4 几何构造基类 `G4VUserDetectorConstruction` 的定义，供第 38 行继承。 |
| 33 | 引入 Geant4 的通用类型和声明，例如第 57 行的 `G4bool`。 |
| 35 | 前置声明 `G4VPhysicalVolume`。这里仅用到指向它的指针，编译器先知道有这个类即可。 |
| 36 | 前置声明 `G4Material`，供材料指针声明使用。 |
| 38 | 声明 `RE03DetectorConstruction` 公开继承 Geant4 的几何构造接口。 |
| 39 | `{` 打开类定义。 |
| 40 | `public:` 开始公开区域，其他代码可以访问这些声明。 |
| 41 | 声明无参数构造函数，`new RE03DetectorConstruction` 会调用它。 |
| 42 | 声明虚析构函数。经由基类指针销毁对象时，会调用到派生类的析构函数。 |
| 44 | 再次写 `public:`，让下面一组方法也处于公开区域，便于阅读。 |
| 45 | 声明虚方法 `Construct()`，返回指向物理体积的指针。运行管理器会通过基类接口调用本例的实现。 |
| 46 | 声明虚方法 `ConstructSDandField()`。`void` 表示无返回值，Geant4 用它配置敏感探测器和场。 |
| 48 | `private:` 开始私有区域，下面的方法属于类内部。 |
| 49 | 声明 `DefineMaterials()`，负责取得材料。 |
| 50 | 声明 `SetupGeometry()`，负责构造并放置体积。 |
| 52 | 再次写 `private:`，将下列数据成员单独列在一组。 |
| 53 | 声明空气材料指针 `fAir`。 |
| 54 | 声明水材料指针 `fWater`。 |
| 55 | 声明世界物理体积指针 `fWorldPhys`。 |
| 56 | 声明水盒物理体积指针 `fPhantomPhys`。 |
| 57 | 声明布尔成员 `fConstructed`，用它记录是否已经走过构建流程。 |
| 58 | `};` 关闭并结束类定义。 |
| 60 | `#endif` 结束第 29 行开启的预处理条件。 |

#### 追问 · 什么是虚析构函数，为什么需要它

`~RE03DetectorConstruction()` 是析构函数。构造函数在对象创建时初始化它，析构函数在对象销毁时执行清理，例如释放这个对象负责管理的资源。名字前的 `~` 表示析构函数。

在 RE03 中，`main()` 用 `G4VUserDetectorConstruction* detector = new RE03DetectorConstruction;` 创建几何对象。指针的类型是 Geant4 的基类，实际对象却是 RE03 的派生类。程序结束时，`main()` 销毁运行管理器，运行管理器再通过基类指针销毁这个几何对象。基类的析构函数是虚函数，因此销毁过程先执行 `~RE03DetectorConstruction()`，再执行基类的析构函数。如果基类析构函数缺少 `virtual`，用这种基类指针删除派生对象在 C++ 中会产生未定义行为。

本例的析构函数体只有一条空语句。之所以能正确通过基类指针销毁对象，是因为 Geant4 的基类已将析构函数声明为 `virtual`。派生类的析构函数自动继承这一性质，第 42 行再写 `virtual` 是显式说明。这个只有空函数体的派生类析构函数也可以由编译器自动生成。 <a href="/geant4/re03/index.html?file=RE03.cc#L76" target="_blank" rel="noopener">对象创建</a> · <a href="/geant4/re03/index.html?file=RE03.cc#L117" target="_blank" rel="noopener">程序清理</a> · <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L61" target="_blank" rel="noopener">本例析构实现</a>

### 逐行读 RE03DetectorConstruction.cc

#### 第 29–46 行 · 引入依赖

| 行 | 解释 |
|---|---|
| 29 | 引入本类的头文件，让编译器核对下面实现的方法与声明是否匹配。 |
| 31 | `G4Box.hh` 提供盒形形状，用于第 93、100 行。 |
| 32 | `G4Colour.hh` 提供颜色类，用于第 108 行。 |
| 33 | `G4LogicalVolume.hh` 提供逻辑体积类，用于绑定形状与材料。 |
| 34 | `G4Material.hh` 提供材料类定义，本文件用材料指针保存空气和水。 |
| 35 | `G4MultiFunctionalDetector.hh` 提供能挂接多个计分器的敏感探测器类。本文件没有创建该对象。 |
| 36 | `G4NistManager.hh` 提供标准材料管理器，第 82–84 行用它。 |
| 37 | `G4PSEnergyDeposit.hh` 提供能量沉积计分器类，本文件没有直接创建它。 |
| 38 | `G4PSNofStep.hh` 提供步数计分器类，本文件没有直接创建它。 |
| 39 | `G4PSTrackLength.hh` 提供轨迹长度计分器类，本文件没有直接创建它。 |
| 40 | `G4PVPlacement.hh` 提供物理放置类，用于放置世界和水盒。 |
| 41 | `G4SDManager.hh` 提供敏感探测器管理器，本文件没有直接调用它。 |
| 42 | `G4SDParticleFilter.hh` 提供按粒子种类过滤的类，本文件没有直接创建它。 |
| 43 | `G4SystemOfUnits.hh` 提供单位常量，例如第 93、100 行的 `m`。 |
| 44 | `G4VPrimitiveScorer.hh` 提供基本计分器的基类，本文件没有直接使用它。 |
| 45 | `G4VisAttributes.hh` 提供可视化属性类，用于设置水盒的颜色和可见性。 |
| 46 | `G4ios.hh` 提供 Geant4 的输入输出接口，如 `G4cout`。本文件没有直接使用这些输出接口。 |

#### 第 49–85 行 · 构造对象、构建入口与材料

| 行 | 解释 |
|---|---|
| 49 | 定义本类的构造函数。左边的类名和 `::` 指明它属于哪个类。 |
| 50 | 冒号开始成员初始化列表，先调用几何基类的构造函数。 |
| 51 | 将空气材料指针 `fAir` 初始化为空指针，此处用整数常量 `0` 表示空指针。 |
| 52 | 将水材料指针 `fWater` 初始化为空。 |
| 53 | 将世界物理体积指针 `fWorldPhys` 初始化为空。 |
| 54 | 将水盒物理体积指针 `fPhantomPhys` 初始化为空。 |
| 55 | `fConstructed(false)` 表示初始状态尚未建好几何。 |
| 56 | `{` 开始构造函数体。进入这里时，上述初始化已经完成。 |
| 57 | 单独的 `;` 是空语句，函数体在此没有额外动作。 |
| 58 | `}` 结束构造函数。 |
| 61 | 定义析构函数，`~` 是析构函数名的一部分。 |
| 62 | `{` 开始析构函数体。 |
| 63 | 空语句，本类在这里没有显式清理动作。 |
| 64 | `}` 结束析构函数。 |
| 67 | 定义 `Construct()`，返回类型是 `G4VPhysicalVolume*`。 |
| 68 | `{` 开始 `Construct()` 函数体。 |
| 69 | `!fConstructed` 读取并取反标志。首次调用时标志为 `false`，所以进入花括号内。 |
| 70 | 将标志设为 `true`，以后对此对象调用时会跳过这个构建块。 |
| 71 | 调用 `DefineMaterials()`，使空气和水指针可供下一步使用。 |
| 72 | 调用 `SetupGeometry()` 建立并放置两个盒子。 |
| 73 | `}` 结束首次构建的条件块。 |
| 74 | 返回 `fWorldPhys`，让 Geant4 从最外层世界获得几何树。 |
| 75 | `}` 结束 `Construct()`。 |
| 78 | 定义 `DefineMaterials()`，`void` 表示无返回值，结果保存到成员里。 |
| 79 | `{` 开始材料函数体。 |
| 82 | 取得标准材料管理器的实例，指针保存为 `NISTman`。 |
| 83 | 查找或构建 `G4_WATER`，把材料指针保存到 `fWater`。 |
| 84 | 查找或构建 `G4_AIR`，把材料指针保存到 `fAir`。 |
| 85 | `}` 结束材料函数。 |

第 48、60、66、77 和 87 行是分隔注释。第 80–81 行提示这里使用 NIST 材料。

#### 第 88–116 行 · 形状、放置与显示

| 行 | 解释 |
|---|---|
| 88 | 定义 `SetupGeometry()`。这里直接设置对象成员，因此返回类型为 `void`。 |
| 89 | `{` 开始几何设置函数体。 |
| 93 | 创建名为 `World` 的盒形对象，三个半边长都是 2 m。用通用形状指针 `G4VSolid*` 保存。 |
| 94 | 创建名为 `World` 的逻辑体积，将形状 `worldSolid` 和材料 `fAir` 绑定。 |
| 95 | 将空气世界放在原点，保存为 `fWorldPhys`。没有母体，详见下表。 |
| 100 | 创建名为 `Calor` 的盒形对象，三个半边长都是 1 m。 |
| 101 | 创建名为 `Phantom` 的逻辑体积，将 `phantomSolid` 和 `fWater` 绑定。 |
| 102 | 开始给 `fPhantomPhys` 赋值，等号右边换到下一行。 |
| 103 | 把水盒在空气母体中居中放置。这里的右侧和第 102 行共同组成一条语句。 |
| 107 | 行首 `//` 使这行不执行。如果启用这一行，将为世界逻辑体积设置不可见的显示属性。 |
| 108 | 创建可视化属性，RGB 为 `(1,1,1)`，即白色。 |
| 109 | 调用 `SetVisibility(true)`，把该属性设为可见。 |
| 110 | 将可视化属性绑定给水盒逻辑体积。它控制画面上的显示。 |
| 111 | `}` 结束几何设置函数。 |
| 113 | 定义 `ConstructSDandField()`。Geant4 在几何构建流程中调用此钩子。 |
| 114 | `{` 开始方法体。 |
| 115 | 空语句。RE03 在这里没有安装敏感探测器或场，主宏另行配置计分平行世界。 |
| 116 | `}` 结束方法。 |

第 90–92、97–99、104–106 行分别用注释标出世界、水模体和可视化三段。 <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc" target="_blank" rel="noopener">实现文件</a>

#### 第 95、103 行的放置参数

| 位置 | 世界放置 | 水盒放置 | 含义 |
|---|---|---|---|
| 1 | `0` | `0` | 空旋转指针，表示没有旋转。 |
| 2 | `G4ThreeVector()` | `G4ThreeVector()` | 零位移 `(0,0,0)`。水盒位移使用母体的坐标系。 |
| 3 | `worldLogical` | `phantomLogical` | 此次放置所采用的逻辑体积。 |
| 4 | `"World"` | `"Phantom"` | 物理放置的名称。 |
| 5 | `0` | `worldLogical` | 母体逻辑体积。世界的空指针表示没有母体。 |
| 6 | `false` | `false` | 这是 `pMany` 标志，此构造函数保留该参数。 |
| 7 | `0` | `0` | 副本号，用于识别一次放置。 |
| 8 | 省略 | 省略 | `pSurfChk` 默认 `false`，因此这两次构造未开启自动重叠检查。 |

第 6 个参数 `pMany` 与第 8 个参数 `pSurfChk` 各有自己的含义。这里实际选用的是母体参数为 `G4LogicalVolume*` 的构造函数。 <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L93" target="_blank" rel="noopener">两次 G4PVPlacement 调用</a>

## 第 3 课 · 用户动作与初级粒子

### 串行模式下，先装枪，再配置，再逐事件发射

```text
注册动作时，执行一次
main() → runManager->SetUserInitialization(actions)
       → RE03ActionInitialization::Build()
         → new RE03PrimaryGeneratorAction
           → new G4ParticleGun(1)，设好电子和其他默认值
         → SetUserAction(...)，将初级生成动作交给运行管理器

内核初始化完成后，执行 run.mac
/gun/particle mu- → 粒子枪的命令处理器 → SetParticleDefinition(负缪子)
/run/beamOn 2000 → 开始运行

串行运行中，每个事件重复一次
G4RunManager::GenerateEvent() → 创建 G4Event
  → RE03PrimaryGeneratorAction::GeneratePrimaries(event)
    → G4ParticleGun::GeneratePrimaryVertex(event)
      → 将含一颗初级粒子的顶点加入这个 event
  → Geant4 后续追踪该事件中的粒子及其次级粒子
```

串行下，注册动作的第 85 行会立即触发 `Build()`，时间早于第 93 行初始化内核。创建和注册粒子枪是一次性的准备。每次 `GeneratePrimaries()` 由运行管理器在生成事件时调用。粒子枪将顶点及初级粒子记进事件，随后由 Geant4 内核负责输运。 <a href="/geant4/re03/index.html?file=RE03.cc#L82" target="_blank" rel="noopener">主程序</a> · <a href="/geant4/re03/index.html?file=src%2FRE03ActionInitialization.cc#L68" target="_blank" rel="noopener">安装动作</a> · <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L61" target="_blank" rel="noopener">生成初级粒子</a>

| 粒子枪属性 | C++ 构造时 | 独立运行 `run.mac` 时 |
|---|---|---|
| 粒子种类 | `e-`，电子 | 第 37 行改为 `mu-`，负缪子 |
| 动能 | 1 GeV | 1 GeV |
| 初始方向 | `(0,0,1)`，沿 `+z` | 沿 `+z` |
| 发射点 | `(0,0,-1.01 m)` | 同一点，位于水入口面上游 1 cm 的空气中 |
| 每事件初级粒子数 | `G4ParticleGun(1)`，1 颗 | 每事件仍为 1 颗 |
| 事件数 | 粒子枪构造时没有指定 | `/run/beamOn 2000` 请求 2,000 个事件 |

Geant4 11.4.2 的 `G4ParticleGunMessenger` 处理 `/gun/particle`，从粒子表找到 `mu-` 后调用 `SetParticleDefinition()`。本例第 51 行按动能配置粒子枪，所以改粒子种类后动能保留为 1 GeV。电子与负缪子的静质量不同，**相同动能下的动量大小不同**，但代码设定的方向仍然是 `+z`。这几项初始条件均固定，粒子后续的相互作用和轨迹由蒙特卡罗输运决定。 <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L41" target="_blank" rel="noopener">默认值</a> · <a href="/geant4/re03/index.html?file=run.mac#L37" target="_blank" rel="noopener">宏中的粒子和事件数</a>

### 逐行读 RE03ActionInitialization.hh

四个文件的第 1–25 行是版权、许可和免责说明。第 26 行是 Doxygen 文件名标签，第 27 行标明它是类定义还是实现。空行和各 `.cc` 中的点线注释用于分段。

| 行 | 解释 |
|---:|---|
| 29 | `#ifndef RE03ActionInitialization_h` 检查头文件保护标记是否尚未定义。 |
| 30 | `#define RE03ActionInitialization_h 1` 定义标记，使后续重复包含时能跳过这一段。 |
| 32 | 引入 Geant4 的动作初始化基类定义。 |
| 34 | 定义本例的动作初始化类，公开继承 `G4VUserActionInitialization`。 |
| 35 | `{` 打开类定义。 |
| 36 | `public:` 开始公开区域。 |
| 37 | 声明无参数构造函数，`main()` 创建对象时使用。 |
| 38 | 声明析构函数。`override` 让编译器检查它确实覆盖了基类的虚析构函数。 |
| 40 | 再写一次 `public:`，将两个框架回调排在一组。 |
| 41 | 声明主线程回调 `BuildForMaster()`。`const` 限制对当前对象成员的修改，`override` 检查基类是否有对应的虚方法。 |
| 42 | 声明 `Build()`。串行和相关工作线程由框架调用这个回调，它也带有 `const override`。 |
| 43 | `};` 结束类定义。 |
| 45 | `#endif` 结束头文件保护。 |

<a href="/geant4/re03/index.html?file=include%2FRE03ActionInitialization.hh#L29" target="_blank" rel="noopener">动作初始化头文件</a>

### 逐行读 RE03ActionInitialization.cc

| 行 | 解释 |
|---:|---|
| 29 | 引入本类声明，供下面定义它的方法。 |
| 30 | 引入运行管理器接口，供查询当前管理器和它的类型。 |
| 31 | 引入 Geant4 的粒子类型集合，供取用电子、正电子和 γ 的定义。 |
| 32 | 引入新轨迹分类枚举，供使用 `fSubEvent_0`。 |
| 33 | 引入本例的初级粒子生成动作，供 `new RE03PrimaryGeneratorAction`。 |
| 36 | 定义动作初始化类的构造函数。 |
| 37 | `{` 开始构造函数体。 |
| 38 | `;` 是空语句，构造时没有额外动作。 |
| 39 | `}` 结束构造函数。 |
| 42 | 定义动作初始化类的析构函数。 |
| 43 | `{` 开始析构函数体。 |
| 44 | 空语句，该对象没有在这里手动释放的资源。 |
| 45 | `}` 结束析构函数。 |
| 48 | 定义主线程回调 `BuildForMaster()`。 |
| 49 | `{` 开始这个回调的方法体。 |
| 50 | 取得当前运行管理器的指针，局部变量 `runManager` 的类型由 `auto*` 推断。 |
| 53 | 用 `==` 检查它是否是子事件并行的主运行管理器。 |
| 54 | `{` 开始条件成立时执行的代码块。 |
| 56 | 注册编号为 0 的子事件类型，设定每批容量为 100 条轨迹。 |
| 58 | 将电子 `e-` 的默认轨迹分类设为 `fSubEvent_0`，交给该类型子事件处理。 |
| 59 | 对正电子 `e+` 作相同的分类。 |
| 60 | 对光子 `gamma` 作相同的分类。 |
| 63 | 创建并注册初级粒子生成动作。在这个分支中，粒子源安装在主线程。 |
| 64 | `}` 结束子事件主线程的条件块。 |
| 65 | `}` 结束 `BuildForMaster()`。 |
| 68 | 定义 `Build()`，串行和工作线程各按框架的调用路径进入这个方法。 |
| 69 | `{` 开始 `Build()` 的方法体。 |
| 70 | 取得当前调用线程的运行管理器。 |
| 73 | `!=` 表示“不等于”。若当前管理器类型不是子事件工作线程类型，就进入下面的块。串行和普通事件级工作线程都满足。 |
| 74 | `{` 开始注册粒子源的条件块。 |
| 76 | `new` 创建一个初级生成动作，随即运行它的构造函数。继承来的 `SetUserAction(...)` 将它注册给当前运行管理器。 |
| 77 | `}` 结束条件块。 |
| 78 | `}` 结束 `Build()`。 |

第 35、41、47、67 行是分隔注释。第 52、55、57、62、72、75 行提示并行分支的目的。第 75 行的注释着重提及工作线程，第 73 行的实际条件也允许串行模式进入。 <a href="/geant4/re03/index.html?file=src%2FRE03ActionInitialization.cc#L29" target="_blank" rel="noopener">动作初始化实现</a>

### 逐行读 RE03PrimaryGeneratorAction.hh

| 行 | 解释 |
|---:|---|
| 29 | 检查头文件保护标记 `RE03PrimaryGeneratorAction_h`。 |
| 30 | 定义这个标记，避免后续重复处理。 |
| 32 | 引入 Geant4 初级粒子生成动作基类的定义。 |
| 33 | 引入 Geant4 的通用类型和声明。 |
| 35 | 前置声明 `G4ParticleGun`，供第 48 行声明其指针。 |
| 36 | 前置声明 `G4Event`，供第 45 行声明事件指针参数。 |
| 38 | 定义本例的初级粒子生成动作类，公开继承 Geant4 的相应接口。 |
| 39 | `{` 打开类定义。 |
| 40 | `public:` 开始公开区域。 |
| 41 | 声明无参数构造函数，创建动作时在其中配置粒子枪。 |
| 42 | 声明虚析构函数，销毁动作时由实现释放它持有的粒子枪。 |
| 44 | 再写一次 `public:`，将事件回调单独列为一组。 |
| 45 | 声明虚方法 `GeneratePrimaries(G4Event*)`。它接受当前事件的指针，向事件中放入初级粒子。`void` 表示不返回值。 |
| 47 | `private:` 开始私有区域。 |
| 48 | 声明成员指针 `fParticleGun`，用于保存这个动作拥有的粒子枪。 |
| 49 | `};` 结束类定义。 |
| 51 | `#endif` 结束头文件保护。 |

<a href="/geant4/re03/index.html?file=include%2FRE03PrimaryGeneratorAction.hh#L29" target="_blank" rel="noopener">粒子源头文件</a>

### 逐行读 RE03PrimaryGeneratorAction.cc

| 行 | 解释 |
|---:|---|
| 29 | 引入本例的初级粒子生成动作声明。 |
| 31 | 引入事件类 `G4Event` 的定义。 |
| 32 | 引入 `G4ParticleDefinition`，它表示粒子种类及其属性。 |
| 33 | 引入 `G4ParticleGun`，供创建和配置粒子枪。 |
| 34 | 引入粒子表 `G4ParticleTable`，供按名称查找粒子定义。 |
| 35 | 引入单位常量，下面使用 `m` 和 `GeV`。 |
| 38 | 定义初级粒子生成动作的构造函数。 |
| 39 | 开始初始化列表，先构造基类部分，再把 `fParticleGun` 设为空指针。 |
| 40 | `{` 开始构造函数体。 |
| 41 | `G4int n_particle = 1;` 设置每次触发枪时要创建的初级粒子数。 |
| 42 | 用这个数创建 `G4ParticleGun`，把返回的指针存入 `fParticleGun`。 |
| 45 | 取得 Geant4 粒子表的指针。 |
| 46 | 声明 Geant4 字符串 `particleName`。 |
| 47 | 先给 `particleName` 赋值 `"e-"`，再把这个字符串作为查找参数。返回的 `particle` 指向电子的定义。 |
| 48 | `SetParticleDefinition(particle)` 将电子设为枪的默认粒子。 |
| 49 | `SetParticleMomentumDirection(...)` 将动量方向设为 `(0,0,1)`，也就是 `+z`。 |
| 50 | `SetParticlePosition(...)` 把发射位置设在 `(0,0,-1.01 m)`。 |
| 51 | `SetParticleEnergy(1. * GeV)` 将枪在这里保存的量设为 1 GeV 的动能。 |
| 52 | `}` 结束构造函数。此时粒子枪已配置完成。 |
| 55 | 定义初级粒子生成动作的析构函数。 |
| 56 | `{` 开始析构函数体。 |
| 57 | `delete fParticleGun;` 销毁由第 42 行创建、由动作拥有的枪。 |
| 58 | `}` 结束析构函数。 |
| 61 | 定义 `GeneratePrimaries()`，将传进来的当前事件指针命名为 `anEvent`。 |
| 62 | `{` 开始生成方法体。 |
| 63 | 调用粒子枪的 `GeneratePrimaryVertex(anEvent)`，按当前设置创建初级顶点和初级粒子，并加入当前事件。 |
| 64 | `}` 结束生成方法。 |

第 37、54、60 行是分隔注释，第 44 行标记接下来的默认粒子运动学设置。 <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L29" target="_blank" rel="noopener">粒子源实现</a>

### 两种并行方式与串行的区别

| 模式 | 谁安装和使用粒子枪 | 并行单位 |
|---|---|---|
| 串行 | 注册动作初始化对象时，单一运行管理器调用 `Build()`，安装一个粒子源。 | 同一线程依次处理事件。 |
| 事件级并行，包括本地默认的 `Tasking` | 主线程调用 `BuildForMaster()`，其中的子事件条件为假。工作线程各调用 `Build()`，安装各自的粒子源并为自己处理的事件生成初级粒子。 | 工作线程之间分配完整事件。 |
| 子事件并行 | 主线程的 `BuildForMaster()` 注册类型 0 并创建粒子源，主线程生成初级粒子。子事件工作线程进入 `Build()` 时被第 73 行排除，使用分发来的轨迹。 | 同一个事件里，被分到子事件的轨迹可以交给工作线程。本例把电子、正电子和 γ 分到类型 0。 |

`run.mac` 的初级粒子是 `mu-`，本例第 58–60 行没有把它加入该分类。它在输运中产生的符合分类的次级轨迹可以交给子事件工作线程。第 56 行的 `100` 是该类型子事件的轨迹批容量，`2000` 来自主宏的事件数。以上子事件路径按本地 Geant4 11.4.2 源码核对，本课未另行运行该模式。 <a href="/geant4/re03/index.html?file=src%2FRE03ActionInitialization.cc#L48" target="_blank" rel="noopener">并行分支</a>

## 第 4 课 · 从 beamOn 追踪一个事件

### Run、event、track、step

| 层级 | Geant4 类型 | 在 RE03 中的例子 |
|---|---|---|
| Run | `G4Run` | 一次 `/run/beamOn 2000` 请求处理 2,000 个事件。 |
| Event | `G4Event` | 其中一次粒子历史，从这次发射的负缪子开始，包含它及其后代在该事件中的输运。 |
| Track | `G4Track` | 某一颗粒子输运时的状态对象，保存位置、动能、方向、轨迹 ID 等。负缪子和每颗被生成的次级粒子分别有自己的 track。 |
| Step | `G4Step` | 内核推进同一条 track 的一次更新，记录步前、步后的状态以及步长、能量沉积等。 |

```text
Run
└─ Event（例如事件 0）
   ├─ Track 1  负缪子
   │  ├─ Step 1  从空气走到水面
   │  └─ Step 2  在水中电离，生成一颗次级电子
   └─ 次级电子的 Track
      ├─ Step 1
      └─ 后续 Step
```

初级粒子和次级粒子可以属于同一个事件。一条 track 可以跨过空气、水和多个计分体素，边界处通常结束一段 step。在日志中，`Track ID` 标识当前粒子，`Parent ID` 追溯产生它的轨迹，初级粒子在本例中的 `Parent ID` 为 0。

### RE03 的 C++ 代码怎样交给内核

| 本地行号 | 代码 | 职责 |
|---|---|---|
| RE03.cc 66 | `G4ScoringManager::GetScoringManager()` | RE03 启用内核的命令式计分。 |
| RE03.cc 76 | `new RE03DetectorConstruction` | RE03 创建几何配置对象，其构建方法定义空气和水。 |
| RE03.cc 77 | `SetUserInitialization(detector)` | RE03 将几何对象交给框架。 |
| RE03.cc 79 | `new FTFP_BERT` | RE03 选用 Geant4 提供的参考物理表。 |
| RE03.cc 80 | `SetUserInitialization(physics)` | RE03 注册物理表，内核据此准备物理过程。 |
| RE03.cc 84 | `new RE03ActionInitialization` | RE03 创建动作初始化对象。 |
| RE03.cc 85 | `SetUserInitialization(actions)` | RE03 注册动作。串行时框架在这里调用 `Build()`。 |
| RE03ActionInitialization.cc 76 | `SetUserAction(new RE03PrimaryGeneratorAction)` | RE03 创建并注册初级粒子生成动作。 |
| RE03.cc 93 | `runManager->Initialize()` | RE03 请求初始化，由内核建立几何和物理。 |
| RE03.cc 109 | `UImanager->ApplyCommand(command+fileName)` | RE03 在批处理模式提交执行宏的命令，由内核逐条执行。 |
| RE03PrimaryGeneratorAction.cc 47 | `FindParticle(particleName = "e-")` | RE03 从粒子表取得默认电子定义。 |
| RE03PrimaryGeneratorAction.cc 48 | `SetParticleDefinition(particle)` | RE03 将默认种类设为电子，随后宏覆盖它。 |
| RE03PrimaryGeneratorAction.cc 49 | `SetParticleMomentumDirection(...)` | RE03 设定初始方向为 `+z`。 |
| RE03PrimaryGeneratorAction.cc 50 | `SetParticlePosition(...)` | RE03 将发射点设在 `z = -1.01 m`。 |
| RE03PrimaryGeneratorAction.cc 51 | `SetParticleEnergy(1. * GeV)` | RE03 将初级粒子的动能设为 1 GeV。 |
| RE03PrimaryGeneratorAction.cc 61 | `GeneratePrimaries(G4Event* anEvent)` | 内核调用的 RE03 方法。参数指向这次要填入初级粒子的事件。 |
| RE03PrimaryGeneratorAction.cc 62 | `{` | 打开 RE03 的事件回调函数体。 |
| RE03PrimaryGeneratorAction.cc 63 | `fParticleGun->GeneratePrimaryVertex(anEvent)` | RE03 调用 Geant4 的粒子枪，在当前事件里添加一个初级顶点和一颗初级粒子。 |
| RE03PrimaryGeneratorAction.cc 64 | `}` | 回调结束，控制权返回内核。 |

<a href="/geant4/re03/index.html?file=RE03.cc#L65" target="_blank" rel="noopener">程序配置</a> · <a href="/geant4/re03/index.html?file=src%2FRE03PrimaryGeneratorAction.cc#L41" target="_blank" rel="noopener">粒子枪与生成回调</a>

### 逐条读 run.mac

下面逐条解释宏里的所有可执行命令。以 `#` 开头的行和空行用于说明和分段。

| 行 | 命令 | 作用 |
|---:|---|---|
| 16 | `/score/create/boxMesh boxMesh_1` | 创建名为 `boxMesh_1` 的盒式计分网格。 |
| 17 | `/score/mesh/boxSize 100. 100. 100. cm` | 三轴半边长设为 100 cm，网格范围与水盒相同。 |
| 18 | `/score/mesh/nBin 30 30 30` | 每轴分 30 格，总计 27,000 个体素。 |
| 20 | `/score/quantity/energyDeposit eDep` | 注册能量沉积计分器。 |
| 21 | `/score/quantity/nOfStep nOfStepGamma` | 注册名为 `nOfStepGamma` 的步数计分器。 |
| 22 | `/score/filter/particle gammaFilter gamma` | 给第 21 行的计分器加上 γ 筛选。 |
| 23 | `/score/quantity/nOfStep nOfStepEMinus` | 注册电子步数计分器。 |
| 24 | `/score/filter/particle eMinusFilter e-` | 将第 23 行的计分限制为电子。 |
| 25 | `/score/quantity/nOfStep nOfStepEPlus` | 注册正电子步数计分器。 |
| 26 | `/score/filter/particle ePlusFilter e+` | 将第 25 行的计分限制为正电子。 |
| 28 | `/score/close` | 结束当前网格的定义。 |
| 30 | `/score/list` | 列出已定义的网格和计分器。 |
| 34 | `/control/doifInteractive /vis/disable` | 交互模式运行时暂时关闭可视化。 |
| 35 | `/control/verbose 2` | 设置命令处理的日志详细级别。 |
| 36 | `/run/verbose 2` | 设置运行管理相关日志的详细级别。 |
| 37 | `/gun/particle mu-` | 将默认电子换成负缪子。粒子枪的动能仍是 1 GeV，每事件发一颗。 |
| 38 | `/run/beamOn 2000` | 请求内核开始一个 run，共处理 2,000 个事件。 |
| 39 | `/control/doifInteractive /vis/enable` | 交互模式下，在运行结束后重新启用可视化。 |
| 45 | `/score/dumpQuantityToFile boxMesh_1 nOfStepGamma nOfStepGamma.txt` | 将网格中的 γ 步数写到指定文件。 |
| 52 | `/control/ifInteractive draw.mac` | 交互模式下调用绘图宏。 |

<a href="/geant4/re03/index.html?file=run.mac#L14" target="_blank" rel="noopener">run.mac</a>

### 内核怎样处理一个事件

以下按本机 Geant4 11.4.2 的**串行路径**列出与本课直接相关的代码。RE03 负责布置几何、设定源和计分，表中的内核语句负责推进运行与粒子。

| 内核代码 | 这条语句的作用 |
|---|---|
| `G4RunMessenger` 的 `is >> nev >> macroFileName >> nst` | 解析事件数和可选的运行参数。本宏只传入事件数。 |
| `runManager->BeamOn(nev)` | 将命令交给运行管理器，`nev` 为 2000。 |
| `ConfirmBeamOnCondition()` | 检查是否可以开始运行。 |
| `ConstructScoringWorlds()` | 根据宏中的定义构建计分网格所在的平行世界。 |
| `RunInitialization()` | 为本次 run 做准备。 |
| `DoEventLoop(n_event, macroFile, n_select)` | 逐个进入事件处理。 |
| `currentEvent = GenerateEvent(i_event)` | 建立并填好当前事件。这里的 `i_event` 是事件编号。 |
| `new G4Event(i_event)` | 创建一份空的事件对象。 |
| `userPrimaryGeneratorAction->GeneratePrimaries(anEvent)` | 回调 RE03 的第 61–64 行，让粒子枪把一颗负缪子加入事件。 |
| `eventManager->ProcessOneEvent(currentEvent)` | 进入事件输运。事件管理器将初级粒子转换为 track 并放入待处理栈。 |
| `PopNextTrack(...)` | 取出待输运的轨迹。每个被创建并纳入追踪的次级粒子也通过事件的轨迹栈继续处理。 |
| `trackManager->ProcessOneTrack(track)` | 由追踪管理器推进当前粒子的轨迹。 |
| `fpSteppingManager->Stepping()` | 对这条 track 执行一次 step。输运边界和物理过程等都可能限制步长。适用的沿步过程也可以在几何限步时更新能量。 |
| `GimmeSecondaries()`、`StackTracks(secondaries)` | 收集产生的次级轨迹，并按相应轨迹状态交回事件栈处理。 |
| `AnalyzeEvent(currentEvent)` | 将已完成的事件交给运行分析路径。 |
| `UpdateScoring()` | 收集该事件的计分结果，累加到 run 的网格中。 |
| `RunTermination()` | 结束本次 run，之后宏继续向下执行，最终导出计分。 |

内核追踪一颗粒子时会连续执行多个 step。沿步能损仍可在由几何边界限制的步内发生。平行网格的边界也可能限制步长，所以 γ 的步数会包含输运分段。 [Geant4 11.4.2 运行管理器](https://github.com/Geant4/geant4/blob/v11.4.2/source/run/src/G4RunManager.cc) · [Geant4 11.4.2 事件管理器](https://github.com/Geant4/geant4/blob/v11.4.2/source/event/src/G4EventManager.cc)

### FTFP_BERT 给这个事件提供什么

`FTFP_BERT` 是一整套参考物理表。这里与负缪子和电磁次级粒子直接相关的是它注册的 `G4EmStandardPhysics`。例如，负缪子可以电离、发生多重散射或轫致辐射，电子也可以产生轫致辐射，γ 可以发生光电效应或康普顿散射。是否发生、何时发生、生成什么次级粒子，由内核使用材料、粒子的状态及适用的过程模型来抽样。

名字里的 FTFP 指 Fritiof 与 Precompound 的组合，BERT 指 Bertini 级联，主要描述物理表的强子非弹性部分。下面这条真实轨迹里的 `muIoni`、`eBrem` 和 `phot` 属于电磁过程。 [FTFP_BERT 的 11.4.2 注册代码](https://github.com/Geant4/geant4/blob/v11.4.2/source/physics_lists/lists/src/FTFP_BERT.cc) · [Geant4 参考物理表说明](https://geant4.web.cern.ch/documentation/dev/plg_html/PhysicsListGuide/reference_PL/FTFP_BERT.html)

### 本机复跑的一条事件

在临时目录复制主宏，将事件数改为 1，并用 `/random/setSeeds 12345 67890` 固定随机种子、用 `/tracking/verbose 2` 打开逐步日志，使用串行模式运行。以下数据来自这一次抽样。

| 日志记录 | 怎样理解 |
|---|---|
| `mu-`，Track ID 1，Parent ID 0，`Step# 0` | 初级负缪子从 `z = -1010 mm` 出生，动能 1000 MeV。编号 0 的 `initStep` 行记录初始状态。 |
| 负缪子 Step 1，`CoupledTransportation`，步长 10 mm，`NextVolume = Phantom` | 从空气抵达 `z = -1000 mm` 的水入口。日志记录的局部沉积约为 `0.000933 MeV`。 |
| 负缪子 Step 2，`muIoni`，步长约 21.7 mm | 在水中继续到 `z ≈ -978 mm`，这一步生成一颗约 0.359 MeV 的次级电子。 |
| 负缪子 Step 4，`ProcName = boxMesh_1` | 这一步由计分网格边界限制，日志仍记录了局部能量沉积。 |
| 同一事件中的电子 Track 70，Parent 1 | 这是负缪子的另一颗次级电子。它的一步 `eBrem` 产生约 3.95 keV 的 γ，后者的 Track ID 为 79。 |
| γ Track 79，Parent 70 | 在水里走约 0.0995 mm 后，经 `phot` 发生光电吸收，产生电子 Track 80。 |

这条分支可以用父子编号复核为 `mu-(1) → e-(70) → gamma(79) → e-(80)`。第一次 `muIoni` 产生的 0.359 MeV 电子与 Track 70 是两颗不同的电子。该串行验证处理了 1 个事件，仍生成 27,000 行体素数据，另有 3 行表头。这里记录的相互作用位置、能量和编号属于这次固定种子的样本。

## 第 5 课 · 虚拟网格、筛选器和步数

### run.mac 的每条 /score 命令

`main()` 第 66 行取得 `G4ScoringManager`，开启命令式计分。主宏在 `/run/beamOn 2000` 之前定义网格及测量项，内核在运行时用这张网格计分。主宏第 45 行在运行结束后执行。 <a href="/geant4/re03/index.html?file=RE03.cc#L65" target="_blank" rel="noopener">计分入口</a> · <a href="/geant4/re03/index.html?file=run.mac#L14" target="_blank" rel="noopener">主宏</a>

| 行 | 命令 | 参数和实际作用 |
|---:|---|---|
| 16 | `/score/create/boxMesh boxMesh_1` | 选择盒形，创建名为 `boxMesh_1` 的网格。名称供后续绘图和写文件使用。 |
| 17 | `/score/mesh/boxSize 100. 100. 100. cm` | 分别设定 `x`、`y`、`z` 半边长为 100 cm。 |
| 18 | `/score/mesh/nBin 30 30 30` | 沿三轴各分 30 格。这三个整数依次对应 `x`、`y`、`z`。 |
| 20 | `/score/quantity/energyDeposit eDep` | 给每个体素注册能量沉积计分器，命名为 `eDep`。各类粒子造成的局部能量沉积均可进入这个计分器。 |
| 21 | `/score/quantity/nOfStep nOfStepGamma` | 注册步数计分器并命名。粒子限制由下一行设定。 |
| 22 | `/score/filter/particle gammaFilter gamma` | 创建名为 `gammaFilter` 的筛选器，允许粒子类型 `gamma`，绑定到刚定义的 `nOfStepGamma`。 |
| 23 | `/score/quantity/nOfStep nOfStepEMinus` | 注册另一项独立的步数计分。 |
| 24 | `/score/filter/particle eMinusFilter e-` | 创建 `eMinusFilter`，允许 `e-`，绑定到 `nOfStepEMinus`。 |
| 25 | `/score/quantity/nOfStep nOfStepEPlus` | 注册第三项独立的步数计分。 |
| 26 | `/score/filter/particle ePlusFilter e+` | 创建 `ePlusFilter`，允许 `e+`，绑定到 `nOfStepEPlus`。 |
| 28 | `/score/close` | 结束对当前网格的定义，保留这张网格供随后运行使用。 |
| 30 | `/score/list` | 在终端列出网格、分格数、位置和计分器等配置。 |
| 45 | `/score/dumpQuantityToFile boxMesh_1 nOfStepGamma nOfStepGamma.txt` | 依次指定网格名、计分量名、输出文件名。把本次累计的 γ 步数写到当前工作目录。 |

筛选命令作用于当前计分器。在这份宏里，它总是紧跟其目标计分器。参数 `gammaFilter` 是给筛选器取的名字，`gamma` 才是它接收的粒子类型。筛选器只决定某一步是否进入这个计分器，粒子继续按物理模型输运。例如一条电子步可以为 `nOfStepEMinus` 加 1，同时把该步的局部能量沉积交给没有粒子筛选的 `eDep`。本次宏只导出 `nOfStepGamma`。 <a href="/geant4/re03/index.html?file=run.out#L102" target="_blank" rel="noopener">本地运行日志中的绑定记录</a> · [命令式计分文档](https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/Detector/commandScore.html)

### 算体素尺寸

每轴半边长都是 100 cm，故全长为 `2 × 100 cm = 200 cm`。每轴均匀分成 30 格，单格边长为 `200 cm ÷ 30 = 20/3 cm ≈ 6.667 cm`。体素为边长均约 6.667 cm 的立方体，共 `30 × 30 × 30 = 27,000` 格。每格体积为 `(20/3 cm)³ ≈ 296.3 cm³`。 <a href="/geant4/re03/index.html?file=run.mac#L16" target="_blank" rel="noopener">尺寸和分格命令</a>

### 平行世界怎样叠在水盒上

水盒 `Phantom` 在质量几何中，中心为原点，三轴范围各为 `[-100,+100] cm`。主宏中的计分网格同样以原点为中心，沿世界坐标轴对齐，范围也为 `[-100,+100] cm`。所以两者的外边界重合，内部分格由平行世界提供。粒子在质量几何中遇到的材料依然是水，在平行世界中则同时拥有一个计分格位置。`eDep` 等 scorer 用这一位置把步的得分归到相应体素。平行导航也可以在计分格边界限制一次步进。 <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L98" target="_blank" rel="noopener">水盒源码</a> · [11.4.2 盒形网格实现](https://github.com/Geant4/geant4/blob/v11.4.2/source/digits_hits/utils/src/G4ScoringBox.cc)

### 追问 · 体素的位置在哪里设置

RE03 在 `run.mac` 第 17–18 行设置整张计分网格的半边长和分格数，Geant4 据此自动排出所有体素。网格中心由 `/score/mesh/translate/xyz x y z unit` 指定，`run.mac` 采用默认中心 `(0,0,0)` 和默认的轴对齐。若需移动网格，可以像 `run2.mac` 第 6 行那样，在定义当前网格的 `/score/close` 之前设置平移。命令移动的是整张计分网格。水盒则由 C++ 第 103 行的 `G4PVPlacement` 单独放置。 <a href="/geant4/re03/index.html?file=run.mac#L16" target="_blank" rel="noopener">网格尺寸和分格</a> · <a href="/geant4/re03/index.html?file=run2.mac#L3" target="_blank" rel="noopener">网格平移实例</a> · <a href="/geant4/re03/index.html?file=src%2FRE03DetectorConstruction.cc#L100" target="_blank" rel="noopener">水盒放置</a>

以主宏的 `z` 轴为例，网格从 `-100 cm` 开始，每一格宽 `200/30 cm`。从 0 编号，第 `iZ` 层的下边界为 `-100 cm + iZ × (200/30 cm)`，中心再加半格。第 0 层的范围约为 `[-100.00,-93.33] cm`，中心约为 `-96.67 cm`。输出里的三个索引 `iX, iY, iZ` 可按这个方法换算到三轴坐标。

`run2.mac` 第一张网格的 `z` 半边长是 20 cm，中心设在 `-80 cm`，所以它覆盖 `[-100,-60] cm`。这张网格沿 `z` 分 20 格，每格宽 2 cm。 <a href="/geant4/re03/index.html?file=run2.mac#L3" target="_blank" rel="noopener">实际命令</a>

### 同一段 γ 轨迹，在粗细网格中记几步

设想一颗 γ 在水里沿 `+z` 走过从 `z=-100 cm` 到 `z=-80 cm` 的 20 cm 路段，横向位置避开格线。这段中假设没有物理相互作用，也没有其他限步因素。比较保持网格总尺寸相同的两种分法。

| 网格 | z 向单格宽 | 该段经过的完整体素 | 在这些格的出口结束的步 |
|---|---:|---:|---:|
| 原宏 `30 × 30 × 30` | `200/30 cm ≈ 6.667 cm` | 3 | 3 |
| 假设改为 `60 × 60 × 60` | `200/60 cm ≈ 3.333 cm` | 6 | 6 |

```text
同一段 20 cm，沿 +z 向右
z = -100 cm                      z = -80 cm
原网格   |---------|---------|---------|    3 段
细网格   |----|----|----|----|----|----|    6 段
```

步数计分器对每个通过粒子筛选的计分步，在对应的格子累加 1。在示意中，同一颗 γ 走了同样的 20 cm，却可以因体素边界增多而从 3 个计分步变成 6 个。示意中的数字来自几何分格。在实际运行中，物理相互作用也可能结束一个步，所以每格可能累计多步，结果无需按这个示意倍增。第 4 课的实测日志中，负缪子第 4 步的过程名就是 `boxMesh_1`，展示了网格限步。 [11.4.2 步数计分实现](https://github.com/Geant4/geant4/blob/v11.4.2/source/digits_hits/scorer/src/G4PSNofStep.cc)

## 第 6 课 · 从事件计分到文件输出

### 先对照日志和实际输出

工程自带的 `RE03/run.out` 在第 104 行记录了 `gammaFilter` 绑定到 `nOfStepGamma`，第 121 行记录 `/run/beamOn 2000`，第 890 行确认处理了 2,000 个事件，第 898 行才执行导出命令。下面的数据来自用本机 Geant4 11.4.2 单独做的另一次串行运行，同样执行 `run.mac` 并完成 2,000 个事件。实际输出含 3 行表头和 27,000 条体素数据。 <a href="/geant4/re03/index.html?file=run.out#L889" target="_blank" rel="noopener">工程日志</a> · 实测输出（原临时文件未归档）

```text
每个 γ 计分步             → 给当前事件中对应的体素累加 1
事件结束 UpdateScoring() → 把该体素的整事件步数加入网格的运行统计
本次 run 结束             → run.mac 执行 /score/dumpQuantityToFile
G4ScoringManager          → 选中网格，调用已安装的 writer
默认 G4VScoreWriter        → 遍历三维体素并输出 CSV 数据
```

RE03 用宏选择网格、筛选器、计分量和导出文件。Geant4 的 `G4PSNofStep` 把每个接受的步加入事件表。事件结束时，`UpdateScoring()` 取出事件计分集合，`G4ScoringManager` 让对应网格将各体素的整事件得分加入 `G4StatDouble` 统计。因此一个事件在某格记了 3 步，单次更新对步数和贡献 3、对平方和贡献 9、对 `entry` 贡献 1。对于这个步数计分器，没有在该格记到 γ 步的事件不会在该格产生一条统计输入。 [事件更新与写出](https://github.com/Geant4/geant4/blob/v11.4.2/source/run/src/G4RunManager.cc) · [默认 writer](https://github.com/Geant4/geant4/blob/v11.4.2/source/digits_hits/utils/src/G4VScoreWriter.cc)

### 读实测文件的第 13031 行

```text
# iX, iY, iZ, total(value) , total(val^2), entry
14,14,7,704,3028,295
```

| 字段 | 实测值 | 含义 |
|---|---:|---|
| `iX`、`iY`、`iZ` | `14,14,7` | 三个从 0 开始的体素索引。按第 5 课公式，该格中心约为 `(-3.33,-3.33,-50.00) cm`。 |
| `total(value)` | 704 | 各个事件在这个体素内的 γ 步数相加。 |
| `total(val^2)` | 3028 | 对每个事件在这个体素内的总步数先平方，再把各事件的平方相加。 |
| `entry` | 295 | 对这个体素有 γ 步数记录的事件数。 |

若计算每个入射粒子平均在该体素贡献的步数，分母取全部 2,000 个事件，所以 `704/2000 = 0.352 步/初级粒子`。每事件一颗初级粒子。若只看有记录的 295 个事件，条件平均值是 `704/295 ≈ 2.39 步/有记录事件`。 实测行（原临时文件未归档）

### 哪个 writer 实际生效

`RE03.cc` 第 45 行包含自定义头文件的语句和第 71 行注册自定义 writer 的语句都处于注释状态。当前输出来自 Geant4 默认 writer。两种方法都是由 `G4ScoringManager` 先设置所选网格，再调用 writer 的 `DumpQuantityToFile()`。设置网格时，基类保存 `fScoringMesh` 和三个方向的格数 `fNMeshSegments`。 <a href="/geant4/re03/index.html?file=RE03.cc#L65" target="_blank" rel="noopener">默认配置</a> · <a href="/geant4/re03/index.html?file=run.mac#L45" target="_blank" rel="noopener">导出命令</a>

### 逐行读 RE03UserScoreWriter.hh

两个文件的第 1–25 行为 Geant4 版权、许可与免责说明。第 26–27 行标识文件名和用途。空行用于分段。

| 行 | 原始代码 | 这行的讲解 |
|---:|---|---|
| 29 | `#ifndef RE03UserScoreWriter_h` | `#ifndef` 检查头文件保护标记。 |
| 30 | `#define RE03UserScoreWriter_h 1` | `#define` 定义标记，避免同一编译单元重复处理本文件。 |
| 32 | `#include "G4VScoreWriter.hh"` | 引入 Geant4 的 `G4VScoreWriter` 基类。 |
| 33 | `#include "globals.hh"` | 引入 Geant4 通用声明，例如 `G4String` 所需的类型声明。 |
| 40 | `class RE03UserScoreWriter : public G4VScoreWriter` | 定义公开继承 `G4VScoreWriter` 的自定义 writer 类。 |
| 41 | `{` | `{` 打开类定义。 |
| 42 | `public:` | `public:` 开始公开区域。 |
| 43 | `RE03UserScoreWriter();` | 声明无参数构造函数。 |
| 44 | `virtual ~RE03UserScoreWriter();` | 声明虚析构函数，支持通过基类指针正确销毁派生对象。 |
| 46 | `public:` | 再写 `public:`，单独列出导出接口。 |
| 48 | `virtual void DumpQuantityToFile(const G4String& psName, const G4String& fileName,` | 声明虚方法 `DumpQuantityToFile`，`psName` 是计分量名称，`fileName` 是输出文件名。二者以 `const G4String&` 传入，方法可读取原字符串。 |
| 49 | `const G4String& option);` | 接着声明 `option` 参数，用于传入输出选项，分号结束声明。 |
| 50 | `};` | `};` 结束类定义。 |
| 52 | `#endif` | `#endif` 结束头文件保护。 |

第 35–38、47 行是注释，说明该类的工作是把计分量写入文件。 <a href="/geant4/re03/index.html?file=include%2FRE03UserScoreWriter.hh#L29" target="_blank" rel="noopener">自定义 writer 头文件</a>

### 逐行读 RE03UserScoreWriter.cc

#### 第 29–68 行 · 引入依赖、创建对象与处理选项

| 行 | 原始代码 | 这行的讲解 |
|---:|---|---|
| 29 | `#include "RE03UserScoreWriter.hh"` | 引入本类的头文件，使下面的定义与声明对应。 |
| 31 | `#include "G4MultiFunctionalDetector.hh"` | 引入多功能敏感探测器的声明。这个 writer 直接读取已经累计的得分表。 |
| 32 | `#include "G4SDParticleFilter.hh"` | 引入粒子筛选器的声明。本文件里读的是已经筛选后的分数。 |
| 33 | `#include "G4VPrimitiveScorer.hh"` | 引入基本计分器的声明。 |
| 34 | `#include "G4VScoringMesh.hh"` | 引入网格类定义，供读取网格名、计分表等。 |
| 36 | `#include <fstream>` | `<fstream>` 提供用于写文件的 `std::ofstream`。 |
| 37 | `#include <map>` | `<map>` 提供用于按键查找的 `std::map`。 |
| 40 | `RE03UserScoreWriter::RE03UserScoreWriter() : G4VScoreWriter()` | 定义构造函数，用初始化列表构造基类 `G4VScoreWriter`。 |
| 41 | `{` | `{` 开始构造函数体。 |
| 42 | `;` | 空语句，函数体没有额外初始化动作。 |
| 43 | `}` | `}` 结束构造函数。 |
| 46 | `RE03UserScoreWriter::~RE03UserScoreWriter()` | 定义析构函数。 |
| 47 | `{` | `{` 开始析构函数体。 |
| 48 | `;` | 空语句，函数体没有显式清理。 |
| 49 | `}` | `}` 结束析构函数。 |
| 52 | `void RE03UserScoreWriter::DumpQuantityToFile(const G4String& psName, const G4String& fileName,` | 定义写出方法，接收计分量名和文件名。 |
| 53 | `const G4String& option)` | 续写第三个参数 `option`，结束参数列表。 |
| 54 | `{` | `{` 打开写出函数体。 |
| 55 | `using MeshScoreMap = G4VScoringMesh::MeshScoreMap;` | `using` 给网格的计分表类型取短名。该表从计分器名称映射到它的运行累计数据。 |
| 57 | `if (verboseLevel > 0) {` | 只有详细级别 `verboseLevel` 大于 0 时才输出提示。 |
| 58 | `G4cout << "User-defined DumpQuantityToFile() method is invoked." << G4endl;` | 打印正在使用自定义写出方法。 |
| 59 | `G4cout << "  -- to obtain a projection of the quantity <" << psName << "> onto the x-y plane --"` | 拼接提示文本和计分量名，说明要做 (xy) 投影。 |
| 60 | `<< G4endl;` | 用 `G4endl` 换行，结束第 59 行开始的同一条语句。 |
| 61 | `}` | `}` 结束日志条件块。 |
| 64 | `G4String opt = option;` | 把传入的 `option` 复制到局部变量 `opt`。 |
| 65 | `std::transform(opt.begin(), opt.end(), opt.begin(), (int (*)(int))(tolower));` | `std::transform` 对 `opt` 的字符逐个调用 `tolower`，结果写回原字符串。`(int (*)(int))` 指定要用的函数指针类型。 |
| 68 | `if (opt.size() == 0) opt = "csv";` | 空选项设为 `"csv"`。后续写出代码没有再根据 `opt` 分支，固定生成逗号分隔的投影。 |

#### 第 71–99 行 · 打开文件、查找计分并准备数组

| 行 | 原始代码 | 这行的讲解 |
|---:|---|---|
| 71 | `std::ofstream ofile(fileName);` | 打开指定文件用于写出，普通方式打开会截断原有同名文件。 |
| 72 | `if (!ofile) {` | 检查文件流是否可用。 |
| 73 | `G4cerr << "ERROR : DumpToFile : File open error -> " << fileName << G4endl;` | 打开失败时向错误流输出文件名。 |
| 74 | `return;` | `return` 提前结束方法。 |
| 75 | `}` | `}` 结束打开失败的分支。 |
| 76 | `ofile << "# mesh name: " << fScoringMesh->GetWorldName() << G4endl;` | 向文件写入网格名，行首 `#` 标记表头。 |
| 79 | `MeshScoreMap scMap = fScoringMesh->GetScoreMap();` | 取得所选网格的计分表，复制名称到数据指针的映射。 |
| 81 | `MeshScoreMap::const_iterator msMapItr = scMap.find(psName);` | 按 `psName` 查找计分量，迭代器指向查找结果。 |
| 82 | `if (msMapItr == scMap.end()) {` | 检查返回的迭代器是否等于 `end()`，以识别查找失败。 |
| 83 | `G4cerr << "ERROR : DumpToFile : Unknown quantity, \"" << psName << "\"." << G4endl;` | 查不到该计分量时打印错误。 |
| 84 | `return;` | 提前结束方法。此时文件已打开并写过网格名。 |
| 85 | `}` | `}` 结束查找失败的分支。 |
| 86 | `std::map<G4int, G4StatDouble*>* score = msMapItr->second->GetMap();` | 通过查找到的运行计分表取出体素映射，键是整数体素编号，值是统计对象指针。 |
| 87 | `ofile << "# primitive scorer name: " << msMapItr->first << G4endl;` | 把找到的计分器名称写进表头。`first` 是名称，上一行的 `second` 是对应的计分表对象指针。 |
| 90 | `ofile << "# xy projection" << G4endl;` | 写出 `# xy projection`。 |
| 91 | `ofile << fNMeshSegments[0] << " " << fNMeshSegments[1] << " " << G4endl;` | 写出 (x) 与 (y) 的格数，本例是 `30 30`。 |
| 94 | `std::vector<double> projy;` | 声明 `projy`，一条沿 (y) 的一维数组。 |
| 95 | `for (int y = 0; y < fNMeshSegments[1]; y++)` | 循环遍历所有 (y) 索引。 |
| 96 | `projy.push_back(0.);` | 每次追加一个 0，得到一条全零的数组。 |
| 97 | `std::vector<std::vector<double>> projxy;` | 声明 `projxy`，它的每个元素也是一个数组。 |
| 98 | `for (int x = 0; x < fNMeshSegments[0]; x++)` | 循环遍历所有 (x) 索引。 |
| 99 | `projxy.push_back(projy);` | 每次复制一条全零的 `projy`，组成可用 `projxy[x][y]` 访问的二维数组。 |

#### 第 101–127 行 · 沿 z 累加并写出记录

| 行 | 原始代码 | 这行的讲解 |
|---:|---|---|
| 101 | `ofile << std::setprecision(16);  // for double value with 8 bytes` | 将输出精度设为 16 位有效数字。接下来的循环只计算，实际投影写出从第 118 行开始。 |
| 102 | `for (int x = 0; x < fNMeshSegments[0]; x++) {` | 外层循环遍历所有 (x) 索引。 |
| 103 | `for (int y = 0; y < fNMeshSegments[1]; y++) {` | 中层循环遍历所有 (y) 索引。 |
| 104 | `for (int z = 0; z < fNMeshSegments[2]; z++) {` | 内层循环遍历这个 `(x,y)` 下的全部 (z) 层。 |
| 105 | `G4int idx = GetIndex(x, y, z);` | `GetIndex(x,y,z)` 把三维索引转换为计分表的整数键。对于该盒形网格，键是 `x × Ny × Nz + y × Nz + z`。 |
| 107 | `std::map<G4int, G4StatDouble*>::iterator value = score->find(idx);` | 按整数键在稀疏体素表里查找统计对象。 |
| 108 | `if (value != score->end()) projxy[x][y] += value->second->sum_wx();` | 找到时，加上该格的 `sum_wx()`，即本次步数计分的总步数。稀疏表中缺失的格子保持零贡献。 |
| 110 | `}  // z` | `}` 结束 (z) 循环，此列的所有深度已加总。 |
| 111 | `}  // y` | `}` 结束 (y) 循环。 |
| 112 | `}  // x` | `}` 结束 (x) 循环。 |
| 115 | `ofile << std::setprecision(16);  // for double value with 8 bytes` | 写数据前再次把输出精度设为 16 位有效数字。 |
| 116 | `for (int x = 0; x < fNMeshSegments[0]; x++) {` | 外层循环遍历二维投影的 (x) 坐标索引。 |
| 117 | `for (int y = 0; y < fNMeshSegments[1]; y++) {` | 内层循环遍历 (y) 坐标索引。 |
| 118 | `ofile << x << "," << y << ",";` | 写出 `x,y,`，包括第二个逗号。 |
| 119 | `ofile << projxy[x][y] << G4endl;` | 接着写此列沿 (z) 加总所得的分数，然后换行。 |
| 121 | `}  // y` | `}` 结束 (y) 循环。 |
| 122 | `}  // x` | `}` 结束 (x) 循环。 |
| 123 | `ofile << std::setprecision(6);` | 把输出精度设回 6。 |
| 126 | `ofile.close();` | `ofile.close()` 关闭文件，完成写出。 |
| 127 | `}` | `}` 结束整个写出方法。 |

第 39、45、51 行为分隔注释，第 56 行也是注释。第 63、67、70、78、89、93、100、114、125 行分别提示处理大小写、默认选项、打开文件、取表、写表头、建数组、累加、写数据和关文件。 <a href="/geant4/re03/index.html?file=src%2FRE03UserScoreWriter.cc#L29" target="_blank" rel="noopener">自定义 writer 实现</a>

### 三维逐格输出和二维投影

| 对比项 | 默认 writer 的实际输出 | 自定义 writer 的代码行为 |
|---|---|---|
| 用什么索引 | `x,y,z` | `x,y` |
| 一条数据覆盖哪里 | 一个体素 | 同一 `(x,y)` 下的整条 (z) 列 |
| 写哪些统计值 | 步数和、事件步数平方和、`entry` | 各层 `sum_wx()` 的总和 |
| 本例数据行数 | `30 × 30 × 30 = 27,000` | `30 × 30 = 900` |
| 可用来回答 | 某个深度的格子有多少 γ 步 | 整个深度加起来，在 (xy) 平面上的空间分布 |

我从实测默认文件取出固定 `(iX,iY)=(14,14)` 的 30 行，把第 4 列相加，结果是 **15,210**。按第 108 行的投影算法，同一组网格分数对应的二维数据行会是 `14,14,15210`。其中 `z=7` 那一层的 704 步只是总和的一部分。二维输出保留了沿 (z) 的总量，具体来自哪个深度需回到默认的三维文件。这个投影数是从实测三维文件复算的，当前程序运行时采用的是默认 writer。 <a href="/geant4/re03/index.html?file=src%2FRE03UserScoreWriter.cc#L101" target="_blank" rel="noopener">累加代码</a>

## 第 7 课 · 可视化、切片、投影和三种网格

### 先看宏的调用顺序

```text
无参数启动 ./RE03
  → main() 执行 vis.mac，打开查看器、画出几何
  → 进入交互会话
    → 执行 run.mac：建盒网格 → 发射负缪子 → 输出数据
       → 在交互模式调用 draw.mac
          → 反复调用 drawSlice.mac，画盒形网格切片
    → 独立选择 run2.mac 或 run3.mac：建盒网格 → 输运 → 画投影
    → 独立选择 run4.mac：建圆柱网格 → 输运
       → 反复调用 drawCylinderSlice.mac，画圆柱横截面
```

`run2.mac`、`run3.mac`、`run4.mac` 各自作为独立算例执行。新进程中直接执行这些宏时，粒子枪沿用 C++ 的默认 1 GeV 电子。三者都没有 `/score/dumpQuantityToFile` 命令。无参数启动会自动执行 `vis.mac`，带宏文件参数的批处理入口则直接执行所给宏。已有三份替代宏的批处理日志均到达绘图阶段，并提示当时没有图形系统，所以这些日志验证到绘图调用。 <a href="/geant4/re03/index.html?file=RE03.cc#L99" target="_blank" rel="noopener">启动入口</a> · <a href="/geant4/re03/index.html?file=README.md#L46" target="_blank" rel="noopener">示例说明</a>

**投影**会沿垂直于目标平面的方向求和，例如 \(xy\) 投影叠加所有 \(z\) 层。**切片**固定一个层号，显示该层的格子。绘图命令通过查看器呈现计分，写出计分文件由主宏的导出命令另行完成。 [命令式计分文档](https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/Detector/commandScore.html)

### vis.mac

无参数启动时由 `main()` 第 101 行执行。此时运行宏还没创建计分网格，看到的是已经初始化好的几何。该宏设置显示和轨迹，不导出计分文件。

| 行 | 原始命令 | 这行的讲解 |
|---:|---|---|
| 2 | `/vis/open` | 打开默认的可视化查看器。 |
| 7 | `/vis/drawVolume worlds` | 绘制当时已存在的世界及其体积。初始场景包含空气世界和水盒。 |
| 9 | `/vis/viewer/set/viewpointThetaPhi 105 165 deg` | 设置观察方向，极角 105°、方位角 165°。 |
| 10 | `/vis/viewer/zoom 2.0` | 将当前视野放大两倍，几何本身仍按原尺寸定义。 |
| 13 | `/vis/scene/endOfEventAction accumulate` | 可视化启用时，在事件间累积显示内容，便于同时看到多次事件的轨迹。 |
| 14 | `/vis/scene/add/trajectories` | 给场景添加轨迹显示，运行后可以画出存储的轨迹。 |
| 20 | `####/control/strdoif {RunMode} == subEventParallel /run/trajectoriesToBeMerged` | 已注释。启用时会检查运行模式，若为子事件并行，设置合并工作线程的轨迹。 |

其余注释说明查看器、轨迹和多事件时的可视化设置。 <a href="/geant4/re03/index.html?file=vis.mac#L1" target="_blank" rel="noopener">vis.mac</a>

### draw.mac 与 drawSlice.mac

`run.mac` 第 52 行在交互模式下调用 `draw.mac`。这发生在 2,000 个事件已结束、主宏第 45 行已导出 γ 步数之后。两份绘图宏读取 `boxMesh_1`，自身没有导出计分文件的命令。

| 文件及行 | 原始命令 | 这行的讲解 |
|---|---|---|
| draw.mac 5 | `######/score/drawProjection boxMesh_1 eDep` | 已注释。启用时绘制能量沉积的投影。 |
| draw.mac 6 | `######/score/drawProjection boxMesh_1 nOfStepGamma` | 已注释。启用时绘制 γ 步数的投影。 |
| draw.mac 7 | `######/score/drawProjection boxMesh_1 nOfStepEMinus` | 已注释。启用时绘制电子步数的投影。 |
| draw.mac 8 | `######/score/drawProjection boxMesh_1 nOfStepEPlus` | 已注释。启用时绘制正电子步数的投影。 |
| draw.mac 14 | `/score/colorMap/setMinMax ! 0. 400.` | `!` 采用默认色表，设置颜色映射的数值范围为 0 至 400。这个范围控制显示。 |
| draw.mac 15 | `/control/loop drawSlice.mac iColumn 0 29 7` | 每次把 `iColumn` 增加 7，然后执行子宏。实际层号是 0、7、14、21、28。 |
| drawSlice.mac 1 | `/score/drawColumn boxMesh_1 nOfStepGamma 0 {iColumn}` | 对盒网格，方向编号 `0` 选 \(xy\) 面，`{iColumn}` 由循环替换成固定的 \(z\) 层号。画的是该层的 γ 步数切片。 |

<a href="/geant4/re03/index.html?file=draw.mac#L5" target="_blank" rel="noopener">draw.mac</a> · <a href="/geant4/re03/index.html?file=drawSlice.mac#L1" target="_blank" rel="noopener">drawSlice.mac</a> · <a href="/geant4/re03/index.html?file=run.mac#L45" target="_blank" rel="noopener">主宏调用位置</a>

### run2.mac · 三张沿 z 相接的盒网格

单独执行时先定义三张网格，然后运行一次 2,000 个事件，最后请求各网格的 γ 步数投影。省略投影选项时，盒网格使用默认 `111`，请求 \(xy\)、\(yz\)、\(zx\) 三个方向。这个宏没有计分导出命令。

| 行 | 原始命令 | 这行的讲解 |
|---:|---|---|
| 3 | `/score/create/boxMesh boxMesh_2a` | 创建第一张盒网格。 |
| 5 | `/score/mesh/boxSize 30. 30. 20. cm` | 半边长为 30、30、20 cm。 |
| 6 | `/score/mesh/translate/xyz 0. 0. -80. cm` | 中心放在 \(z=-80\) cm，网格覆盖 \([-100,-60]\) cm 的深度。 |
| 7 | `/score/mesh/nBin 20 20 20` | 三轴各切 20 格，格宽为 \(3×3×2\) cm。 |
| 9 | `/score/quantity/nOfStep nOfStepGamma` | 为第一张网格添加步数计分器。 |
| 10 | `/score/filter/particle gammaFilter gamma` | 使这个计分器接收 γ 的步。 |
| 12 | `/score/close` | 完成第一张网格的配置。 |
| 16 | `/score/create/boxMesh boxMesh_2b` | 创建第二张盒网格。 |
| 18 | `/score/mesh/boxSize 60. 60. 30. cm` | 半边长为 60、60、30 cm。 |
| 19 | `/score/mesh/translate/xyz 0. 0. -30. cm` | 中心放在 \(z=-30\) cm，覆盖 \([-60,0]\) cm。 |
| 20 | `/score/mesh/nBin 50 50 25` | 分成 (50×50×25) 格，三轴格宽均为 2.4 cm。 |
| 22 | `/score/quantity/nOfStep nOfStepGamma` | 给第二张网格添加自己的步数计分器。 |
| 23 | `/score/filter/particle gammaFilter gamma` | 将第二张网格的这项计分限制为 γ。 |
| 25 | `/score/close` | 完成第二张网格的配置。 |
| 29 | `/score/create/boxMesh boxMesh_2c` | 创建第三张盒网格。 |
| 31 | `/score/mesh/boxSize 100. 100. 50. cm` | 半边长为 100、100、50 cm。 |
| 32 | `/score/mesh/translate/xyz 0. 0. 50. cm` | 中心放在 \(z=50\) cm，覆盖 \([0,100]\) cm。 |
| 33 | `/score/mesh/nBin 50 50 25` | 分成 (50×50×25) 格，这次三轴格宽均为 4 cm。 |
| 35 | `/score/quantity/nOfStep nOfStepGamma` | 给第三张网格添加自己的步数计分器。 |
| 36 | `/score/filter/particle gammaFilter gamma` | 将第三张网格的这项计分限制为 γ。 |
| 38 | `/score/close` | 完成第三张网格的配置。 |
| 42 | `/score/list` | 终端列出三张网格和各自的计分器。 |
| 44 | `/vis/disable` | 在输运期间关闭可视化。 |
| 45 | `/run/beamOn 2000` | 运行同一批 2,000 个事件，三张网格同时计分。 |
| 46 | `/vis/enable` | 运行结束后重新启用已有的可视化系统。 |
| 50 | `/score/drawProjection boxMesh_2c nOfStepGamma` | 首先请求第三张网格的 γ 步数投影。 |
| 51 | `/score/drawProjection boxMesh_2b nOfStepGamma` | 接着请求第二张网格的 γ 步数投影。 |
| 52 | `/score/drawProjection boxMesh_2a nOfStepGamma` | 最后请求第一张网格的 γ 步数投影。 |

<a href="/geant4/re03/index.html?file=run2.mac#L3" target="_blank" rel="noopener">run2.mac</a>

### run3.mac · 两张重叠的粗细盒网格

单独运行时两张网格均以原点为中心，同一批事件在它们各自的范围内记分。运行后请求投影。这个宏没有计分导出命令。

| 行 | 原始命令 | 这行的讲解 |
|---:|---|---|
| 3 | `/score/create/boxMesh boxMesh_3a` | 创建覆盖全水盒的粗网格。 |
| 5 | `/score/mesh/boxSize 1. 1. 1. m` | 半边长各 1 m，全长各 2 m。 |
| 6 | `/score/mesh/nBin 10 10 10` | 三轴各分 10 格，格宽均为 20 cm。 |
| 8 | `/score/quantity/nOfStep nOfStepGamma` | 为粗网格注册步数计分器。 |
| 9 | `/score/filter/particle gammaFilter gamma` | 此计分器接收 γ。 |
| 11 | `/score/close` | 完成粗网格的配置。 |
| 15 | `/score/create/boxMesh boxMesh_3b` | 创建与粗网格叠加的细网格。 |
| 17 | `/score/mesh/boxSize 100. 100. 20. cm` | 横向覆盖整个水盒，深度只覆盖 \(z\) 从 −20 到 +20 cm。 |
| 18 | `/score/mesh/nBin 50 50 20` | 格宽为 \(4×4×2\) cm。 |
| 20 | `/score/quantity/nOfStep nOfStepGamma` | 为细网格注册自己的步数计分器。 |
| 21 | `/score/filter/particle gammaFilter gamma` | 细网格的这个计分器也接收 γ。 |
| 23 | `/score/close` | 完成细网格的配置。 |
| 27 | `/score/list` | 在终端列出两张网格。 |
| 29 | `/vis/disable` | 输运时关闭可视化。 |
| 30 | `/run/beamOn 2000` | 运行 2,000 个事件，两张网格同时计分。 |
| 31 | `/vis/enable` | 运行结束后重新启用已有可视化系统。 |
| 35 | `/score/drawProjection boxMesh_3a nOfStepGamma` | 用默认设置请求粗网格的 \(xy\)、\(yz\)、\(zx\) 投影。 |
| 36 | `/score/drawProjection boxMesh_3b nOfStepGamma ! 11` | `!` 采用默认色表。`11` 按三位掩码读作 `011`，只请求细网格的 \(yz\) 和 \(zx\) 投影。 |

两张网格的重叠部分是对同一批轨迹做两套独立统计。由于网格会影响步进分段，直接相加两张网格的步数会把重叠区域混在一起。 <a href="/geant4/re03/index.html?file=run3.mac#L3" target="_blank" rel="noopener">run3.mac</a> · [Geant4 11.4.2 投影参数](https://github.com/Geant4/geant4/blob/v11.4.2/source/digits_hits/utils/src/G4ScoringMessenger.cc)

### run4.mac 与 drawCylinderSlice.mac · 圆柱切片

单独执行 `run4.mac` 时，创建圆柱网格并运行 2,000 个事件。之后通过子宏按固定的 \(z\) 层绘制 \(r\)-\(\phi\) 切片。两份宏都没有计分导出命令。

| 文件及行 | 原始命令 | 这行的讲解 |
|---|---|---|
| run4.mac 13 | `/score/create/cylinderMesh boxMesh_1` | 创建**圆柱**网格，名称为 `boxMesh_1`。形状由 `cylinderMesh` 指定。 |
| run4.mac 15 | `/score/mesh/cylinderSize 100. 100. cm` | \(R=100\) cm，\(z\) 半长为 100 cm，所以全长为 200 cm。 |
| run4.mac 16 | `/score/mesh/translate/xyz 0.1 0.1 0.0 cm` | 网格中心沿 \(x\)、\(y\) 各平移 1 mm。按宏的注释，这是为避开轨迹恰好沿轴穿过端面中心。 |
| run4.mac 17 | `/score/mesh/nBin 30 30 30` | 圆柱命令的参数顺序是 \(N_r,N_z,N_\phi\)。径向、轴向、方位角各分 30 格。 |
| run4.mac 19 | `/score/quantity/energyDeposit eDep` | 注册各粒子的能量沉积。 |
| run4.mac 20 | `/score/quantity/nOfStep nOfStepGamma` | 注册 γ 步数计分器。 |
| run4.mac 21 | `/score/filter/particle gammaFilter gamma` | 将前一项限制为 γ。 |
| run4.mac 22 | `/score/quantity/nOfStep nOfStepEMinus` | 注册电子步数计分器。 |
| run4.mac 23 | `/score/filter/particle eMinusFilter e-` | 将前一项限制为电子。 |
| run4.mac 24 | `/score/quantity/nOfStep nOfStepEPlus` | 注册正电子步数计分器。 |
| run4.mac 25 | `/score/filter/particle ePlusFilter e+` | 将前一项限制为正电子。 |
| run4.mac 27 | `/score/close` | 完成圆柱网格的配置。 |
| run4.mac 29 | `/score/list` | 在终端列出网格位置、尺寸、分格与计分器。 |
| run4.mac 31 | `/vis/disable` | 关闭输运期间的可视化。 |
| run4.mac 32 | `/run/beamOn 2000` | 开始处理 2,000 个事件并计分。 |
| run4.mac 33 | `/vis/enable` | 运行结束后重新启用已有可视化系统。 |
| run4.mac 39 | `/score/colorMap/setMinMax ! 0. 200.` | 使用默认色表，将显示范围设为 0 至 200。 |
| run4.mac 40 | `/control/alias iAxis 1` | 将别名 `iAxis` 设为 `1`。在圆柱 `drawColumn` 中，这表示固定 \(z\)，画 \(r\)-\(\phi\) 面。 |
| run4.mac 41 | `/control/loop drawCylinderSlice.mac iColumn 0 29 7` | 重复调用圆柱切片子宏，层号依次是 0、7、14、21、28。 |
| drawCylinderSlice.mac 1 | `/score/drawColumn boxMesh_1 nOfStepGamma {iAxis} {iColumn}` | 展开两个别名后，选择圆柱网格的指定轴向层，显示其 γ 步数。第一次展开的末尾参数为 `1 0`。 |

<a href="/geant4/re03/index.html?file=run4.mac#L3" target="_blank" rel="noopener">run4.mac</a> · <a href="/geant4/re03/index.html?file=drawCylinderSlice.mac#L1" target="_blank" rel="noopener">drawCylinderSlice.mac</a> · [11.4.2 圆柱切片实现](https://github.com/Geant4/geant4/blob/v11.4.2/source/digits_hits/utils/src/G4ScoringCylinder.cc)

### 三种网格布置对比

| 宏 | 布置 | 分辨率 | 运行后请求的图 |
|---|---|---|---|
| `run2.mac` | 三个盒形区域沿 \(z\) 首尾相接，横向全宽从 60 cm 扩到 120 cm、200 cm。 | 格宽依次是 \(3×3×2\)、\(2.4×2.4×2.4\)、\(4×4×4\) cm。 | 三张网格各请求三个方向的投影。 |
| `run3.mac` | 粗盒覆盖全水盒，细盒叠在中心 \([-20,+20]\) cm 厚度范围。 | 粗格 \(20×20×20\) cm，细格 \(4×4×2\) cm。 | 粗网格请求三个投影，细网格请求 \(yz\) 和 \(zx\)。 |
| `run4.mac` | 圆柱网格，半径 100 cm、全长 200 cm，横向各偏移 1 mm。 | 径向约 3.33 cm、轴向约 6.67 cm、方位角 12°。径向和角度等分时，外圈格子的面积更大。 | 五个固定 \(z\) 层的 \(r\)-\(\phi\) 切片。 |

三种布置改变的是采样空间和步数的空间分段。水盒材料和物理表依然由 C++ 配置。三份替代宏都没有写计分文件的命令，主宏 `run.mac` 第 45 行有明确的文件导出。

## 第 8 课 · 构建文件、产物和运行日志

```text
源码与构建输入                      CMake 配置和生成
RE03.cc、src/、include/、.mac       → Makefile、CMakeCache.txt、宏副本
                                      → 编译 .cc 得到 .o
                                      → 链接 Geant4 库，得到 build-vis/RE03
                                      → 运行 ./RE03 run.mac
                                      → 终端日志和 nOfStepGamma.txt
```

本地 `build-vis/` 的缓存记录生成器为 `Unix Makefiles`。这里实际采用的是 `CMakeLists.txt` 让 CMake 生成构建目录的 `Makefile`。源码目录的 `GNUmakefile` 提供 Geant4 旧式 make 构建入口。 构建缓存（本地构建产物，未公开）

### 逐行读 CMakeLists.txt

| 行 | 原始代码 | 这行的讲解 |
|---:|---|---|
| 3 | `cmake_minimum_required(VERSION 3.16...3.27)` | 要求 CMake 至少为 3.16，`3.27` 是用于设置 CMake 策略的版本上限。这个本地构建使用的 CMake 是 3.31.8。 |
| 4 | `project(RE03)` | 将 CMake 项目命名为 `RE03`，并建立项目源目录、构建目录等变量。 |
| 11 | `option(WITH_GEANT4_UIVIS "Build example with Geant4 UI and Vis drivers" ON)` | 声明可在配置时设置的布尔选项，默认为 `ON`。选项描述写在双引号内。 |
| 12 | `if(WITH_GEANT4_UIVIS)` | 检查选项是否开启。 |
| 13 | `find_package(Geant4 REQUIRED ui_all vis_all)` | 查找 Geant4，并请求其安装中可用的界面和可视化组件。找不到所要求的包时配置失败。 |
| 14 | `else()` | 进入选项关闭时的配置。 |
| 15 | `find_package(Geant4 REQUIRED)` | 查找 Geant4，省略对 `ui_all` 和 `vis_all` 的额外请求。实际依赖还由已安装的 Geant4 包决定。 |
| 16 | `endif()` | 结束界面和可视化选项的条件块。 |
| 21 | `include(${Geant4_USE_FILE})` | 读入 Geant4 包提供的 CMake 脚本，应用编译定义等构建设置。`${...}` 展开 CMake 变量。 |
| 26 | `include_directories(${PROJECT_SOURCE_DIR}/include` | 开始设置头文件搜索目录，加入 RE03 自己的 `include/`。 |
| 27 | `${Geant4_INCLUDE_DIR})` | 继续加入 Geant4 头文件目录，右括号结束同一条命令。 |
| 28 | `file(GLOB sources ${PROJECT_SOURCE_DIR}/src/*.cc)` | 配置时枚举 `src/` 的 `.cc`，将结果保存在 `sources`。添加新文件后可以通过重新配置更新列表。 |
| 29 | `file(GLOB headers ${PROJECT_SOURCE_DIR}/include/*.hh)` | 枚举 `include/` 的 `.hh`，保存为 `headers`。这些头文件供源文件包含，也会列在目标中。 |
| 34 | `add_executable(RE03 RE03.cc ${sources} ${headers})` | 定义可执行目标 `RE03`。编译入口 `RE03.cc` 和四个 `.cc` 实现文件。 |
| 35 | `target_link_libraries(RE03 ${Geant4_LIBRARIES} )` | 链接 RE03 和 Geant4 包给出的库列表，解决源文件对 Geant4 函数和类的引用。 |
| 42 | `set(RE03_SCRIPTS` | 开始设置需要复制的宏文件列表。 |
| 43 | `drawCylinderSlice.mac drawSlice.mac draw.mac run.mac run2.mac run3.mac run4.mac vis.mac` | 列出八份宏，包括主运行宏、变体、可视化和切片子宏。 |
| 44 | `)` | 结束 `set(...)`。 |
| 46 | `foreach(_script ${RE03_SCRIPTS})` | 遍历列表，每轮把一个文件名放到 `_script`。 |
| 47 | `configure_file(` | 开始一条复制文件的配置命令。 |
| 48 | `${PROJECT_SOURCE_DIR}/${_script}` | 指定源目录中的原始宏。 |
| 49 | `${PROJECT_BINARY_DIR}/${_script}` | 指定构建目录中的同名副本。 |
| 50 | `COPYONLY` | 只复制文件内容，保留宏中原有的文字和变量。 |
| 51 | `)` | 结束 `configure_file(...)`。 |
| 52 | `endforeach()` | 结束循环，八份宏都处理完。 |
| 57 | `install(TARGETS RE03 DESTINATION bin)` | 声明安装步骤，将可执行文件放到所选安装前缀的 `bin/` 下。宏副本由前面的循环放到构建目录。 |

其余行是注释或空行。第 7–9 行描述界面选项，第 19、24、32 行标注构建阶段，第 38–40 行说明复制宏后可以从构建目录运行，第 55 行标注安装目的地。 <a href="/geant4/re03/index.html?file=CMakeLists.txt#L3" target="_blank" rel="noopener">本地 CMakeLists.txt</a> · [CMake 版本策略](https://cmake.org/cmake/help/v3.31/command/cmake_minimum_required.html) · [CMake COPYONLY](https://cmake.org/cmake/help/v3.31/command/configure_file.html)

### 逐行读 GNUmakefile

| 行 | 原始代码 | 这行的讲解 |
|---:|---|---|
| 5 | `name := RE03` | 用立即展开赋值保存示例名。 |
| 6 | `G4TARGET := $(name)` | 把 `name` 展开为 `RE03`，提供给 Geant4 的旧式构建规则。Make 用 `$(...)` 展开变量。 |
| 7 | `G4EXLIB := true` | 开启示例库模式。被引入的规则会准备应用自身的库，并链接到可执行文件。 |
| 9 | `ifndef G4INSTALL` | 若 `G4INSTALL` 没有给出有效值，执行下面的默认赋值。 |
| 10 | `G4INSTALL = ../../../..` | 默认沿当前目录向上四层。这反映了示例位于 Geant4 源码树时的相对位置。 |
| 11 | `endif` | 结束条件块。 |
| 13 | `.PHONY: all` | 把 `all` 声明为伪目标，目录里碰巧有同名文件时也可以按规则处理。 |
| 14 | `all: lib bin` | 让 `all` 依赖 `lib` 和 `bin`，对应示例库和程序的构建目标。具体规则来自下一条引入。 |
| 16 | `include $(G4INSTALL)/config/binmake.gmk` | 读取 Geant4 的旧式构建规则。这个路径要指向有 `config/binmake.gmk` 的布局。本机在 Geant4 源码树可找到该文件。 |
| 18 | `CXXFLAGS_WITHOUT_O := $(filter-out -O% , $(CXXFLAGS))` | 从当前 C++ 标志列表过滤掉匹配 `-O%` 的词，例如 `-O2`。结果放进新变量。 |
| 19 | `CXXFLAGS_WITHOUT_O := $(filter-out +O% , $(CXXFLAGS_WITHOUT_O))` | 在上一步的新变量中继续过滤 `+O%`。原来的 `CXXFLAGS` 保持原值，这两行是在准备另一份标志列表。 |

第 1–3 行是文件说明和作者记录，空行用于分段。本节核对了该文件和它包含的本地规则，实际构建验证采用 CMake。 <a href="/geant4/re03/index.html?file=GNUmakefile#L5" target="_blank" rel="noopener">本地 GNUmakefile</a> · [GNU Make 的 filter-out](https://www.gnu.org/software/make/manual/html_node/Text-Functions.html)

### 按文件的生成时机分类

| 类别 | 本地例子 | 怎么判断 |
|---|---|---|
| 源码和构建输入 | `RE03.cc`、`src/*.cc`、`include/*.hh`、`CMakeLists.txt`、`GNUmakefile` | C++ 文件定义程序行为，两个构建文件定义如何产生程序。 |
| 运行输入 | 源码目录中的 `run.mac`、`vis.mac` 等 | Geant4 启动后读取的命令脚本。构建目录中的同名文件是 CMake 复制过去的运行输入。 |
| 构建产物 | `build-vis/RE03`、`Makefile`、`CMakeCache.txt`、`CMakeFiles/`、`cmake_install.cmake` | 分别是已链接的程序、生成的构建规则、配置缓存、对象文件和内部构建文件、安装脚本。 |
| 运行输出 | `RE03/run.out`、运行产生的 `nOfStepGamma.txt` | 前者是一次既有运行的终端记录，后者是宏命令写出的计分数据。 |
| 参考资料 | `README.md`、`History` | README 说明示例用途和运行方式。History 记录维护历史，例如 2024 年加入子事件并行，2025 年调整该模式下的几何初始化。 |

构建缓存显示 `WITH_GEANT4_UIVIS=ON`，`Geant4_DIR` 指向本机的 `geant4.11.4.2` 安装。已有八份构建目录宏副本与源码目录逐个核对一致。README 中的 `QGS_BIC` 和初级 γ 是与这里的实际配置有出入的说明。主程序注册 `FTFP_BERT`，主宏在运行前选择负缪子。 缓存的 Geant4 路径（本地构建产物，未公开） · <a href="/geant4/re03/index.html?file=README.md#L17" target="_blank" rel="noopener">README</a> · <a href="/geant4/re03/index.html?file=History#L9" target="_blank" rel="noopener">History</a> · <a href="/geant4/re03/index.html?file=RE03.cc#L79" target="_blank" rel="noopener">本地物理表注册</a>

### 从 run.out 单独核对四项

| 要核对 | run.out 行号与文字 | 结论 |
|---|---|---|
| Geant4 版本 | 第 14 行 `geant4-11-04-patch-02` | **11.4.2**。后面的 `12-June-2026` 是版本横幅中的日期。 |
| 物理表 | 第 22 行 `Geant4 Physics List simulation engine: FTFP_BERT` | **FTFP_BERT**。 |
| 运行模式 | 第 1 行 `G4FORCE_RUN_MANAGER_TYPE` 的值是 `Serial` | 这一份日志对应**强制串行**运行。 |
| 事件数 | 第 121 行 `/run/beamOn 2000`，第 890 行 `Number of events processed : 2000` | 请求处理 **2000** 个事件，最终实际完成 **2000** 个事件。 |

第 120 行还记录了初级粒子切换到 `mu-`，第 898 行记录了网格计分导出。日志里 `beamOn` 后面的数字是请求值，最终完成数以 `Run Summary` 为准。 <a href="/geant4/re03/index.html?file=run.out#L1" target="_blank" rel="noopener">版本、模式和物理表</a> · <a href="/geant4/re03/index.html?file=run.out#L887" target="_blank" rel="noopener">事件汇总与导出</a>

### 本次临时构建复核

我在临时目录用 CMake 重新配置并编译。初次链接时，已安装的 `libG4ToolsSG.so` 要求的 Qt 版本化符号无法解析，关闭 `WITH_GEANT4_UIVIS` 后仍报同一错误。我让临时构建链接工作区已有的 `libgeant4-qt-compat.so`，随后构建成功，并强制串行执行主宏。复跑确认 Geant4 **11.4.2**、物理表 **FTFP_BERT**、**2,000 个事件完成**，生成计分文件 **27,003 行**，其中 3 行表头、27,000 行数据。复跑横幅显示 `[MT]`，首行的 `Serial` 表明实际选择的运行管理器是串行。 初次链接日志（原临时文件未归档） · 临时构建成功日志（原临时文件未归档） · 复跑日志（原临时文件未归档）
