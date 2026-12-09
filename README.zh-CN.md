# T2-Phage 桌面任务状态演示

一个独立的本地网页演示，展示 T2-Phage 风格的任务如何在桌面上显示状态。这是早期原型，不是候选发布版（RC），也不是正式产品。

[中文](README.zh-CN.md) | [English](README.md)

## 本地运行

准备 Python 3.9 或更新版本和一个浏览器。在仓库根目录运行：

```sh
python3 demo.py
```

打开 `http://127.0.0.1:8765/`。如果端口已被占用，可加 `--port 0` 让系统选择空闲端口；`--open` 会尝试打开默认浏览器。按 Ctrl+C 退出。服务只监听本机，不需要联网，也不用安装 Python 依赖包。

## 试玩流程

1. 点 **Start task**，第 1 次运行占用任务槽并显示进度。
2. 在 8 秒内点 **Cancel task**，记录会依次显示 **cancelling（正在取消）** 和 **cancelled（已取消）**，任务槽恢复可用。
3. 再点 **Start task**，第 2 次从零启动，并不是从断点继续。等它跑完，可以看到 **succeeded（已完成）**。

```sh
python3 -m unittest -v
```

测试涵盖重新启动、任务槽状态、任务完成、重复启动、请求令牌校验，以及本机 HTTP 入口。

## 范围

这里的状态来自模拟计时器。仓库不包含 Plasma、Plasma 小组件、原始操作系统、私有源码或日志，也没有连接真实模型或系统服务。在 Plasma 桌面上可以用常用浏览器打开链接，但没有验证 KDE 专属集成。配套的[任务生命周期演示](https://github.com/yanjikang/t2-phage-task-lifecycle)侧重任务行为，而不是状态界面。

使用 MIT 许可证，见 [LICENSE](LICENSE)。

## 星标历史

[查看 GitHub 星标记录](https://github.com/yanjikang/t2-phage-task-status-demo/stargazers)。只有真实历史数据足够时才展示曲线。
