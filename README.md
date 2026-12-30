<p><img src="./assets/cloud.png" width="100%" alt="Cloud 克劳德 · 开发与 Agent Skills"></p>

# 你好，我是 Cloud

我写后端，也把调试和测试时反复用到的步骤整理成 **Agent Skills**。这里分享我做过的项目和能在本地跑起来的小实验。

## 库存从 1 变成 0，怎么还会超卖？

两个请求都读到库存为 1，各自减一，再把 0 写回去。库存看起来完全正常，最后一件商品却卖给了两个人。

我把这个例子做成了 [**最后一件商品 · 并发验收 Skill**](./skills/last-item-check/SKILL.md)。它让两个买家同时下单，再核对谁收到成功响应、订单归谁、库存还剩多少。

[查看 Python 测试](./skills/last-item-check/scripts/test_stock.py) · 只用标准库。一个用例验证正常扣库存，另一个故意制造超卖，检查测试能否抓住它。

[![SQLite 示例验收](https://github.com/WilliamsCHY24/WilliamsCHY24/actions/workflows/last-item-check.yml/badge.svg?branch=main)](https://github.com/WilliamsCHY24/WilliamsCHY24/actions/workflows/last-item-check.yml)

## 我做过的项目

| 项目 | 我负责的部分 |
| --- | --- |
| 小鱼商城 · 三人实训 | 搭建 Django 工程，开发用户与订单模块，接入支付宝沙箱。用 MySQL 事务处理整单回滚，用并发测试检查最后一件库存。 |
| Windows × WSL2 开发工作台 · 本地工具 | 给 Codex 和 DSH 写了共用的 Python 入口。根据项目目录、虚拟环境和命令选择运行环境，专门测试了含空格的中文路径。 |
| Java 测试与验收 · 本地工具 | 用 Node.js 整理 JaCoCo 和 PIT 报告，分别找出没跑到的分支、跑过却没测出错误的代码。报告缺失时让脚本明确报错。 |

## 我怎么写 Skill

先写清楚**什么情况下用**，再给出一个**能复现的问题**，最后放进一个**应当被抓住的错误**。这样，改完 Skill 就能拿同一组输入复查它。

这里的并发示例是为分享单独写的 SQLite 实验。实际项目还要在自己的数据库上验证锁和事务行为。

---

[另一个 GitHub 主页 · @WilliamsCHY](https://github.com/WilliamsCHY)
