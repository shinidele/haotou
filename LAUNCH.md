# 好投 500 家版上线检查单

> 目标：上线 500 家全部有官方入口的公司；链接分级核验持续进行。

## 1. 数据门

- [x] 500 家已选出
- [x] 所有制：103 央国企 / 321 私企 / 76 外企
- [x] 17 个行业分类
- [x] 500 家都有官方入口
- [x] 436 家核验通过
- [x] 64 家按官网入口展示（HTTP 反爬/SSL）
- [x] 0 家待复核
- [x] 剩余待补 0 家

## 2. 页面门

- [x] 首页 500 家、17 行业、3 所有制
- [x] 只展示实习 / 秋招入口，不展示岗位方向
- [x] 央国企 / 私企 / 外企筛选
- [x] 按行业 / 按所有制分组
- [x] 每行业默认 12 家，可展开
- [x] 搜索、筛选、重置、URL 参数
- [x] 投递看板、状态、备注、CSV
- [x] 移动端 390px 无横向滚动
- [x] 筛选抽屉、看板抽屉
- [x] 隐私、名单来源、反馈、404

## 3. 数据门

- [x] `assets/config.js` 填 Umami `websiteId`
- [ ] `assets/config.js` 填 `HAOTOU_FEEDBACK_URL`
- [ ] 域名替换 `sitemap.xml`、`robots.txt`、canonical 中的 `haotou.example`
- [ ] 域名 HTTPS 可访问
- [ ] 404 返回正确状态码
- [ ] `sitemap.xml`、`robots.txt` 可访问

## 4. 埋点验收

逐项触发并检查 `window.dataLayer`：

- [ ] `page_view`
- [ ] `search`
- [ ] `filter_change`
- [ ] `group_change`
- [ ] `group_expand`
- [ ] `outbound_click`
- [ ] `favorite_add`
- [ ] `favorite_remove`
- [ ] `tracker_open`
- [ ] `status_change`
- [ ] `export_csv`
- [ ] `random_company`

要求：

- [ ] 不重复上报
- [ ] 无姓名、手机号、简历、备注
- [ ] 搜索词最多 40 字符
- [ ] 统计脚本失败不影响页面和外链

## 5. 上线动作

1. 选工作日上午发布，避开周五下午；
2. Cloudflare Pages 部署，绑定域名；
3. 手机 4G 检查首页、筛选、外链；
4. 开 Uptime 监控；
5. 发一个渠道，带 UTM，24 小时后再发第二个；
6. 记录第一份周报。

## 6. 回滚

- Cloudflare Pages 回滚到上一个部署；
- `data/companies.json` 与 `assets/data.js` 可 Git 回退；
- 统计脚本异常时先移除 `assets/analytics.js`，不影响主站；
- 链接批量异常时先把相关公司从 `companies.json` 移除并重新生成 `assets/data.js`。

## 7. Go / No-Go

**Go 条件**：500 家全部有入口，436 家已核验，64 家按官网入口展示，Umami/反馈/域名已配置。

**No-Go 条件**：出现大批 404、移动端阻断、隐私页不可访问、统计脚本阻塞页面、外链指向非官方域名。
