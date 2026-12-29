# 更新日志

## v1.0.3（2026-12-29）

- 任务中心补全（承接 2026-12-18 代码提交）：`settle_all_tasks` 遍历任务中心全部分类（每日/新手/每周/成长/邀请/会员），逐项 `click → complete` 结算；`--query` 快照展示所有分类进度。
- 请求头指纹与网页端对齐：`User-Agent` 改为 Edge 143（`Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0`），补 `Sec-Ch-Ua`（Edge 143）/`Sec-Ch-Ua-Mobile`/`Sec-Ch-Ua-Platform`/`Sec-Fetch-*`/`Accept-Language`/`X-App-Fr`/`X-Lang`/`X-Device-Brand`/`X-Device-Model`/`X-Request-Id` 等浏览器请求头；签名相关头不变。
- 测试：新增请求头指纹回归，测试总数 4 项；`pytest` 通过。

## v1.0.2（2026-11-04）

- 文档发行版：同步首屏使用边界、反收费/反搬运声明、`NOTICE.md`、微信/支付宝赞赏码防诈骗提醒与六语导航。
- Release 完整包现在包含最新 README、NOTICE、docs 与图片资产；签到/领取主逻辑未变更，脚本版本仍为 `v1.0.1`。
- 验证：Markdown 渲染、相对链接、二维码资产与发布包清单检查通过；本版未使用真实账号执行签到。

## v1.0.1（2026-11-02）

- 领取前增加 `score_activity_open` 活动状态查询，和上游签到链路对齐。
- 区分本次到账、今日已领、活动未开启和状态未知，零积分不再一律当成成功。
- 响应缺少或无法解析积分读数时明确报未确认，不伪造签到完成。

## v1.0.0（2026-10-19）

- 新增每日登录积分领取。
- 新增会员积分活动和季节活动领取。
- 新增每日任务中心的 `click → complete` 结算。
- 新增新手任务一次性领取与本地结算状态。
- 新增 access token 自动续期、refresh token 轮换保存。
- 新增多账号、代理和多通道推送。
- 新增 Windows 客户端 Cookies 登录态读取工具。
