# T2-Phage Desktop Status Demo

A standalone browser demo of how a desktop user could observe a T2-Phage-style task slot. This is an early prototype, not a release candidate or production product.

[中文](README.zh-CN.md) | [English](README.md)

## Run locally

With Python 3.9+ and a browser, run this from the repository root:

```sh
python3 demo.py
```

Open `http://127.0.0.1:8765/`. Use `--port 0` to let the OS choose a free port, or `--open` for the default browser. Stop with Ctrl+C. The server listens only on loopback and needs no internet connection or Python packages.

## Try it

1. Press **Start task**. Run 1 occupies the slot and shows progress.
2. Within eight seconds, press **Cancel task**. The timeline records **cancelling**, then **cancelled**, and the slot becomes free.
3. Press **Start task** again. Run 2 starts at zero; this is a fresh run, not a checkpoint resume. Let it complete to see **succeeded**.

```sh
python3 -m unittest -v
```

The tests cover fresh runs, slot lifecycle, completion, duplicate starts, request-token enforcement and the loopback HTTP entry point.

## Scope

The state transitions use a synthetic timer. This repo does not include Plasma, a Plasma widget, the original OS, any private source or logs, integration with a model, or a connection to system services. On a Plasma desktop you can open the URL in your normal browser; KDE-specific integration was not tested. The companion [Task Lifecycle demo](https://github.com/yanjikang/t2-phage-task-lifecycle) focuses on lifecycle behavior instead of its presentation.

MIT licensed. See [LICENSE](LICENSE).

## Star history

[View GitHub stargazers](https://github.com/yanjikang/t2-phage-task-status-demo/stargazers). A chart will only be shown once there is real history to plot.
