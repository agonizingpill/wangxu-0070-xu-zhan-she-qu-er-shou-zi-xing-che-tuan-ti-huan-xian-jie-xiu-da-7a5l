# 续栈 · 社区二手自行车团体环线借修代步承诺

白岭社区自行车工作站承接周末团体出行前的置物架、挡泥板和灯架修理。原先按已完工修理的平均时长许诺，忽略仍然等件的历史；不同团期还可能共享同一辆代步车。工作站需要在合理维修时长内出具承诺，在出发前按体型和车况提供代步，又能核对真正归还。

```sh
cp .env.example .env
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
curl http://127.0.0.1:18649/health
docker compose down -v --remove-orphans
```

网关 18649，FastAPI 19649，PostgreSQL 18149，接口见 `/openapi.json`。Python 3.11，FastAPI + PostgreSQL 工作队列，Redis 提供 worker 心跳，Nginx 为 HTTP 入口。可用 `backend/requirements.txt` 安装依赖并配置 `DATABASE_URL`、`REDIS_URL`、`PROJECT_ID`、`JWT_SECRET` 后在 `backend` 启动 `uvicorn main:app` 和 `python -m core.queue_worker`。演示账户 admin、operator、viewer，口令分别为 admin-wangxu-demo、operator-wangxu-demo、viewer-wangxu-demo。管理员登记行程与车辆、核准承诺和完成；操作员登记维修与出借交接；viewer 查回执。

1. 12 月 10 日登记 `REP-A16` 置物架维护，预期参加 `RIDE-HILL`。
2. 工单分组读取 24 条参照，4 条在观察结束时仍未完工。
3. 截止 12 月 11 日的完工承诺过早。用分组曲线核对 12 月 19 日交付。
4. 找 30 日内实地检过且框架合适的 `SPARE-V9`，确认 19–20 日预留。
5. 19 日按凭条 `OUT-V9-19` 实际交车，已提车且没归还的对象不能再申请。
6. 20 日用 `IN-V9-20` 接回代步车，写实况并释放。维修完毕状态独立留存。

每类维修以 Kaplan–Meier 乘积限估计完工分布。每天从当天风险集扣已完工和退出观察的工单。按工期找到累计完工不少于 0.8 的最短天数；缺少足够历史或样本范围内达不到 0.8 时不给估算承诺。模型保存观察数、删失数、曲线和摘要。项目数据是合成演示。状态和类型定义见迁移 010/020/040、`domain/repair_book.py` 与 `domain/promises.py`，许可证见 LICENSE。

管理员可用 `PATCH /reference-repairs/{ref}`（正文含 `observed_days` 和/或 `done`）更正某条参照记录。更正即刻让该类此前所有预测失效：用旧样本签单返回 409，改出新的预测后方可签；正在排队、事后才出结果的旧样本预测会标为失效，同样不能签。重算读取整组更正后的记录，仍在观察的也计入删失。已被签下的承诺不受更正影响，按原单履行；预测接口仍可查到旧曲线。签单与更正并发时以先提交者为准：签单在读预测时对分组代号加共享锁，更正需升级为排他，因此两者串行化，先完成的一笔生效。
